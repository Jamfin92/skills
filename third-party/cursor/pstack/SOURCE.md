# Source

| Field | Value |
| --- | --- |
| Upstream repo | https://github.com/cursor/plugins |
| Upstream path | `harness/pstack/claude-code/` (the generated Claude Code build of `pstack/`, the one the upstream `cursor-plugins` marketplace installs) |
| Pinned commit | [`559923e0c8236ab1ca43d0ccf56a634248053548`](https://github.com/cursor/plugins/tree/559923e0c8236ab1ca43d0ccf56a634248053548/harness/pstack/claude-code) (upstream HEAD at vendoring, 2026-12-22). Git tree of the path: `345e9e6a7408d5ef3c5467b141ca678be1854231`. |
| Plugin version | 0.15.51, pinned 2026-12-22 |
| Vendored | 2026-12-22 |
| Modifications | Unmodified. Every file is byte-for-byte identical to upstream at the pinned commit (verified with `diff -rq`). |
| License | MIT, Copyright (c) 2026 Lauren Tan. See [`LICENSE`](LICENSE), which is the upstream file in this directory. |

`SOURCE.md` is the only file added here. It is not part of the upstream plugin directory.

This entry is a Claude Code plugin with 60 skills, not a single skill. It is installed through the local
marketplace manifest at [`../.claude-plugin/marketplace.json`](../.claude-plugin/marketplace.json), so skills are
invoked as `/pstack:<skill>`.
