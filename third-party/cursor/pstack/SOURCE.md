# Source

| Field | Value |
| --- | --- |
| Upstream repo | https://github.com/cursor/plugins |
| Upstream path | `harness/pstack/claude-code/` (the generated Claude Code build of `pstack/`, the one the upstream `cursor-plugins` marketplace installs) |
| Pinned commit | [`ca782ed8b3c2c521cead8e1720d55c3a5dbf2347`](https://github.com/cursor/plugins/tree/ca782ed8b3c2c521cead8e1720d55c3a5dbf2347/harness/pstack/claude-code) (upstream HEAD at vendoring; last commit touching the path is `9e278fe` "feat(pstack): have /reframe list the problems a vague description could be (#1326)", 2026-11-23) |
| Evaluated fork | https://github.com/Jamfin92/plugins, tag [`pstack-v0.15.48-2026-11-24`](https://github.com/Jamfin92/plugins/tree/pstack-v0.15.48-2026-11-24/harness/pstack/claude-code) = the pinned commit. Upstream publishes no tags, so the tag exists only on the fork. Git tree of the path: `7f8353b7412793e2dd572244f52355c52ffc2b79`. |
| Plugin version | 0.15.48, pinned 2026-11-24 (the pinned commit is dated 2026-11-24 UTC) |
| Vendored | 2026-11-24 |
| Modifications | Unmodified. Every file is byte-for-byte identical to upstream at the pinned commit (`git archive` of the path, checked with `diff -r`). |
| License | MIT, Copyright (c) 2026 Lauren Tan. See [`LICENSE`](LICENSE), which is the upstream file in this directory. |

`SOURCE.md` is the only file added here. It is not part of the upstream plugin directory.

This entry is a Claude Code plugin with about 60 skills, not a single skill. It is installed through the local
marketplace manifest at [`../.claude-plugin/marketplace.json`](../.claude-plugin/marketplace.json), so skills are
invoked as `/pstack:<skill>`.
