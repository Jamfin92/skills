# Third-party skills

Skills written by other authors, vendored here so they can be installed from this repo.

| Skill | Author | Upstream | Pinned commit | License |
| --- | --- | --- | --- | --- |
| [`security-audit`](cloudflare/security-audit/) | Cloudflare | [cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill/tree/c1c8a8c1471069fb0e188eeaff69b8e8db6564a8/skills/security-audit) | [`c1c8a8c`](https://github.com/cloudflare/security-audit-skill/tree/c1c8a8c1471069fb0e188eeaff69b8e8db6564a8) | MIT |
| [`prototype`](emilkowalski/prototype/) | Emil Kowalski | [emilkowalski/skills](https://github.com/emilkowalski/skills/tree/85e8e2363b713506e1d5b6e07a0eb2da66be1bc3/skills/prototype) | [`85e8e23`](https://github.com/emilkowalski/skills/tree/85e8e2363b713506e1d5b6e07a0eb2da66be1bc3) | MIT |

## Policy

- Third-party skills are vendored **unmodified**. Each skill directory adds only a `SOURCE.md`
  (upstream repo, path, pinned commit, vendored date) and the upstream `LICENSE`, copied verbatim.
- Do not edit the upstream files in place.
- To update a skill, re-vendor it from upstream at a new commit, then bump the pinned commit and
  vendored date in its `SOURCE.md` and in the table above.
