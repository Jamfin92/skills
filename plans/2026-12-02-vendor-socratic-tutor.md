# Plan: vendor `socratic-tutor` from janestreet/agent_skills

Status: **approved by the user 2026-12-02**, including the fork tag `vetted-2026-12-02` at the pinned commit.

## Source

| | |
|---|---|
| Creator | Jane Street (`janestreet`) |
| Upstream repo | https://github.com/janestreet/agent_skills |
| Upstream path | `socratic-tutor/` |
| Fork | https://github.com/Jamfin92/agent_skills (created 2026-12-02) |
| Pinned commit | `45a7e47ad18b692e0df94df5619bc38b482f3d51` (upstream `master` head, 2026-11-30) |
| Last change to the skill | `7c6715c29548a3b39d4a9545c698ee4fd17a7213` (2026-11-03) |
| Skill file blob | `93bb7befeb73c41b4354175f9ef765547d4f3506` (`SKILL.md`, 5,243 bytes) |
| Licence | MIT, upstream root `LICENSE.md`, Copyright (c) 2026 Jane Street Group, LLC |

## Survey findings (2026-12-02)

- The skill is a single file, `SKILL.md`. No scripts, no executables, no `allowed-tools` key.
- Safety read: no shell commands, network calls, file writes, credential reads, hooks, settings changes,
  installs or injected instructions.
- Trigger: explicit "teach me / tutor me / quiz me / drill me / help me master" requests only. It says it is not
  for one-off "explain X" questions.
- Overlap: `third-party/cursor/pstack/skills/teach` has a similar purpose and was not compared.

## Steps

1. Fetch `socratic-tutor/SKILL.md` and `LICENSE.md` from the fork at the pinned commit. Check the skill file
   against the blob id above.
2. Write both unmodified into the vendored directory. Store the licence as `LICENSE`, as the other vendored
   skills do.
3. Add `SOURCE.md` in the same table format as `third-party/emilkowalski/prototype/SOURCE.md`: upstream repo,
   fork, upstream path, pinned commit, last skill change, vendored date, "Modifications: none", licence.
4. Rewrite `third-party/README.md` as an index grouped by creator. Each skill gets one row: skill, upstream
   repo, pinned commit (linked), pin date, licence. Take the values for the existing skills from their
   `SOURCE.md` files; do not change any `SOURCE.md` or move any directory. Keep any existing prose in the README
   that is not the list itself.
5. Create the symlink `~/.claude/skills/socratic-tutor` to the vendored directory.
6. Independent review: confirm the bytes match the pinned commit and repeat the safety read.
7. After acceptance, commit on `main`. Push only after a separate confirmation.

## Files touched

- `third-party/janestreet/socratic-tutor/SKILL.md` (new)
- `third-party/janestreet/socratic-tutor/LICENSE` (new)
- `third-party/janestreet/socratic-tutor/SOURCE.md` (new)
- `third-party/README.md` (rewritten as the index by creator and pinned version)
- `~/.claude/skills/socratic-tutor` (new symlink, outside this repo; makes the skill live in every session on
  the machine)
- `plans/2026-12-02-vendor-socratic-tutor.md` (this file)

This checkout is symlinked into `~/.claude/skills`, so it is treated as production. There is no build, deploy or
restart step.

## Decisions

- **Layout by creator and pinned version (decided 2026-12-02): index only.** The directory layout stays
  `third-party/<creator>/<skill>/` with the pin in each `SOURCE.md`. The separation by creator and pinned
  version is the index in `third-party/README.md`. No live paths move.

- **Tag on the fork (decided 2026-12-02): yes.** Tag `vetted-2026-12-02` on `Jamfin92/agent_skills` at the pinned
  commit, so the pin stays findable if upstream rewrites history. `SOURCE.md` records the tag.
