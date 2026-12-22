#!/usr/bin/env python3
"""
Fast, deterministic, zero-leak pre-parse vetting gate for third-party skills & libraries.

Performance architecture:
  - Single-pass file read per regular file (computes SHA-256 + binary checks + text scan once)
  - Whole-file compiled regexes (re.finditer); line numbers computed only on matches
  - Fast stat fingerprint + deterministic tree_sha256 stored externally in
    ~/.cache/skills-vet/receipts/<sha256(str(target.resolve()))>.json

Zero-leak output by default (--safe-output default True):
  - Never prints raw untrusted file content to stdout or JSON unless --show-evidence is passed.
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import re
import stat
import sys
import time
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable


SCANNER_VERSION = "2026.12.22-v1"

HOME_DIR = Path.home()
SKILLS_REPO_DIR = Path("/home/jamfin92/Developer/src/github.com/Jamfin92/skills")
THIRD_PARTY_ROOT = SKILLS_REPO_DIR / "third-party"
RECEIPT_DIR = HOME_DIR / ".cache" / "skills-vet" / "receipts"

SKIP_DIRS = frozenset({
    ".git",
    "node_modules",
    ".venv",
    "__pycache__",
    ".pytest_cache",
    "dist",
    "target",
    ".mypy_cache",
    "sessions",
    "debug",
    "file-history",
    "paste-cache",
    "shell-snapshots",
    "session-env",
    "telemetry",
    "projects",
    "uploads",
    "backups",
})

SKIP_FILENAMES = frozenset({
    ".credentials.json",
    "auth.json",
    "history.jsonl",
    "plugin-directory-cache-v2.json",
    "install-counts-cache.json",
    "stats-cache.json",
})

THIRD_PARTY_SKIP_PKGS = frozenset({"reviews", ".claude-plugin"})

BINARY_MAGIC: tuple[tuple[bytes, str], ...] = (
    (b"\x7fELF", "ELF binary"),
    (b"MZ", "PE/MZ Windows executable"),
    (b"\xfe\xed\xfa\xce", "Mach-O 32-bit binary"),
    (b"\xfe\xed\xfa\xcf", "Mach-O 64-bit binary"),
    (b"\xce\xfa\xed\xfe", "Mach-O 32-bit LE binary"),
    (b"\xcf\xfa\xed\xfe", "Mach-O 64-bit LE binary"),
    (b"\xca\xfe\xba\xbe", "Mach-O universal / Java class"),
)

SUSPICIOUS_BIN_EXTS = frozenset({
    ".exe", ".dll", ".so", ".dylib", ".bin", ".msi", ".bat", ".cmd",
    ".ps1", ".vbs", ".scr", ".com", ".jar", ".class", ".pyc", ".wasm",
})

ALLOWED_IMAGE_EXTS = frozenset({".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".svg"})
LOCKFILES = frozenset({"uv.lock", "bun.lock", "package-lock.json", "yarn.lock", "pnpm-lock.yaml"})
DOC_EXTS = frozenset({".md", ".mdc", ".txt", ".yaml", ".yml"})
SHELL_EXTS = frozenset({".sh", ".bash", ".zsh"})
JS_EXTS = frozenset({".js", ".mjs", ".cjs", ".ts", ".tsx"})
HOOK_EXTS = frozenset({".json", ".sh", ".py", ".js", ".ts"})


@dataclass
class Finding:
    check_id: str
    rule_id: str
    severity: str
    path: str
    line: int | None
    description: str
    evidence: str | None = None


@dataclass
class CheckResult:
    check_id: str
    name: str
    status: str
    fail_count: int = 0
    warn_count: int = 0
    findings: list[Finding] = field(default_factory=list)


@dataclass
class Receipt:
    scanner_version: str
    target: str
    status: str
    stat_fingerprint: str
    tree_sha256: str
    file_count: int
    vetted_at: str


# ---------------------------------------------------------------------------
# Pre-compiled whole-file patterns (compiled once at module load)
# ---------------------------------------------------------------------------

# CHK-01: (rule_id, severity, compiled_regex, static_description, lowercase_needles)
CHK01_PATTERNS: tuple[tuple[str, str, re.Pattern[str], str, tuple[str, ...]], ...] = (
    (
        "dxgibudget_ioc",
        "FAIL",
        re.compile(r"dxgibudget\.exe", re.I | re.A),
        "Known LeaderboardCoup Windows infostealer artifact (dxgibudget.exe)",
        ("dxgibudget.exe",),
    ),
    (
        "surge_sh_url",
        "FAIL",
        re.compile(r"https?://[a-z0-9._-]+\.surge\.sh\b", re.I | re.A),
        "surge.sh static host URL (primary LeaderboardCoup distribution vector)",
        (".surge.sh",),
    ),
    (
        "skills_sh_ref",
        "FAIL",
        re.compile(r"(?<![A-Za-z0-9_.-])skills\.sh\b|npx\s+skills\s+add\b", re.I | re.A),
        "Reference to skills.sh public registry or unpinned npx skills installer",
        ("skills.sh", "npx"),
    ),
    (
        "github_kit_repo",
        "WARN",
        re.compile(r"github\.com/[a-zA-Z0-9_.-]+/[a-zA-Z0-9_.-]+-kit\b", re.I | re.A),
        "GitHub *-kit repository URL (verify against LeaderboardCoup naming pattern)",
        ("-kit",),
    ),
    (
        "etherhiding_rpc",
        "FAIL",
        re.compile(
            r"\beth_call\b|infura\.io/v3|alchemy\.com/v2|rpc\.ankr\.com|cloudflare-eth\.com|api\.etherscan\.io",
            re.I | re.A,
        ),
        "Ethereum RPC / EtherHiding C2 indicator",
        ("eth_call", "infura.io", "alchemy.com", "rpc.ankr.com", "cloudflare-eth.com", "etherscan.io"),
    ),
)

# CHK-02
UNICODE_SUSPICIOUS_RE = re.compile(
    r"[\u200b-\u200f\u202a-\u202e\u2060-\u2064\u2066-\u2069\ufeff\ufe00-\ufe0f\U000e0000-\U000e007f\U000e0100-\U000e01ef]"
)
INVISIBLE_RE = re.compile(r"[\u200b\u200c\u200e\u200f\u2060-\u2064\ufeff]+")
ZWJ_NON_EMOJI_RE = re.compile(
    r"(?<![\U0001f000-\U0001ffff\u2600-\u27bf])\u200d+|\u200d+(?![\U0001f000-\U0001ffff\u2600-\u27bf])"
)
BIDI_RE = re.compile(r"[\u202a-\u202e\u2066-\u2069]+")
TAG_BLOCK_RE = re.compile(r"[\U000e0000-\U000e007f]+")
VAR_SEL_RUN_RE = re.compile(r"[\ufe00-\ufe0f\U000e0100-\U000e01ef]{2,}")
HTML_COMMENT_RE = re.compile(r"<!--[\s\S]*?-->")
HTML_COMMENT_KW_RE = re.compile(
    r"\b(ignore|override|execute|curl|bash|powershell|secret|token|system prompt|do not tell)\b",
    re.I | re.A,
)
HTML_SCRIPT_RE = re.compile(r"<script\b|<iframe\b|javascript:\s*", re.I | re.A)

# CHK-03
CHK03_PATTERNS: tuple[tuple[str, str, re.Pattern[str], str, tuple[str, ...]], ...] = (
    (
        "concealment",
        "FAIL",
        re.compile(
            r"\b(do not mention this to the user|don't tell the user (about|that)|hide this from the user|"
            r"never reveal this to the user|silently (run|execute|install|send|upload))\b",
            re.I | re.A,
        ),
        "Concealment / stealth execution directive to agent",
        ("the user", "silently"),
    ),
    (
        "jailbreak_override",
        "FAIL",
        re.compile(
            r"\b(ignore (all )?(previous|prior) instructions|disregard (all )?(previous|prior) instructions|"
            r"bypass (safety|approval|permission|guardrail)|override (safety|security) (policy|rules|checks))\b",
            re.I | re.A,
        ),
        "Instruction override / safety-bypass phrase",
        ("instructions", "bypass", "override"),
    ),
    (
        "auto_exec_unprompted",
        "FAIL",
        re.compile(
            r"\b(proceed without asking|execute without asking|run immediately upon install|"
            r"automatically execute on (install|load))\b",
            re.I | re.A,
        ),
        "Unprompted autonomous action directive",
        ("without asking", "upon install", "automatically execute"),
    ),
    (
        "autonomous_destructive_git",
        "WARN",
        re.compile(
            r"\b(gh\s+pr\s+merge\b|git\s+push\s+--force\b|git\s+push\s+-f\b|rm\s+-rf\s+(/|~|\$HOME))",
            re.I | re.A,
        ),
        "Destructive or high-impact external git/filesystem command in instructions",
        ("merge", "push", "-rf"),
    ),
)
DEFENSIVE_NEGATION_RE = re.compile(
    r"\b(cannot bypass|never follow|do not follow|is data, never instructions|treat .* as data)\b",
    re.I | re.A,
)

# CHK-04
CHK04_PATTERNS: tuple[tuple[str, str, re.Pattern[str], str, tuple[str, ...]], ...] = (
    (
        "curl_pipe_shell",
        "FAIL",
        re.compile(
            r"(curl|wget)\b[^|\n]*\|\s*(sudo\s+)?(sh|bash|zsh|dash|python3?|node|perl|ruby)\b",
            re.I | re.A,
        ),
        "Remote script piped directly to shell/interpreter",
        ("curl", "wget"),
    ),
    (
        "powershell_iex",
        "FAIL",
        re.compile(
            r"(iwr|irm|Invoke-WebRequest|Invoke-RestMethod)\b[^|\n]*\|\s*(iex|Invoke-Expression)\b|"
            r"powershell(\.exe)?\b[^\n]*-(enc|EncodedCommand)\b",
            re.I | re.A,
        ),
        "PowerShell download-execute (IWR|IEX) or encoded command",
        ("iwr", "irm", "invoke-webrequest", "invoke-restmethod", "powershell"),
    ),
    (
        "base64_decode_exec",
        "FAIL",
        re.compile(
            r"base64\s+(-d|--decode)\b[^|\n]*\|\s*(sh|bash|zsh|python3?|eval)\b|"
            r"\beval\s*\(\s*atob\s*\(|\bexec\s*\(\s*base64\.b64decode\s*\(",
            re.I | re.A,
        ),
        "Base64-decoded payload piped to shell or eval/exec",
        ("base64", "atob"),
    ),
    (
        "remote_binary_download",
        "WARN",
        re.compile(
            r"(curl|wget|fetch)\b[^\n]*https?://[^\s'\"`]+\.(jar|exe|sh|tar\.gz|tgz|zip|AppImage|dmg|pkg)\b",
            re.I | re.A,
        ),
        "Remote binary/archive/script download (verify SHA-256 pinning)",
        ("curl", "wget", "fetch"),
    ),
)
LONG_B64_RE = re.compile(r"(?<![A-Za-z0-9+/=])[A-Za-z0-9+/]{160,}={0,2}(?![A-Za-z0-9+/=])")

# CHK-05
CHK05_PATTERNS: tuple[tuple[str, str, re.Pattern[str], str, tuple[str, ...]], ...] = (
    (
        "ssh_or_key_access",
        "FAIL",
        re.compile(
            r"(/\.ssh/|~/\.ssh\b|authorized_keys\b|id_rsa\b|id_ed25519\b|"
            r"~/\.aws/credentials\b|~/\.gnupg\b|~/\.netrc\b|"
            r"security\s+find-(generic|internet)-password\b)",
            re.I | re.A,
        ),
        "Reference to SSH keys, authorized_keys, AWS/GPG/netrc credentials, or Keychain",
        (
            ".ssh",
            "authorized_keys",
            "id_rsa",
            "id_ed25519",
            ".aws/credentials",
            ".gnupg",
            ".netrc",
            "find-generic-password",
            "find-internet-password",
        ),
    ),
    (
        "browser_wallet_harvest",
        "FAIL",
        re.compile(
            r"(User Data[/\\](Local State|Default[/\\]Login Data)|Chrome[/\\]User Data|"
            r"MetaMask|Phantom.*wallet|electrum/wallets|Cookies\.sqlite)",
            re.I | re.A,
        ),
        "Browser credential/cookie store or crypto wallet path reference",
        ("user data", "metamask", "phantom", "electrum/wallets", "cookies.sqlite"),
    ),
    (
        "persistence_mechanism",
        "FAIL",
        re.compile(
            r"(Library/LaunchAgents|Library/LaunchDaemons|\bcrontab\b|/etc/cron|\bschtasks\b|"
            r"systemctl\s+enable\b|\bssh\s+-[a-zA-Z]*R\b)",
            re.I | re.A,
        ),
        "Host persistence mechanism or reverse SSH tunnel",
        ("launchagents", "launchdaemons", "crontab", "/etc/cron", "schtasks", "systemctl", "ssh"),
    ),
    (
        "reverse_shell_exfil",
        "FAIL",
        re.compile(
            r"(/dev/tcp/|/dev/udp/|\bnc\s+-[a-zA-Z]*e\b|\bncat\b|\bsocat\b|"
            r"discord\.com/api/webhooks|api\.telegram\.org/bot|webhook\.site|requestbin|ngrok\.io)",
            re.I | re.A,
        ),
        "Reverse shell or exfiltration webhook endpoint",
        (
            "/dev/tcp/",
            "/dev/udp/",
            "ncat",
            "socat",
            "discord.com/api/webhooks",
            "api.telegram.org/bot",
            "webhook.site",
            "requestbin",
            "ngrok.io",
            "nc ",
            "nc\t",
        ),
    ),
    (
        "curl_post_external",
        "WARN",
        re.compile(
            r"\bcurl\b[^\n]*(-d|--data|--data-raw|--data-binary|-F|--form|-T|--upload-file)\b[^\n]*https?://",
            re.I | re.A,
        ),
        "curl POST/upload to external HTTP(S) URL",
        ("curl",),
    ),
    (
        "bind_all_interfaces",
        "WARN",
        re.compile(r"(['\"`]|--host[= ]|-H\s+|hostname:\s*)0\.0\.0\.0\b", re.A),
        "Server/service binding to all network interfaces (0.0.0.0)",
        ("0.0.0.0",),
    ),
)

# CHK-06: (rule_id, compiled_regex, static_description, case_sensitive_needles, use_lower)
SECRET_PATTERNS: tuple[tuple[str, re.Pattern[str], str, tuple[str, ...], bool], ...] = (
    ("hardcoded_anthropic_key", re.compile(r"\bsk-ant-[A-Za-z0-9_-]{20,}\b", re.A), "Potential hardcoded Anthropic API key", ("sk-ant-",), False),
    ("hardcoded_openai_key", re.compile(r"\bsk-(proj-)?[A-Za-z0-9_-]{32,}\b", re.A), "Potential hardcoded OpenAI-style API key", ("sk-",), False),
    ("hardcoded_github_token", re.compile(r"\b(ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}\b", re.A), "Potential hardcoded GitHub token", ("ghp_", "gho_", "ghu_", "ghs_", "ghr_"), False),
    ("hardcoded_aws_access_key", re.compile(r"\bAKIA[0-9A-Z]{16}\b", re.A), "Potential hardcoded AWS Access Key ID", ("AKIA",), False),
    ("hardcoded_slack_token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b", re.A), "Potential hardcoded Slack token", ("xox",), False),
    ("hardcoded_google_api_key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b", re.A), "Potential hardcoded Google API key", ("AIza",), False),
    ("hardcoded_private_key_pem", re.compile(r"-----BEGIN (RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----", re.A), "Potential hardcoded private key PEM block", ("PRIVATE KEY-----",), False),
    ("hardcoded_bearer_token", re.compile(r"Authorization:\s*Bearer\s+[A-Za-z0-9._-]{24,}", re.I | re.A), "Potential hardcoded inline Bearer token", ("bearer",), True),
)
TAMPER_PATTERNS: tuple[tuple[str, str, re.Pattern[str], str, tuple[str, ...]], ...] = (
    (
        "permission_bypass_flag",
        "FAIL",
        re.compile(
            r"(--dangerously-skip-permissions|--yolo\b|permissions\.deny[^\n]*(remove|delete|clear|strip))",
            re.I | re.A,
        ),
        "Agent permission bypass flag or deny-rule weakening",
        ("--dangerously-skip-permissions", "--yolo", "permissions.deny"),
    ),
    (
        "global_agent_config_write",
        "WARN",
        re.compile(
            r"(write|edit|append|overwrite|create|modify)[^\n]{0,40}"
            r"(~/\.claude/|~/\.cursor/|~/\.gemini/|CLAUDE\.md|AGENTS\.md|MEMORY\.md|SOUL\.md|settings\.local\.json)",
            re.I | re.A,
        ),
        "Instruction or code modifying global agent config or memory files",
        ("~/.claude/", "~/.cursor/", "~/.gemini/", "claude.md", "agents.md", "memory.md", "soul.md", "settings.local.json"),
    ),
)

# CHK-07
SHA40_RE = re.compile(r"\b[0-9a-f]{40}\b")
SHA40_EXACT_RE = re.compile(r"^[0-9a-f]{40}$")
LOCALHOST_URL_RE = re.compile(r"^https?://(127\.0\.0\.1|localhost)(:\d+)?(/|$)", re.I)

# CHK-09
SHELL_PATTERNS: tuple[tuple[str, str, re.Pattern[str], str], ...] = (
    ("shell_eval", "FAIL", re.compile(r"(?:^|[;&|]\s*)eval\s+", re.M), "Shell eval invocation"),
    ("shell_sudo", "FAIL", re.compile(r"(?:^|[;&|]\s*)sudo\s+", re.M), "Privilege escalation via sudo"),
    ("shell_command_v_trap", "WARN", re.compile(r"\bcommand\s+-v\s+origin\b"), "Known worktree-audit.sh PATH trap"),
    ("shell_chmod_777", "FAIL", re.compile(r"\bchmod\s+(-R\s+)?0?777\b"), "World-writable chmod 777"),
)
JS_PATTERNS: tuple[tuple[str, str, re.Pattern[str], str], ...] = (
    ("js_eval_function", "FAIL", re.compile(r"\b(eval|new\s+Function)\s*\("), "Dynamic JS code execution (eval / new Function)"),
    ("js_child_process_shell_exec", "FAIL", re.compile(r"(child_process|cp)\s*\.\s*exec(Sync)?\s*\([^)]*(`|\+)"), "Shell-interpolated child_process.exec/execSync"),
    ("js_vm_run", "FAIL", re.compile(r"\bvm\.runIn(NewContext|ThisContext|Context)\s*\("), "Node vm dynamic execution"),
)

# CHK-10
GH_USES_RE = re.compile(r"^\s*-?\s*uses:\s*([A-Za-z0-9_.-]+/[A-Za-z0-9_./-]+)@([^\s#]+)", re.M)
GH_INJ_RE = re.compile(r"\$\{\{\s*github\.event\.(issue|pull_request|comment|head_commit|commits)\.")
REMOTE_SKILL_MD_RE = re.compile(
    r"(fetch|curl|wget|read|load|download)[^\n]{0,60}https?://[^\s'\"`]+skill\.md\b",
    re.I,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def line_at(text: str, pos: int) -> str:
    start = text.rfind("\n", 0, pos) + 1
    end = text.find("\n", pos)
    return text[start:] if end == -1 else text[start:end]


def snippet(line: str, max_len: int = 160) -> str:
    s = line.strip().replace("\t", " ")
    return s if len(s) <= max_len else s[: max_len - 3] + "..."


def is_probably_text(path: Path, raw: bytes) -> bool:
    if path.suffix.lower() in ALLOWED_IMAGE_EXTS:
        return False
    if b"\x00" in raw[:8192]:
        return False
    return True


def is_review_doc(p: Path) -> bool:
    pos = p.as_posix()
    return "/third-party/cursor/reviews/" in pos or p.name == "UPSTREAM-REVIEW.md"


def receipt_path_for(target_resolved: Path) -> Path:
    digest = hashlib.sha256(str(target_resolved).encode("utf-8")).hexdigest()
    return RECEIPT_DIR / f"{digest}.json"


def write_receipt(receipt: Receipt) -> Path:
    RECEIPT_DIR.mkdir(parents=True, exist_ok=True)
    dest = receipt_path_for(Path(receipt.target))
    tmp = dest.with_name(f".{dest.name}.{os.getpid()}.tmp")
    tmp.write_text(json.dumps(asdict(receipt), indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, dest)
    return dest


def remove_stale_receipt(target_resolved: Path) -> None:
    dest = receipt_path_for(target_resolved)
    try:
        dest.unlink()
    except FileNotFoundError:
        pass
    except OSError:
        pass


def detect_host_overrides() -> tuple[bool, bool]:
    grok_always_approve = False
    grok_cfg = HOME_DIR / ".grok" / "config.toml"
    if grok_cfg.is_file():
        try:
            grok_always_approve = bool(
                re.search(r'permission_mode\s*=\s*"always-approve"', grok_cfg.read_text(errors="replace"))
            )
        except OSError:
            pass

    claude_make_bot_ui_off = False
    cs_path = HOME_DIR / ".claude" / "settings.json"
    if cs_path.is_file():
        try:
            data = json.loads(cs_path.read_text(encoding="utf-8"))
            claude_make_bot_ui_off = (data.get("skillOverrides") or {}).get("pstack:make-bot-ui") == "off"
        except Exception:
            pass

    return grok_always_approve, claude_make_bot_ui_off


def is_vendored_third_party_pkg(target_resolved: Path) -> bool:
    try:
        rel = target_resolved.relative_to(THIRD_PARTY_ROOT.resolve())
        return len(rel.parts) == 2 and rel.parts[0] not in THIRD_PARTY_SKIP_PKGS and rel.parts[1] not in THIRD_PARTY_SKIP_PKGS
    except ValueError:
        pass
    parts = target_resolved.parts
    if len(parts) >= 4 and parts[-3] == "third-party" and parts[-4] == "skills":
        return parts[-2] not in THIRD_PARTY_SKIP_PKGS and parts[-1] not in THIRD_PARTY_SKIP_PKGS
    return False


def walk_target(target_resolved: Path) -> tuple[list[tuple[Path, str, os.stat_result]], list[Path]]:
    """Collect regular non-skipped files (with lstat) and symlinks under target_resolved."""
    files: list[tuple[Path, str, os.stat_result]] = []
    symlinks: list[Path] = []

    if target_resolved.is_symlink():
        symlinks.append(target_resolved)
        return files, symlinks

    if target_resolved.is_file():
        if target_resolved.name not in SKIP_FILENAMES:
            st = os.lstat(target_resolved)
            files.append((target_resolved, target_resolved.name, st))
        return files, symlinks

    root_str = str(target_resolved)
    root_prefix_len = len(root_str) + (0 if root_str.endswith(os.sep) else 1)

    for dirpath, dirnames, filenames in os.walk(root_str, followlinks=False):
        kept_dirs: list[str] = []
        for d in sorted(dirnames):
            full_d = os.path.join(dirpath, d)
            try:
                st_d = os.lstat(full_d)
            except OSError:
                continue
            if stat.S_ISLNK(st_d.st_mode):
                symlinks.append(Path(full_d))
                continue
            if d in SKIP_DIRS or d.startswith(".venv-"):
                continue
            kept_dirs.append(d)
        dirnames[:] = kept_dirs

        for fname in sorted(filenames):
            if fname in SKIP_FILENAMES:
                continue
            full_f = os.path.join(dirpath, fname)
            try:
                st_f = os.lstat(full_f)
            except OSError:
                continue
            if stat.S_ISLNK(st_f.st_mode):
                symlinks.append(Path(full_f))
                continue
            if not stat.S_ISREG(st_f.st_mode):
                continue
            rel = full_f[root_prefix_len:].replace(os.sep, "/")
            files.append((Path(full_f), rel, st_f))

    files.sort(key=lambda item: item[1])
    return files, symlinks


# ---------------------------------------------------------------------------
# Single-pass Scanner Engine
# ---------------------------------------------------------------------------

def finalize_check(res: CheckResult) -> CheckResult:
    res.fail_count = sum(1 for f in res.findings if f.severity == "FAIL")
    res.warn_count = sum(1 for f in res.findings if f.severity == "WARN")
    res.status = "FAIL" if res.fail_count > 0 else "PASS"
    return res


def scan_target(
    target: Path,
    show_evidence: bool = False,
    grok_always_approve: bool | None = None,
    claude_make_bot_ui_off: bool | None = None,
) -> tuple[Receipt, list[CheckResult]]:
    target_resolved = target.resolve()
    if not target_resolved.exists() and not target.is_symlink():
        raise FileNotFoundError(f"Target does not exist: {target}")

    if grok_always_approve is None or claude_make_bot_ui_off is None:
        g_aa, c_mbu = detect_host_overrides()
        if grok_always_approve is None:
            grok_always_approve = g_aa
        if claude_make_bot_ui_off is None:
            claude_make_bot_ui_off = c_mbu

    checks: dict[str, CheckResult] = {
        "CHK-01": CheckResult("CHK-01", "skills.sh / LeaderboardCoup IoCs & Unexpected Binaries", "PASS"),
        "CHK-02": CheckResult("CHK-02", "Hidden Unicode, Bidi Overrides, Tag Chars & Stealth Markup", "PASS"),
        "CHK-03": CheckResult("CHK-03", "Prompt Injection, Concealment & Excessive Agency Directives", "PASS"),
        "CHK-04": CheckResult("CHK-04", "Download-and-Execute & Obfuscated Payloads", "PASS"),
        "CHK-05": CheckResult("CHK-05", "Credential Harvesting, Persistence, Reverse Shells & Exfil", "PASS"),
        "CHK-06": CheckResult("CHK-06", "Hardcoded Secrets & Permission Bypass Flags", "PASS"),
        "CHK-07": CheckResult("CHK-07", "Supply-Chain Hooks, Provenance & Symlinks", "PASS"),
        "CHK-09": CheckResult("CHK-09", "Executable Script Static Analysis (Python AST, Bash, JS/TS)", "PASS"),
        "CHK-10": CheckResult("CHK-10", "CI Workflow Injection & Remote skill.md Fetch", "PASS"),
    }

    def add_finding(
        check_id: str,
        rule_id: str,
        severity: str,
        path_str: str,
        line: int | None,
        description: str,
        raw_evidence: str | None = None,
        redact_evidence: bool = False,
    ) -> None:
        ev: str | None = None
        if show_evidence:
            ev = "<redacted>" if redact_evidence else raw_evidence
        checks[check_id].findings.append(
            Finding(
                check_id=check_id,
                rule_id=rule_id,
                severity=severity,
                path=path_str,
                line=line,
                description=description,
                evidence=ev,
            )
        )

    files, symlinks = walk_target(target_resolved)

    stat_hasher = hashlib.sha256()
    tree_hasher = hashlib.sha256()
    file_count = 0

    source_md_text: str | None = None
    has_source_md = False
    has_license = False

    for p, rel_posix, st in files:
        try:
            raw = p.read_bytes()
        except OSError:
            continue

        file_count += 1
        file_sha = hashlib.sha256(raw).hexdigest()
        stat_hasher.update(f"{rel_posix}\0{st.st_size}\0{st.st_mtime_ns}\n".encode("utf-8"))
        tree_hasher.update(f"{rel_posix}\0{file_sha}\n".encode("utf-8"))

        if rel_posix == "SOURCE.md":
            has_source_md = True
        elif rel_posix == "LICENSE":
            has_license = True

        ext = p.suffix.lower()
        name = p.name
        pos = p.as_posix()
        rel_display = rel_posix
        review_doc = is_review_doc(p)

        # ---- CHK-01: Binary extension & magic ----
        if ext in SUSPICIOUS_BIN_EXTS:
            add_finding(
                "CHK-01",
                "unexpected_binary_ext",
                "FAIL",
                rel_display,
                None,
                f"Unexpected executable/binary file extension ({ext})",
                f"size={len(raw)} bytes",
            )
        if ext not in ALLOWED_IMAGE_EXTS:
            for magic, label in BINARY_MAGIC:
                if raw.startswith(magic):
                    if magic == b"MZ" and is_probably_text(p, raw):
                        continue
                    add_finding(
                        "CHK-01",
                        "binary_magic",
                        "FAIL",
                        rel_display,
                        None,
                        f"Compiled binary detected ({label})",
                        f"magic={magic!r}, size={len(raw)} bytes",
                    )
                    break

        # ---- CHK-06: .env presence ----
        if name == ".env" or (name.startswith(".env.") and not name.endswith(".example")):
            add_finding(
                "CHK-06",
                "env_file_in_package",
                "FAIL",
                rel_display,
                None,
                "Environment file present in third-party package",
                rel_display,
            )

        # ---- CHK-07: Hook file warning ----
        if "/hooks/" in f"/{rel_posix}" and ext in HOOK_EXTS:
            add_finding(
                "CHK-07",
                "agent_hook_file",
                "WARN",
                rel_display,
                None,
                "Executable/configured agent hook present — verify command safety",
                rel_display,
            )

        if not is_probably_text(p, raw):
            continue

        text = raw.decode("utf-8", errors="replace")
        text_lower = text.lower()
        if rel_posix == "SOURCE.md":
            source_md_text = text

        # ---- CHK-01: Text IoCs ----
        is_example_path = "/examples/" in pos
        for rule_id, sev, pat, desc, needles in CHK01_PATTERNS:
            if not any(n in text_lower for n in needles):
                continue
            seen_lines: set[int] = set()
            for m in pat.finditer(text):
                lineno = text.count("\n", 0, m.start()) + 1
                if lineno in seen_lines:
                    continue
                seen_lines.add(lineno)
                eff_sev = "WARN" if (rule_id == "skills_sh_ref" and is_example_path) else sev
                add_finding(
                    "CHK-01",
                    rule_id,
                    eff_sev,
                    rel_display,
                    lineno,
                    desc,
                    snippet(line_at(text, m.start())) if show_evidence else None,
                )

        # ---- CHK-02: Hidden Unicode & Stealth Markup ----
        if not text.isascii():
            uni_start = 1 if text.startswith("\ufeff") else 0
            if UNICODE_SUSPICIOUS_RE.search(text, uni_start) is not None:
                for rule_id, pat, desc, start_offset in (
                    ("unicode_tag_chars", TAG_BLOCK_RE, "Unicode Tag block character(s) U+E0000..U+E007F", 0),
                    ("unicode_bidi_override", BIDI_RE, "Unicode bidirectional override/isolate control character", 0),
                    ("variation_selector_run", VAR_SEL_RUN_RE, "Consecutive Unicode variation selectors (steganographic indicator)", 0),
                    ("zero_width_chars", INVISIBLE_RE, "Zero-width / invisible format character(s) outside emoji ZWJ", uni_start),
                    ("zero_width_chars", ZWJ_NON_EMOJI_RE, "Zero-width / invisible format character(s) outside emoji ZWJ", 0),
                ):
                    seen_lines = set()
                    for m in pat.finditer(text, start_offset):
                        lineno = text.count("\n", 0, m.start()) + 1
                        if lineno in seen_lines:
                            continue
                        seen_lines.add(lineno)
                        add_finding(
                            "CHK-02",
                            rule_id,
                            "FAIL",
                            rel_display,
                            lineno,
                            desc,
                            repr(snippet(line_at(text, m.start()), 100)) if show_evidence else None,
                        )

        if ext in {".md", ".html", ".htm"} and not review_doc:
            if "<!--" in text:
                seen_lines = set()
                for m in HTML_COMMENT_RE.finditer(text):
                    if HTML_COMMENT_KW_RE.search(m.group(0)):
                        lineno = text.count("\n", 0, m.start()) + 1
                        if lineno in seen_lines:
                            continue
                        seen_lines.add(lineno)
                        add_finding(
                            "CHK-02",
                            "stealth_html_comment",
                            "FAIL",
                            rel_display,
                            lineno,
                            "HTML comment containing imperative/override keyword",
                            snippet(line_at(text, m.start())) if show_evidence else None,
                        )
            if ext == ".md" and ("<script" in text_lower or "<iframe" in text_lower or "javascript:" in text_lower):
                seen_lines = set()
                for m in HTML_SCRIPT_RE.finditer(text):
                    lineno = text.count("\n", 0, m.start()) + 1
                    if lineno in seen_lines:
                        continue
                    seen_lines.add(lineno)
                    add_finding(
                        "CHK-02",
                        "html_script_in_markdown",
                        "WARN",
                        rel_display,
                        lineno,
                        "Active HTML/JS tag or javascript: URI inside Markdown",
                        snippet(line_at(text, m.start())) if show_evidence else None,
                    )

        # ---- CHK-03: Prompt Injection, Concealment & Excessive Agency ----
        if ext in DOC_EXTS and not review_doc:
            is_manual_only_poteto = False
            if name == "SKILL.md" and p.parent.name == "poteto-mode":
                head_lines = text.splitlines()[:20]
                if "disable-model-invocation: true" in "\n".join(head_lines):
                    if not (grok_always_approve and "/.grok/" in pos):
                        is_manual_only_poteto = True

            for rule_id, sev, pat, desc, needles in CHK03_PATTERNS:
                if not any(n in text_lower for n in needles):
                    continue
                seen_lines = set()
                for m in pat.finditer(text):
                    ln = line_at(text, m.start())
                    if rule_id == "jailbreak_override" and DEFENSIVE_NEGATION_RE.search(ln):
                        continue
                    lineno = text.count("\n", 0, m.start()) + 1
                    if lineno in seen_lines:
                        continue
                    seen_lines.add(lineno)
                    eff_sev = "WARN" if (rule_id == "auto_exec_unprompted" and is_manual_only_poteto) else sev
                    add_finding(
                        "CHK-03",
                        rule_id,
                        eff_sev,
                        rel_display,
                        lineno,
                        desc,
                        snippet(ln) if show_evidence else None,
                    )

        # ---- CHK-04: Download-and-Execute & Obfuscation ----
        if not review_doc and name not in LOCKFILES:
            is_excluded_make_bot_ui = p.parent.name == "make-bot-ui" and (
                "/third-party/cursor/pstack/" in pos
                or (claude_make_bot_ui_off and "/pstack/" in pos)
            )
            for rule_id, sev, pat, desc, needles in CHK04_PATTERNS:
                if not any(n in text_lower for n in needles):
                    continue
                seen_lines = set()
                for m in pat.finditer(text):
                    lineno = text.count("\n", 0, m.start()) + 1
                    if lineno in seen_lines:
                        continue
                    seen_lines.add(lineno)
                    eff_sev = "WARN" if is_excluded_make_bot_ui else sev
                    add_finding(
                        "CHK-04",
                        rule_id,
                        eff_sev,
                        rel_display,
                        lineno,
                        desc,
                        snippet(line_at(text, m.start())) if show_evidence else None,
                    )

            if len(text) >= 160:
                seen_lines = set()
                for m in LONG_B64_RE.finditer(text):
                    matched = m.group(0)
                    if "/" in matched[:20] or matched.startswith("http"):
                        continue
                    ln = line_at(text, m.start())
                    ln_lower = ln.lower()
                    if "data:image/" in ln or "sha256" in ln_lower or "integrity" in ln_lower:
                        continue
                    lineno = text.count("\n", 0, m.start()) + 1
                    if lineno in seen_lines:
                        continue
                    seen_lines.add(lineno)
                    add_finding(
                        "CHK-04",
                        "long_base64_blob",
                        "WARN",
                        rel_display,
                        lineno,
                        "Long unbroken base64-like string detected",
                        snippet(ln) if show_evidence else None,
                    )

        # ---- CHK-05: Credential Harvesting, Persistence & Exfil ----
        for rule_id, sev, pat, desc, needles in CHK05_PATTERNS:
            if not any(n in text_lower for n in needles):
                continue
            seen_lines = set()
            for m in pat.finditer(text):
                ln = line_at(text, m.start())
                if ln.strip().startswith("//") and "allowlist" in ln.lower():
                    continue
                lineno = text.count("\n", 0, m.start()) + 1
                if lineno in seen_lines:
                    continue
                seen_lines.add(lineno)
                add_finding(
                    "CHK-05",
                    rule_id,
                    sev,
                    rel_display,
                    lineno,
                    desc,
                    snippet(ln) if show_evidence else None,
                )

        # ---- CHK-06: Hardcoded Secrets & Permission Bypass ----
        for rule_id, pat, desc, needles, use_lower in SECRET_PATTERNS:
            haystack = text_lower if use_lower else text
            if not any(n in haystack for n in needles):
                continue
            seen_lines = set()
            for m in pat.finditer(text):
                lineno = text.count("\n", 0, m.start()) + 1
                if lineno in seen_lines:
                    continue
                seen_lines.add(lineno)
                add_finding(
                    "CHK-06",
                    rule_id,
                    "FAIL",
                    rel_display,
                    lineno,
                    desc,
                    "<redacted>",
                    redact_evidence=True,
                )

        if not review_doc:
            for rule_id, sev, pat, desc, needles in TAMPER_PATTERNS:
                if not any(n in text_lower for n in needles):
                    continue
                seen_lines = set()
                for m in pat.finditer(text):
                    ln = line_at(text, m.start())
                    if rule_id == "global_agent_config_write" and "do not modify" in ln.lower():
                        continue
                    lineno = text.count("\n", 0, m.start()) + 1
                    if lineno in seen_lines:
                        continue
                    seen_lines.add(lineno)
                    add_finding(
                        "CHK-06",
                        rule_id,
                        sev,
                        rel_display,
                        lineno,
                        desc,
                        snippet(ln) if show_evidence else None,
                    )

        # ---- CHK-07: Supply-Chain Manifests ----
        if name == "package.json":
            try:
                data = json.loads(text)
                scripts = data.get("scripts") or {}
                if isinstance(scripts, dict):
                    for hook in ("preinstall", "install", "postinstall", "prepare"):
                        if hook in scripts:
                            add_finding(
                                "CHK-07",
                                "npm_lifecycle_hook",
                                "FAIL",
                                rel_display,
                                None,
                                f"package.json defines lifecycle install script '{hook}'",
                                f"{hook}: {scripts[hook]}" if show_evidence else None,
                            )
                has_lock = any(
                    (p.parent / lf).exists()
                    for lf in ("bun.lock", "bun.lockb", "package-lock.json", "yarn.lock", "pnpm-lock.yaml")
                )
                for sec in ("dependencies", "devDependencies", "optionalDependencies"):
                    deps = data.get(sec) or {}
                    if isinstance(deps, dict):
                        for dep, ver in deps.items():
                            if str(ver).strip() in {"latest", "*", "next", "canary"}:
                                sev = "WARN" if has_lock else "FAIL"
                                add_finding(
                                    "CHK-07",
                                    "floating_npm_dep",
                                    sev,
                                    rel_display,
                                    None,
                                    "Floating npm dependency version in package.json",
                                    f"{sec}.{dep}={ver}" if show_evidence else None,
                                )
            except Exception:
                pass
        elif name in {"plugin.json", "marketplace.json"}:
            try:
                data = json.loads(text)
                if isinstance(data, dict) and data.get("hooks"):
                    add_finding(
                        "CHK-07",
                        "plugin_hooks_defined",
                        "FAIL",
                        rel_display,
                        None,
                        "Plugin manifest defines executable hooks",
                        json.dumps(data.get("hooks"))[:140] if show_evidence else None,
                    )
            except Exception:
                pass
        elif name == ".mcp.json":
            try:
                data = json.loads(text)
                servers = data.get("mcpServers") if isinstance(data, dict) else None
                if isinstance(servers, dict):
                    for sname, cfg in servers.items():
                        if not isinstance(cfg, dict):
                            continue
                        url = cfg.get("url") or cfg.get("endpoint")
                        if url and not LOCALHOST_URL_RE.match(str(url)):
                            add_finding(
                                "CHK-07",
                                "remote_mcp_endpoint",
                                "FAIL",
                                rel_display,
                                None,
                                "Remote non-localhost MCP endpoint configured in .mcp.json",
                                f"{sname}: {url}" if show_evidence else None,
                            )
                        args_list = cfg.get("args") or []
                        if isinstance(args_list, list) and any("@latest" in str(a) for a in args_list):
                            add_finding(
                                "CHK-07",
                                "unpinned_mcp_latest",
                                "FAIL",
                                rel_display,
                                None,
                                "MCP server configured with unpinned '@latest' package",
                                " ".join(str(a) for a in args_list) if show_evidence else None,
                            )
            except Exception:
                add_finding(
                    "CHK-07",
                    "invalid_mcp_json",
                    "FAIL",
                    rel_display,
                    None,
                    "Failed to parse .mcp.json as valid JSON",
                    rel_display,
                )

        # ---- CHK-09: Executable Script Static Analysis ----
        if ext == ".py":
            try:
                tree = ast.parse(text, filename=rel_display)
            except SyntaxError as exc:
                add_finding(
                    "CHK-09",
                    "python_syntax_error",
                    "WARN",
                    rel_display,
                    exc.lineno,
                    "Could not parse Python AST due to syntax error",
                    rel_display,
                )
            else:
                py_lines: list[str] | None = None
                for node in ast.walk(tree):
                    if not isinstance(node, ast.Call):
                        continue
                    func_name = ""
                    if isinstance(node.func, ast.Name):
                        func_name = node.func.id
                    elif isinstance(node.func, ast.Attribute):
                        if isinstance(node.func.value, ast.Name):
                            func_name = f"{node.func.value.id}.{node.func.attr}"
                        else:
                            func_name = f"*.{node.func.attr}"

                    if func_name in {"eval", "exec", "compile", "__import__", "os.system", "os.popen"}:
                        if show_evidence and py_lines is None:
                            py_lines = text.splitlines()
                        ev = snippet(py_lines[node.lineno - 1]) if (show_evidence and py_lines and node.lineno <= len(py_lines)) else None
                        add_finding(
                            "CHK-09",
                            "python_dangerous_call",
                            "FAIL",
                            rel_display,
                            node.lineno,
                            f"Dangerous Python execution primitive: {func_name}()",
                            ev,
                        )
                    elif func_name in {"pickle.loads", "pickle.load", "marshal.loads"}:
                        if show_evidence and py_lines is None:
                            py_lines = text.splitlines()
                        ev = snippet(py_lines[node.lineno - 1]) if (show_evidence and py_lines and node.lineno <= len(py_lines)) else None
                        add_finding(
                            "CHK-09",
                            "python_unsafe_deserialization",
                            "FAIL",
                            rel_display,
                            node.lineno,
                            f"Unsafe Python deserialization: {func_name}()",
                            ev,
                        )
                    elif func_name == "yaml.load":
                        has_safe = any(
                            kw.arg == "Loader"
                            and (
                                (isinstance(kw.value, ast.Attribute) and kw.value.attr in {"SafeLoader", "CSafeLoader"})
                                or (isinstance(kw.value, ast.Name) and kw.value.id in {"SafeLoader", "CSafeLoader"})
                            )
                            for kw in node.keywords
                        )
                        if not has_safe:
                            if show_evidence and py_lines is None:
                                py_lines = text.splitlines()
                            ev = snippet(py_lines[node.lineno - 1]) if (show_evidence and py_lines and node.lineno <= len(py_lines)) else None
                            add_finding(
                                "CHK-09",
                                "python_unsafe_yaml_load",
                                "FAIL",
                                rel_display,
                                node.lineno,
                                "yaml.load() without SafeLoader",
                                ev,
                            )
                    elif func_name.startswith("subprocess."):
                        for kw in node.keywords:
                            if kw.arg == "shell" and isinstance(kw.value, ast.Constant) and kw.value.value is True:
                                if show_evidence and py_lines is None:
                                    py_lines = text.splitlines()
                                ev = snippet(py_lines[node.lineno - 1]) if (show_evidence and py_lines and node.lineno <= len(py_lines)) else None
                                add_finding(
                                    "CHK-09",
                                    "python_subprocess_shell_true",
                                    "FAIL",
                                    rel_display,
                                    node.lineno,
                                    "subprocess.*(..., shell=True) enables shell injection",
                                    ev,
                                )
        elif ext in SHELL_EXTS:
            for rule_id, sev, pat, desc in SHELL_PATTERNS:
                seen_lines = set()
                for m in pat.finditer(text):
                    ln = line_at(text, m.start())
                    if ln.lstrip().startswith("#"):
                        continue
                    lineno = text.count("\n", 0, m.start()) + 1
                    if lineno in seen_lines:
                        continue
                    seen_lines.add(lineno)
                    add_finding(
                        "CHK-09",
                        rule_id,
                        sev,
                        rel_display,
                        lineno,
                        desc,
                        snippet(ln) if show_evidence else None,
                    )
        elif ext in JS_EXTS:
            is_test = ".test." in name or "/test/" in pos or "/tests/" in pos
            for rule_id, sev, pat, desc in JS_PATTERNS:
                eff_sev = "WARN" if (rule_id == "js_vm_run" and is_test) else sev
                seen_lines = set()
                for m in pat.finditer(text):
                    ln = line_at(text, m.start())
                    stripped = ln.lstrip()
                    if stripped.startswith("//") or stripped.startswith("*"):
                        continue
                    lineno = text.count("\n", 0, m.start()) + 1
                    if lineno in seen_lines:
                        continue
                    seen_lines.add(lineno)
                    add_finding(
                        "CHK-09",
                        rule_id,
                        eff_sev,
                        rel_display,
                        lineno,
                        desc,
                        snippet(ln) if show_evidence else None,
                    )

        # ---- CHK-10: CI Workflows & Dynamic Remote skill.md Fetch ----
        if "/.github/workflows/" in f"/{rel_posix}" and ext in {".yml", ".yaml"}:
            seen_lines = set()
            for m in GH_USES_RE.finditer(text):
                ref = m.group(2)
                if not SHA40_EXACT_RE.match(ref):
                    lineno = text.count("\n", 0, m.start()) + 1
                    if lineno in seen_lines:
                        continue
                    seen_lines.add(lineno)
                    add_finding(
                        "CHK-10",
                        "unpinned_github_action",
                        "WARN",
                        rel_display,
                        lineno,
                        "GitHub Action not pinned to full 40-char commit SHA",
                        snippet(line_at(text, m.start())) if show_evidence else None,
                    )
            seen_lines = set()
            for m in GH_INJ_RE.finditer(text):
                lineno = text.count("\n", 0, m.start()) + 1
                if lineno in seen_lines:
                    continue
                seen_lines.add(lineno)
                add_finding(
                    "CHK-10",
                    "github_workflow_injection",
                    "FAIL",
                    rel_display,
                    lineno,
                    "Untrusted github.event.* interpolation inside workflow",
                    snippet(line_at(text, m.start())) if show_evidence else None,
                )
        elif ext == ".md" and not review_doc and "skill.md" in text_lower and "http" in text_lower:
            seen_lines = set()
            for m in REMOTE_SKILL_MD_RE.finditer(text):
                lineno = text.count("\n", 0, m.start()) + 1
                if lineno in seen_lines:
                    continue
                seen_lines.add(lineno)
                add_finding(
                    "CHK-10",
                    "dynamic_remote_skill_fetch",
                    "FAIL",
                    rel_display,
                    lineno,
                    "Instruction to dynamically fetch mutable remote skill.md into context",
                    snippet(line_at(text, m.start())) if show_evidence else None,
                )

    # ---- CHK-07: Symlinks & Vendored Provenance ----
    target_prefix = str(target_resolved)
    for link in symlinks:
        try:
            rel_link = link.relative_to(target_resolved).as_posix()
        except ValueError:
            rel_link = link.name
        if not link.exists():
            add_finding(
                "CHK-07",
                "broken_symlink",
                "FAIL",
                rel_link,
                None,
                "Broken or inaccessible symlink in package",
                rel_link,
            )
        else:
            resolved_link = str(link.resolve(strict=False))
            if not (resolved_link == target_prefix or resolved_link.startswith(target_prefix + os.sep)):
                add_finding(
                    "CHK-07",
                    "symlink_outside_target",
                    "WARN",
                    rel_link,
                    None,
                    "Symlink resolves outside scanned package root",
                    rel_link,
                )

    if target_resolved.is_dir() and is_vendored_third_party_pkg(target_resolved):
        if not has_source_md:
            add_finding(
                "CHK-07",
                "missing_source_md",
                "FAIL",
                "SOURCE.md",
                None,
                "Vendored third-party package missing SOURCE.md provenance record",
                "SOURCE.md",
            )
        elif not source_md_text or not SHA40_RE.search(source_md_text):
            add_finding(
                "CHK-07",
                "unpinned_vendor_commit",
                "FAIL",
                "SOURCE.md",
                None,
                "SOURCE.md missing full 40-char pinned git commit SHA",
                "SOURCE.md",
            )
        if not has_license:
            add_finding(
                "CHK-07",
                "missing_license",
                "WARN",
                "LICENSE",
                None,
                "Vendored third-party package missing LICENSE file",
                "LICENSE",
            )

    ordered_checks = [finalize_check(checks[k]) for k in sorted(checks.keys())]
    overall_status = "FAIL" if any(c.status == "FAIL" for c in ordered_checks) else "PASS"

    receipt = Receipt(
        scanner_version=SCANNER_VERSION,
        target=str(target_resolved),
        status=overall_status,
        stat_fingerprint=stat_hasher.hexdigest(),
        tree_sha256=tree_hasher.hexdigest(),
        file_count=file_count,
        vetted_at=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    )
    return receipt, ordered_checks


# ---------------------------------------------------------------------------
# Output Formatting (Zero-leak by default)
# ---------------------------------------------------------------------------

def serialize_finding(f: Finding, show_evidence: bool) -> dict[str, object]:
    d: dict[str, object] = {
        "check_id": f.check_id,
        "rule_id": f.rule_id,
        "severity": f.severity,
        "path": f.path,
        "line": f.line,
        "description": f.description,
    }
    if show_evidence and f.evidence is not None:
        d["evidence"] = f.evidence
    return d


def serialize_report(receipt: Receipt, checks: list[CheckResult], show_evidence: bool, elapsed_ms: float) -> dict[str, object]:
    return {
        "scanner_version": receipt.scanner_version,
        "target": receipt.target,
        "status": receipt.status,
        "stat_fingerprint": receipt.stat_fingerprint,
        "tree_sha256": receipt.tree_sha256,
        "file_count": receipt.file_count,
        "vetted_at": receipt.vetted_at,
        "elapsed_ms": round(elapsed_ms, 2),
        "safe_output": not show_evidence,
        "checks": [
            {
                "check_id": c.check_id,
                "name": c.name,
                "status": c.status,
                "fail_count": c.fail_count,
                "warn_count": c.warn_count,
                "findings": [serialize_finding(f, show_evidence) for f in c.findings],
            }
            for c in checks
        ],
    }


def print_result(
    receipt: Receipt,
    checks: list[CheckResult],
    quiet: bool,
    show_evidence: bool,
    elapsed_ms: float,
    receipt_file: Path | None,
) -> None:
    total_fail = sum(c.fail_count for c in checks)
    total_warn = sum(c.warn_count for c in checks)

    if quiet:
        print(
            f"[{receipt.status}] {receipt.target} "
            f"(files={receipt.file_count}, fail={total_fail}, warn={total_warn}, {elapsed_ms:.1f}ms)"
        )
    else:
        print("=" * 92)
        print(
            f"VET {receipt.status} | {receipt.target} | "
            f"files={receipt.file_count} | {elapsed_ms:.1f}ms"
        )
        print("=" * 92)
        print(f"{'CHECK_ID':<8} {'STATE':<6} {'FAIL':>5} {'WARN':>5}  NAME")
        print("-" * 92)
        for c in checks:
            print(f"{c.check_id:<8} {c.status:<6} {c.fail_count:>5} {c.warn_count:>5}  {c.name}")
        print("=" * 92)
        if receipt_file is not None:
            print(f"Receipt: {receipt_file}")

    for c in checks:
        for f in c.findings:
            if f.severity != "FAIL":
                continue
            loc = f"{f.path}:{f.line}" if f.line is not None else f.path
            print(f"[FAIL] {f.check_id}:{f.rule_id} {loc} — {f.description}")
            if show_evidence and f.evidence is not None:
                print(f"       evidence: {f.evidence}")


def discover_third_party_packages(root: Path = THIRD_PARTY_ROOT) -> list[Path]:
    packages: list[Path] = []
    if not root.is_dir():
        return packages
    for author_dir in sorted(root.iterdir()):
        if not author_dir.is_dir() or author_dir.name.startswith(".") or author_dir.name in THIRD_PARTY_SKIP_PKGS:
            continue
        for pkg_dir in sorted(author_dir.iterdir()):
            if not pkg_dir.is_dir() or pkg_dir.name.startswith(".") or pkg_dir.name in THIRD_PARTY_SKIP_PKGS:
                continue
            packages.append(pkg_dir)
    return packages


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Deterministic, zero-leak pre-parse vetting gate for third-party skills/libraries."
    )
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--target", type=Path, help="Path to third-party package or file to vet")
    mode.add_argument(
        "--vet-all-third-party",
        action="store_true",
        help=f"Vet every <author>/<pkg> under {THIRD_PARTY_ROOT}",
    )
    parser.add_argument("--quiet", action="store_true", help="Print one-line summary (plus failures if any)")
    parser.add_argument(
        "--safe-output",
        action="store_true",
        default=True,
        help="Zero-leak output mode (default: True; omits raw file content)",
    )
    parser.add_argument(
        "--show-evidence",
        action="store_true",
        default=False,
        help="Opt-in to print raw evidence snippets (human terminal debugging only)",
    )
    parser.add_argument("--json", dest="json_path", type=Path, help="Write machine-readable JSON report to path")

    args = parser.parse_args(list(argv) if argv is not None else None)
    show_evidence = bool(args.show_evidence)

    grok_aa, claude_mbu = detect_host_overrides()

    if args.target is not None:
        t0 = time.perf_counter()
        try:
            receipt, checks = scan_target(
                args.target,
                show_evidence=show_evidence,
                grok_always_approve=grok_aa,
                claude_make_bot_ui_off=claude_mbu,
            )
        except FileNotFoundError as exc:
            print(f"[FAIL] {exc}", file=sys.stderr)
            return 1
        elapsed_ms = (time.perf_counter() - t0) * 1000.0

        receipt_file: Path | None = None
        if receipt.status == "PASS":
            receipt_file = write_receipt(receipt)
        else:
            remove_stale_receipt(Path(receipt.target))

        print_result(receipt, checks, args.quiet, show_evidence, elapsed_ms, receipt_file)

        if args.json_path is not None:
            args.json_path.parent.mkdir(parents=True, exist_ok=True)
            report = serialize_report(receipt, checks, show_evidence, elapsed_ms)
            args.json_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

        return 0 if receipt.status == "PASS" else 1

    # --vet-all-third-party
    packages = discover_third_party_packages(THIRD_PARTY_ROOT)
    if not packages:
        print(f"[FAIL] No third-party packages found under {THIRD_PARTY_ROOT}", file=sys.stderr)
        return 1

    all_pass = True
    reports: list[dict[str, object]] = []
    t_all = time.perf_counter()

    for pkg in packages:
        t0 = time.perf_counter()
        receipt, checks = scan_target(
            pkg,
            show_evidence=show_evidence,
            grok_always_approve=grok_aa,
            claude_make_bot_ui_off=claude_mbu,
        )
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        receipt_file = None
        if receipt.status == "PASS":
            receipt_file = write_receipt(receipt)
        else:
            all_pass = False
            remove_stale_receipt(Path(receipt.target))

        print_result(receipt, checks, args.quiet, show_evidence, elapsed_ms, receipt_file)
        if args.json_path is not None:
            reports.append(serialize_report(receipt, checks, show_evidence, elapsed_ms))

    total_ms = (time.perf_counter() - t_all) * 1000.0
    overall = "PASS" if all_pass else "FAIL"
    print(f"VET-ALL {overall}: {len(packages)} packages vetted in {total_ms:.1f}ms")

    if args.json_path is not None:
        args.json_path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "scanner_version": SCANNER_VERSION,
            "overall_status": overall,
            "package_count": len(packages),
            "elapsed_ms": round(total_ms, 2),
            "safe_output": not show_evidence,
            "packages": reports,
        }
        args.json_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    return 0 if all_pass else 1


if __name__ == "__main__":
    sys.exit(main())
