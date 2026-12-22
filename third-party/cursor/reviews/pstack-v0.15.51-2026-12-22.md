# Review: pstack 0.15.51, pinned 2026-12-22

| Field | Value |
| --- | --- |
| Reviewed tree | `cursor/plugins` at `559923e0c8236ab1ca43d0ccf56a634248053548`, path `harness/pstack/claude-code/` (git tree `345e9e6a`) and `pstack/` (git tree `defc4895`) |
| Reviewed | 2026-12-22, via deterministic static scanner (`audit_skills_stack.py`, zero scripts executed) plus full diff audit against `v0.15.48` (`ca782ed8`). |
| Verdict | **Safe with named exclusions.** Not safe to install from the upstream marketplace as-is. |
| Status | vetted with exclusions |

## Delta from v0.15.48 (`ca782ed8`)

- **New skill:** `skills/no-prose/SKILL.md` (`disable-model-invocation: true`). Pure prose/ablation audit skill with zero scripts, zero network access, and explicit prohibition against deleting operational/security guardrails without enforcing code.
- **Statechart Lean backend:** `skills/statechart/scripts/lean/` + `test/lean-*`. Downloads Lean 4.34.1 via `mise` with pinned **SHA-256 checksums** (`toolchain.ts`) and spawns local `lean`/`lake` without shell interpolation (`node:child_process` `spawn` with arg arrays).
- **Docs/playbook updates:** `README.md`, `docs/guide/06-verify-and-ship.md`, `docs/guide/09-make-it-yours.md`, `skills/poteto-help/`, `skills/poteto-mode/playbooks/eval.md` (adds stricter preregistration, blinding, and zero-contamination transcript checks; retains workspace-scoped transcript restriction).
- **Zero prompt injection, telemetry, hidden Unicode, hooks, MCP servers, or compiled binaries** added.

## Exclusions carried forward (unchanged from v0.15.48)

1. **Pinning:** Install only from the local vendored tree at `559923e0c8236ab1ca43d0ccf56a634248053548`, never floating upstream `main`.
2. **`setup-pstack`:** Keep manual-only (`disable-model-invocation: true` / `user-invocable-only`).
3. **`make-bot-ui`:** Omitted from Antigravity (`~/.gemini`) and Grok (`~/.grok`) installs; `"off"` in Claude Code (`~/.claude/settings.json`). Still contains `curl -fsSL https://tailscale.com/install.sh | sudo sh`, `0.0.0.0` binding, and `api2.cursor.sh` requests.
4. **Agents (`poteto-agent`, `comment-sicko`):** Omitted from Antigravity and Grok installs; blocked via `permissions.deny` in Claude Code.
5. **High-impact autonomous skills (`poteto-mode`, `automate-me`, `correct`):** Run only by deliberate choice under a plan-approval workflow; never pair with `always-approve` / `bypassPermissions`.
