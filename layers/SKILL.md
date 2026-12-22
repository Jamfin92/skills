---
name: layers
description: >
  Keep a codebase from turning into spaghetti by forcing a layered package graph:
  every package sits in a layer, and dependencies may only point to the same layer
  or a lower one. Use when the user asks to: design a package or module layout
  before writing code; review architecture or dependencies; untangle LLM-generated
  or legacy code; split a monolith into packages; check layering; draw a dependency
  graph; or stop core, common, util, or shared packages from becoming catch-alls.
  Also triggers on "package graph", "layered architecture", "dependency graph",
  "layer inversion", "module boundaries", "architecture review".
version: 0.1.0
---

# Layers — layered package graphs

LLM-written and hastily grown code becomes spaghetti when every package can import
every other package. The fix is a **layered package graph**: name the packages,
put each one in a numbered layer, and require every dependency to point to the
**same layer or a lower one**. Then iterate until both the layering and the
actual dependencies make sense.

A graph that type-checks can still be wrong. Layering is the hard constraint.
Names, responsibility, and suspicious edges are the review that follows.

This skill is language-agnostic. Use whatever the repo already has for packages
(crates, npm workspaces, Go modules, Python packages, directories with a public
API). A drawing tool is optional. A text table or a Mermaid diagram is enough.

## Use this skill when the user asks to

- Design a package or module layout before writing code
- Review architecture, imports, or workspace dependencies
- Untangle LLM-generated code or a codebase that grew without boundaries
- Split a monolith, or decide where a new package belongs
- Draw or check a dependency graph
- Investigate packages named `core`, `common`, `util`, `shared`, `misc`, or `helpers`
- Explain why a change in one package ripples through the rest of the tree

## The rule

Number layers from the bottom. **Layer 0** is foundations. Higher numbers are
closer to products, CLIs, daemons, and UI.

A package in layer *N* may depend on:

- packages in layer *N* (same layer), and
- packages in layers *0 .. N-1* (lower layers)

A package in layer *N* must **not** depend on a package in layer *N+1* or above.
That upward edge is a **layer inversion**.

Draw edges from **consumer down to dependency**. If every arrow points down or
sideways, the layering holds. An arrow that points up is a finding.

Same-layer edges are legal. They still need a reason: two peers collaborating is
fine; a cycle among peers is not.

## Workflow

Run these steps in order. After a change to packages or layers, start again at
step 3. Stop when the checklist passes and another pass would not move a package
or cut an edge.

### 1. Choose the unit

Pick the unit the language already uses:

| Ecosystem | Typical unit |
| --- | --- |
| Rust | crate |
| JavaScript / TypeScript | workspace package |
| Go | module, or a top-level package with a clear public API |
| Python | distribution package, or a top-level import package |
| Java / Kotlin | Gradle / Maven module |
| Other | directory with a declared public surface |

If the repo has no packages yet, invent them in the design: each package gets a
name, a one-sentence responsibility, and a public API. Directories that are only
folders of files still count if other folders import them.

Keep the graph at package granularity. File-level graphs hide the architecture.

### 2. Inventory every package

List every package in scope. For each one, record:

- name
- path
- one-sentence responsibility
- proposed or current layer (fill this in step 4 if unknown)

A package with no clear responsibility is already a finding. So is a package
whose name does not match what it contains.

### 3. Collect dependencies

Prefer declared dependencies (manifests, workspace files, package metadata).
Confirm them against real imports when the language allows undeclared imports.

Count a dependency when package A needs package B to compile, type-check, or
run. Note test-only and dev-only edges separately; they still must not invert
layers unless the user has a documented exception.

If you are designing before code exists, write the intended edges. The design
graph is the contract the implementation must keep.

See [`references/graphs.md`](references/graphs.md) for extraction commands and
diagram formats.

### 4. Assign layers

Give each package exactly one layer. Start from responsibility, then check the
edges:

1. Put types, bytes, IDs, and vocabulary with no domain I/O in layer 0.
2. Put pure formats, grammars, and codecs above that.
3. Put storage, search, and optional extensions above the formats they use.
4. Put domain runtime and core evaluation above storage.
5. Put planners, executors, and engines above the runtime.
6. Put public APIs, CLIs, daemons, and product bridges at the top.

These names are a starting sketch, not a required taxonomy. A small library may
need three layers. A database may need six. Empty layers are a smell; merge
them. A layer that holds unrelated jobs is a smell; split it or move packages.

Write the layer list as:

```
Layer 0 — Foundations: pkg-a, pkg-b
Layer 1 — Formats: pkg-c, pkg-d
...
```

### 5. Draw the graph

Produce at least one of:

- a layer table plus an edge list (`consumer -> dependency`)
- a Mermaid flowchart grouped by layer
- output from the repo's dependency tool, annotated with layers

