#!/usr/bin/env python3
"""
Skill-scoped pre-parse guard for Claude Code (`PreToolUse` matcher: `Skill`)
and Grok CLI (`SessionStart` `--session-check`).

Zero overhead during normal coding (does not run on Read/Grep/Glob/Bash/Edit/Write).
Runs ONLY when a Skill is invoked (Claude Code) or once at session startup (Grok CLI).

Behavior:
  - Resolves invoked skill name (`<skill>` or `<plugin>:<skill>`) to its real directory.
  - Verifies external receipt in `~/.cache/skills-vet/receipts/<sha256(realpath)>.json`
    via fast `stat_fingerprint` (fallback `tree_sha256` on mtime-only changes).
  - Third-party / plugin skills without a valid receipt (or modified after vetting) -> DENY.
  - First-party / project skills without a receipt -> run `vet-third-party.py --target <dir>`
    synchronously in zero-leak mode; allow iff PASS (receipt cached), DENY on FAIL.
  - On DENY: prints Claude `hookSpecificOutput` JSON (`permissionDecision: "deny"`),
    short stderr message, and exits 2 before the agent parses the skill.
"""

from __future__ import annotations

import hashlib
import json
import os
import stat
import subprocess
import sys
from pathlib import Path


SCANNER_VERSION = "2026.12.22-v1"

HOME_DIR = Path.home()
SKILLS_REPO = Path("/home/jamfin92/Developer/src/github.com/Jamfin92/skills").resolve(strict=False)
THIRD_PARTY_ROOT = (SKILLS_REPO / "third-party").resolve(strict=False)
QUARANTINE_ROOT = (HOME_DIR / "Developer" / "quarantine").resolve(strict=False)
VET_SCRIPT = SKILLS_REPO / "scripts" / "vet-third-party.py"
RECEIPT_DIR = HOME_DIR / ".cache" / "skills-vet" / "receipts"

# Must stay identical to vet-third-party.py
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


def compute_stat_fingerprint(target_resolved: Path) -> str:
    entries: list[tuple[str, int, int]] = []
    if target_resolved.is_file():
        if target_resolved.name not in SKIP_FILENAMES:
            st = os.lstat(target_resolved)
            entries.append((target_resolved.name, st.st_size, st.st_mtime_ns))
    else:
        root_str = str(target_resolved)
        prefix_len = len(root_str) + (0 if root_str.endswith(os.sep) else 1)
        for dirpath, dirnames, filenames in os.walk(root_str, followlinks=False):
            kept: list[str] = []
            for d in sorted(dirnames):
                full_d = os.path.join(dirpath, d)
                try:
                    st_d = os.lstat(full_d)
                except OSError:
                    continue
                if stat.S_ISLNK(st_d.st_mode) or d in SKIP_DIRS or d.startswith(".venv-"):
                    continue
                kept.append(d)
            dirnames[:] = kept

            for fname in sorted(filenames):
                if fname in SKIP_FILENAMES:
                    continue
                full_f = os.path.join(dirpath, fname)
                try:
                    st_f = os.lstat(full_f)
                except OSError:
                    continue
                if stat.S_ISLNK(st_f.st_mode) or not stat.S_ISREG(st_f.st_mode):
                    continue
                rel = full_f[prefix_len:].replace(os.sep, "/")
                entries.append((rel, st_f.st_size, st_f.st_mtime_ns))

    entries.sort(key=lambda e: e[0])
    h = hashlib.sha256()
    for rel, size, mtime_ns in entries:
        h.update(f"{rel}\0{size}\0{mtime_ns}\n".encode("utf-8"))
    return h.hexdigest()


