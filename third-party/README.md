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
| [`pstack`](cursor/pstack/) (plugin, about 60 skills) | [cursor/plugins](https://github.com/cursor/plugins/tree/ca782ed8b3c2c521cead8e1720d55c3a5dbf2347/harness/pstack/claude-code) | [`ca782ed`](https://github.com/cursor/plugins/tree/ca782ed8b3c2c521cead8e1720d55c3a5dbf2347) | 2026-11-24 | MIT |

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
