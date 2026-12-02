# Review: pstack 0.15.48, pinned 2026-11-24

| Field | Value |
| --- | --- |
| Reviewed tree | `cursor/plugins` at `ca782ed8b3c2c521cead8e1720d55c3a5dbf2347`, path `harness/pstack/claude-code/` (git tree `7f8353b`) |
| Fork tag | `Jamfin92/plugins` tag `pstack-v0.15.48-2026-11-24` |
| Reviewed | 2026-11-24, by a read-only reviewer agent with fresh context. No script was run. |
| Verdict | **Safe with named exclusions.** Not safe to install from the upstream marketplace as-is. |
| Status | vetted with exclusions |

## What the plugin contains

- 59 skills and 2 agents (`poteto-agent`, `comment-sicko`). No hooks, no MCP servers, no commands.
- Installing it runs nothing. 58 skills are manual only (`disable-model-invocation: true`). One, `setup-pstack`, is
  model-invocable.
- No prompt injection, telemetry, obfuscated content or bundled binaries were found.

## Findings that need an exclusion

1. **The upstream install is not pinned.** `/plugin install pstack@cursor-plugins` takes the current `main`, not the
   reviewed commit. Install only from the local marketplace manifest in this directory.
2. **`setup-pstack` writes global config.** It writes `~/.claude/rules/pstack-models.md`, which Claude Code loads into
   every session, and it is the one skill the model can start without being asked. It asks before it writes.
3. **`poteto-mode` acts without asking.** `skills/poteto-mode/SKILL.md:78`: "Use any MCP tool. Reversible work and
   external actions (team chat, ticket updates, kicking off evals) proceed without asking." Its playbooks push, open
   pull requests as ready and run `gh pr merge --squash`. `automate-me` also commits and opens a pull request.
4. **`correct` edits the agent instruction file**, which the Claude Code adapter maps to `CLAUDE.md`.
5. **`make-bot-ui`** runs `curl -fsSL https://tailscale.com/install.sh | sudo sh`, runs `sudo tailscale up`, binds a
   server to `0.0.0.0` and posts to `api2.cursor.sh`.
6. **Agents.** `poteto-agent` carries a Cursor model slug (`claude-opus-5-5-xhigh-fast`) that is only safe when every
   spawn passes `model` explicitly. `comment-sicko` deletes comments although its text says "Report only", and it has no
   tool limits.

## Findings that need no exclusion

- `poteto-mode/scripts/bootstrap.ts` runs `bun install --frozen-lockfile` on first use of `watch-pr`. `commander` is
  pinned; `typescript` and `bun-types` are `latest` in `package.json` but locked by hash. `watch-pr` only reads from
  GitHub.
- `statechart` downloads `tla2tools.jar` 1.7.4 (sha256-pinned) and installs `java@temurin-25` (not pinned) through
  `mise` on first run. Its ~400 files are mostly expected test outputs.
- `recall`, `reflect`, `automate-me` and `show-me-your-work` read the current workspace's session transcripts, which
  can hold printed secrets. Each limits itself to the current workspace.
- `worktree-audit.sh` runs `command -v origin`, so a binary named `origin` on `PATH` would be run.

## Exclusions applied on this machine (user settings, not edits to the vendored files)

| Exclusion | Setting |
| --- | --- |
| `setup-pstack` hidden from the model, still runnable by hand | `skillOverrides["pstack:setup-pstack"] = "user-invocable-only"` |
| `make-bot-ui` off | `skillOverrides["pstack:make-bot-ui"] = "off"` |
| Both agents blocked | `permissions.deny`: `Agent(pstack:poteto-agent)`, `Agent(pstack:comment-sicko)` |

Run only by a deliberate choice, and only under a plan-approval workflow: `poteto-mode` and its playbooks,
`automate-me`, `correct`, `swarm`, `arena`, `interrogate`, `recall`.

Fine to invoke by hand: `unslop`, `why`, `how`, `tdd`, `blast-radius`, `technical-writing`, `create-verification-skill`,
`maintain-verification-skill`, `statechart`, and the `principle-*` skills.