def compute_tree_sha256(target_resolved: Path) -> str:
    entries: list[tuple[str, str]] = []
    if target_resolved.is_file():
        if target_resolved.name not in SKIP_FILENAMES:
            entries.append((target_resolved.name, hashlib.sha256(target_resolved.read_bytes()).hexdigest()))
    else:
        root_str = str(target_resolved)
        prefix_len = len(root_str) + (0 if root_str.endswith(os.sep) else 1)
        for dirpath, dirnames, filenames in os.walk(root_str, followlinks=False):
            kept: list[str] = []
            for d in sorted(dirnames):
                full_d = os.path.join(dirpath, d)
                try:
                    st_d = os.lstat(full_d)
                except OSError:
                    continue
                if stat.S_ISLNK(st_d.st_mode) or d in SKIP_DIRS or d.startswith(".venv-"):
                    continue
                kept.append(d)
            dirnames[:] = kept

            for fname in sorted(filenames):
                if fname in SKIP_FILENAMES:
                    continue
                full_f = os.path.join(dirpath, fname)
                try:
                    st_f = os.lstat(full_f)
                except OSError:
                    continue
                if stat.S_ISLNK(st_f.st_mode) or not stat.S_ISREG(st_f.st_mode):
                    continue
                try:
                    file_sha = hashlib.sha256(Path(full_f).read_bytes()).hexdigest()
                except OSError:
                    continue
                rel = full_f[prefix_len:].replace(os.sep, "/")
                entries.append((rel, file_sha))

    entries.sort(key=lambda e: e[0])
    h = hashlib.sha256()
    for rel, file_sha in entries:
        h.update(f"{rel}\0{file_sha}\n".encode("utf-8"))
    return h.hexdigest()


def receipt_path_for(pkg_resolved: Path) -> Path:
    digest = hashlib.sha256(str(pkg_resolved).encode("utf-8")).hexdigest()
    return RECEIPT_DIR / f"{digest}.json"


def verify_package_receipt(pkg_resolved: Path) -> bool:
    if not pkg_resolved.exists():
        return False

    rpath = receipt_path_for(pkg_resolved)
    if not rpath.is_file():
        return False

    try:
        receipt = json.loads(rpath.read_text(encoding="utf-8"))
    except Exception:
        return False

    if not isinstance(receipt, dict):
        return False
    if receipt.get("scanner_version") != SCANNER_VERSION:
        return False
    if receipt.get("status") != "PASS":
        return False
    if receipt.get("target") != str(pkg_resolved):
        return False

    try:
        current_stat = compute_stat_fingerprint(pkg_resolved)
    except OSError:
        return False

    if current_stat == receipt.get("stat_fingerprint"):
        return True

    try:
        current_tree = compute_tree_sha256(pkg_resolved)
    except OSError:
        return False

    if current_tree == receipt.get("tree_sha256"):
        receipt["stat_fingerprint"] = current_stat
        try:
            tmp = rpath.with_name(f".{rpath.name}.{os.getpid()}.tmp")
            tmp.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
            os.replace(tmp, rpath)
        except OSError:
            pass
        return True

    return False


def is_third_party_root(target_resolved: Path) -> bool:
    s = str(target_resolved)
    return (
        s.startswith(str(THIRD_PARTY_ROOT) + os.sep)
        or s.startswith(str(QUARANTINE_ROOT) + os.sep)
        or "/.claude/plugins/cache/" in s
        or "/.grok/plugins/" in s
        or "/.grok/installed-plugins/" in s
        or "/.gemini/config/plugins/" in s
    )


def resolve_claude_plugin_root(plugin_name: str) -> Path | None:
    inst_file = HOME_DIR / ".claude" / "plugins" / "installed_plugins.json"
    if not inst_file.is_file():
        return None
    try:
        data = json.loads(inst_file.read_text(encoding="utf-8"))
    except Exception:
        return None
    plugins = data.get("plugins") or {}
    for key, entries in plugins.items():
        if key == plugin_name or key.startswith(f"{plugin_name}@"):
            if isinstance(entries, list) and entries:
                ip = entries[0].get("installPath")
                if ip:
                    p = Path(ip).resolve(strict=False)
                    if p.exists():
                        return p
    return None


def resolve_skill_target(skill_name: str, base_cwd: Path) -> tuple[Path | None, bool]:
    """Return (package_or_skill_root, is_strict_third_party) for an invoked skill name."""
    name = skill_name.strip().lstrip("/")
    if not name:
        return None, False

    # Plugin-namespaced skill: e.g., pstack:how
    if ":" in name:
        plugin, subskill = name.split(":", 1)
        plugin_root = resolve_claude_plugin_root(plugin)
        if plugin_root is not None:
            # Prefer whole-plugin receipt if present; else individual skill dir
            skill_dir = (plugin_root / "skills" / subskill).resolve(strict=False)
            if verify_package_receipt(plugin_root):
                return plugin_root, True
            if skill_dir.exists():
                return skill_dir, True
            return plugin_root, True
        return None, False

    # Unqualified skill: search project-local first, then user-level skill dirs
    candidates = [
        base_cwd / ".claude" / "skills" / name,
        base_cwd / ".agents" / "skills" / name,
        base_cwd / ".grok" / "skills" / name,
        HOME_DIR / ".claude" / "skills" / name,
        HOME_DIR / ".agents" / "skills" / name,
        HOME_DIR / ".grok" / "skills" / name,
        HOME_DIR / ".gemini" / "config" / "skills" / name,
    ]
    for cand in candidates:
        if cand.exists() or cand.is_symlink():
            resolved = cand.resolve(strict=False)
            if resolved.exists():
                # If symlink points inside skills/third-party/<author>/<pkg>, use package root
                try:
                    rel_tp = resolved.relative_to(THIRD_PARTY_ROOT)
                    if len(rel_tp.parts) >= 2:
                        pkg_root = (THIRD_PARTY_ROOT / rel_tp.parts[0] / rel_tp.parts[1]).resolve(strict=False)
                        return pkg_root, True
                except ValueError:
                    pass
                return resolved, is_third_party_root(resolved)

    return None, False


