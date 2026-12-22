# Source — layered package graphs

This skill was built from a post by Matt ([@tantaman](https://x.com/tantaman))
on 22 December 2026:

[https://x.com/tantaman/status/2135392044642365885](https://x.com/tantaman/status/2135392044642365885)

The procedure, checklist, and graph formats in this skill are original. This
file records the source idea in brief and the example graph from the post.

---

## The idea

The author described a simple way to keep LLM-written code from becoming
spaghetti: require a package graph, put every package in a layer, and forbid
edges that invert those layers. Then keep revising until the dependencies and
the layering both make sense.

Follow-up notes from the same thread, paraphrased:

- A core package depending on extensions is a warning sign, even when a first
  glance at the graph looks tidy.
- Packages named `core` and `common` are also warning signs.
- The screenshot is from the author's SQLite rewrite, not from SQLite itself:
  [https://github.com/tantaman/sqlite-mvcc](https://github.com/tantaman/sqlite-mvcc)

---

## Example graph from the post

The screenshot showed a "lang-maker Bedrock workspace" with 23 packages. Layers
ran from foundations at the bottom to products at the top:

| Layer | Role | Packages |
| --- | --- | --- |
| 0 | Foundations and vocabulary | `bedrock/std`, `sqlite/common` |
| 1 | Pure formats, grammar, S3, and JSON | `sqlite/format`, `sqlite/s3`, `sqlite/grammar`, `sqlite/json` |
| 2 | Storage, search, and extensions | `sqlite/storage`, `sqlite/search`, `sqlite/ext` |
| 3 | Runtime and SQL core | `sqlite/runtime`, `sqlite/sql-rows`, `sqlite/sql-core`, `sqlite/sql-search` |
| 4 | SQL planners, executors, and engines | `sqlite/sql-write`, `sqlite/sql-plan`, `sqlite/sql-repl`, `sqlite/sql-branch`, `sqlite/sql-exec` |
| 5 | Runtime API, bridges, and products | `sqlite/rt`, `sqlite`, `daemon`, `hlekk`, `sqlite/ext-abi` |

The drawing ran edges downward from consumer to dependency. A side panel listed
cross-layer edges, packages with the most dependents, widest blast radius, and
largest dependency cones. Those counts are useful review aids. They are not
required to apply the skill.

---

## Why the follow-ups matter

In that rewrite, `sqlite/sql-core` declared a dependency on `sqlite/ext`.
`sql-core` sat in layer 3 and `ext` sat in layer 2, so the edge pointed
downward and the layer rule passed. The author still called a core package
depending on extensions suspicious.

`sqlite/common` sat in layer 0 as "foundations and vocabulary", and the author
called `core` and `common` suspicious names. A low layer number does not make a
catch-all package safe.

This skill therefore treats layering as the hard constraint, then reviews names
and edges that the constraint alone will not catch.

---

## Credit

Technique: Matt ([@tantaman](https://x.com/tantaman)).
Example codebase: [tantaman/sqlite-mvcc](https://github.com/tantaman/sqlite-mvcc).
This skill is an unofficial aid. It is not affiliated with or endorsed by the
author.
