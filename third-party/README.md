# Third-party skills

Skills written by other authors, vendored here so they can be installed from this repo.

## Index by creator

Each skill has one row. The vendored date and pinned commit come from the skill's own `SOURCE.md`.

### Cloudflare

| Skill | Upstream repo | Pinned commit | Vendored | License |
| --- | --- | --- | --- | --- |
| [`security-audit`](cloudflare/security-audit/) | [cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill/tree/c1c8a8c1471069fb0e188eeaff69b8e8db6564a8/skills/security-audit) | [`c1c8a8c`](https://github.com/cloudflare/security-audit-skill/tree/c1c8a8c1471069fb0e188eeaff69b8e8db6564a8) | 2026-11-17 | MIT |

### Cursor (Lauren Tan)

| Skill | Upstream repo | Pinned commit | Vendored | License |
| --- | --- | --- | --- | --- |
| [`pstack`](cursor/pstack/) (plugin, 60 skills) | [cursor/plugins](https://github.com/cursor/plugins/tree/559923e0c8236ab1ca43d0ccf56a634248053548/harness/pstack/claude-code) | [`559923e`](https://github.com/cursor/plugins/tree/559923e0c8236ab1ca43d0ccf56a634248053548) | 2026-12-22 | MIT |

### Emil Kowalski

| Skill | Upstream repo | Pinned commit | Vendored | License |
| --- | --- | --- | --- | --- |
| [`prototype`](emilkowalski/prototype/) | [emilkowalski/skills](https://github.com/emilkowalski/skills/tree/64eb3deb9a5fbfa041faf783e0bc3fd635872e9c/skills/prototype) | [`64eb3de`](https://github.com/emilkowalski/skills/tree/64eb3deb9a5fbfa041faf783e0bc3fd635872e9c) | 2026-11-17 | MIT |

### Jane Street

| Skill | Upstream repo | Pinned commit | Vendored | License |
| --- | --- | --- | --- | --- |
| [`socratic-tutor`](janestreet/socratic-tutor/) | [janestreet/agent_skills](https://github.com/janestreet/agent_skills/tree/45a7e47ad18b692e0df94df5619bc38b482f3d51/socratic-tutor) | [`45a7e47`](https://github.com/janestreet/agent_skills/tree/45a7e47ad18b692e0df94df5619bc38b482f3d51) | 2026-12-02 | MIT |

## Policy

- Third-party skills are vendored **unmodified**. Each skill directory adds only a `SOURCE.md`
  (upstream repo, path, pinned commit, vendored date) and the upstream `LICENSE`, copied verbatim.
- Do not edit the upstream files in place.
- To update a skill, re-vendor it from upstream at a new commit, then bump the pinned commit and
  vendored date in its `SOURCE.md` and in the table above.

## Pre-parse vetting gate

Untrusted third-party skills and libraries must pass deterministic static checks **before** any AI
agent parses their contents (preventing indirect prompt injection during review):

1. Clone or unpack new third-party code into `~/Developer/quarantine/<pkg>`.
2. Run the zero-leak static gate (emits only `PASS`/`FAIL`, rule IDs, and `file:line`; never echoes raw file content):
   ```bash
   python3 scripts/vet-third-party.py --target ~/Developer/quarantine/<pkg>
   ```
3. Only on `PASS` (`exit 0`) is a tree-hash receipt written to `~/.cache/skills-vet/receipts/`.
   The Claude Code `PreToolUse` hook (`matcher: "Skill"`) and Grok `SessionStart` hook (`scripts/pre-parse-guard.py`)
   verify skill receipts before loading skills, with zero hook overhead on normal code reads or shell commands.
4. `link-skills.sh` and `.git/hooks/pre-commit` automatically enforce `vet-third-party.py` before linking or committing.