def vet_inline(target: Path) -> tuple[bool, str]:
    """Run vet-third-party.py in zero-leak mode on target. Returns (passed, summary)."""
    proc = subprocess.run(
        ["python3", str(VET_SCRIPT), "--target", str(target), "--quiet"],
        text=True,
        capture_output=True,
    )
    msg = (proc.stdout or proc.stderr or "").strip()
    return proc.returncode == 0, msg


def deny(label: str, target: Path, detail: str = "") -> int:
    reason = (
        f"Pre-parse skill gate blocked '{label}' ({target}). "
        f"Run: python3 {VET_SCRIPT} --target {target}"
    )
    if detail:
        reason = f"{reason} | {detail.splitlines()[0]}"
    decision = {
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }
    }
    print(json.dumps(decision))
    print(reason, file=sys.stderr)
    return 2


def run_session_check() -> int:
    """Once-per-session check for Grok CLI installed plugins and third-party skills."""
    targets: list[Path] = []
    for base in (HOME_DIR / ".grok" / "plugins", HOME_DIR / ".grok" / "installed-plugins", HOME_DIR / ".grok" / "skills"):
        if not base.is_dir():
            continue
        for entry in sorted(base.iterdir()):
            if entry.name.startswith("."):
                continue
            if entry.is_dir() or entry.is_symlink():
                resolved = entry.resolve(strict=False)
                if resolved.exists() and resolved.is_dir():
                    targets.append(resolved)

    failed: list[str] = []
    for target in dict.fromkeys(targets):
        if verify_package_receipt(target):
            continue
        if is_third_party_root(target):
            failed.append(f"unvetted/modified third-party skill or plugin: {target}")
        else:
            ok, _ = vet_inline(target)
            if not ok:
                failed.append(f"skill failed static vetting: {target}")

    if failed:
        print("Pre-parse skill gate warning: " + "; ".join(failed), file=sys.stderr)
        return 2
    return 0


def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1] == "--session-check":
        return run_session_check()

    raw = sys.stdin.read()
    if not raw or not raw.strip():
        return 0

    try:
        payload = json.loads(raw)
    except Exception:
        return 0

    if not isinstance(payload, dict):
        return 0

    tool_name = str(payload.get("tool_name") or "")
    if tool_name and tool_name != "Skill":
        return 0

    tool_input = payload.get("tool_input")
    if not isinstance(tool_input, dict):
        return 0

    skill_name = str(tool_input.get("skill") or tool_input.get("name") or "").strip()
    if not skill_name:
        return 0

    cwd_str = payload.get("cwd")
    base_cwd = (
        Path(cwd_str).expanduser().resolve(strict=False)
        if isinstance(cwd_str, str) and cwd_str
        else Path.cwd().resolve(strict=False)
    )

    target, strict_third_party = resolve_skill_target(skill_name, base_cwd)
    if target is None:
        # Built-in slash command or unknown skill not backed by a local skill dir
        return 0

    # 1. Fast receipt check (~5-25ms)
    if verify_package_receipt(target):
        return 0

    # 2. Third-party/plugin skill without valid receipt (or modified after vetting) -> fail closed
    if strict_third_party:
        return deny(skill_name, target, "Missing or invalidated third-party vetting receipt")

    # 3. Uncached local/project skill -> vet deterministically before agent parses it
    ok, summary = vet_inline(target)
    if ok:
        return 0
    return deny(skill_name, target, summary)


if __name__ == "__main__":
    sys.exit(main())