Include every in-scope package, even packages with no edges. Mark inversions
on the diagram.

### 6. Flag problems

Report every finding. Do not silently "fix" the layer numbers to hide a bad edge.

**Layer inversion.** Consumer is in a lower layer than its dependency.
Fix by moving a package, splitting a package, or reversing the dependency
(callback, interface, registry) so the lower package stays ignorant of the
higher one.

**Cycle.** A depends on B and B depends on A, directly or through a longer
path. Cycles often hide inside one layer. Break the cycle by extracting the
shared piece downward, or by making one direction an interface.

**Catch-all package.** Names such as `core`, `common`, `util`, `utils`,
`shared`, `misc`, `helpers`, `base`, and `lib` often collect unrelated code.
Read the contents. If the package has more than one job, split it and name
each piece after that job. A small, honest foundation package can keep a
plain name only when its responsibility is one sentence and its dependents
all need that same sentence.

**Suspicious edge that still passes the layer check.** Layering is necessary
and not sufficient. Flag edges such as:

- a core or runtime package depending on extensions, plugins, or optional features
- a format or storage package depending on SQL, HTTP, or UI
- a lower package depending on a "common" bag that itself depends on domain code
- a product package skipped, so a mid-layer package imports a CLI or daemon

The source graph for this skill had `sqlite/sql-core` depending on
`sqlite/ext`. `ext` sat one layer below `sql-core`, so the layer rule passed.
The edge was still suspect: core evaluation should not need optional
extensions. See [`references/source.md`](references/source.md).

**Kitchen-sink layer.** One layer holds packages that do not share a job.
Split the layer or move packages until each layer has a name you can defend.

**Orphan or magnet.** A package nothing depends on may belong at the top, or
may be dead. A package almost everything depends on must stay small and low.
If a magnet package is large, it is probably a catch-all.

### 7. Iterate

For each finding, choose one change:

- move a package to a different layer
- split a package
- merge packages that always change together and share a public API
- cut or reverse a dependency
- introduce a thin interface package in a lower layer
- rename a catch-all after you split it

Redraw. Recheck inversions, cycles, and names. Repeat until:

- every package has a layer
- every edge points to the same or a lower layer
- no cycles remain
- no catch-all package remains without a written justification
- suspicious edges are either removed or justified in one sentence

Do not stop at the first legal layering. A legal graph with a vague `core`
package is unfinished.

### 8. Review

Run [`references/checklist.md`](references/checklist.md). Report findings as:

```
[kind] — [package or edge]
→ [the specific change]
```

Kinds: `inversion`, `cycle`, `catch-all`, `suspicious-edge`, `layering`,
`inventory`.

## Designing before code

When the user wants a layout before implementation:

1. Write the layer list and package responsibilities first.
2. Write allowed dependencies. Forbid every other edge.
3. Draw the graph.
4. Only then write code, and only inside the package you are implementing.
5. After code lands, rebuild the graph from real imports and compare it to
   the design. Any extra edge is a finding.

Give a coding agent the layer of the package it is editing and the packages
that layer may import. That scope is the point of the graph.

## Applying this to existing code

When the user wants a review of a repo that already exists:

1. Extract the real graph. Do not trust folder names or README diagrams.
2. Assign layers from responsibilities, then overlay the real edges.
3. Show inversions against the proposed layers.
4. Propose the smallest set of moves, splits, and cuts that make the graph
   honest.
5. If the user asked only for a review, stop at findings and proposed changes.
   If they asked you to fix the architecture, make the changes and redraw.

## Rules for applying this

- **Name the edge.** `sql-core -> ext` beats "dependencies look messy".
- **Keep one layer per package.** A package does not sit in two layers.
- **Prefer a lower shared package over an upward import.** Shared types go down.
- **Treat catch-all names as guilty until the contents prove otherwise.**
- **A passing layer check is the start of review.** Read the suspicious edges.
- **Stay language-agnostic in the write-up.** Mention the tool you used, then
  show the graph in text or Mermaid so a reader without that tool can follow.
- **Do not require a particular visualizer.** The screenshot that inspired this
  skill used a workspace graph UI. The procedure does not.

## Source

The technique comes from Matt ([@tantaman](https://x.com/tantaman)):
[layered package graphs](https://x.com/tantaman/status/2135392044642365885)
(22 December 2026). The example graph is from his SQLite rewrite,
[tantaman/sqlite-mvcc](https://github.com/tantaman/sqlite-mvcc). This skill is
an unofficial aid. It is not affiliated with or endorsed by the author.

## References

Load these as needed.

- [`references/graphs.md`](references/graphs.md) — how to extract dependencies
  and draw the graph in text or Mermaid
- [`references/checklist.md`](references/checklist.md) — pass/fail review checklist
- [`references/source.md`](references/source.md) — source post, follow-ups, and
  the sqlite rewrite graph this skill was built from
