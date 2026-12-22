# Layered Graph Review Checklist

Run this against a design or an extracted graph. Each item is a yes/no question.
A "no" is a finding. Report findings as **kind → package or edge → the specific
change**.

Skip items that do not apply. A short list of real findings beats a padded sweep.

---

## 0. Inventory

- [ ] Is every in-scope package listed, including packages with no dependencies?
- [ ] Does each package have a one-sentence responsibility?
- [ ] Is the unit of packaging the repo's real unit (crate, workspace package,
      module), rather than an arbitrary folder?
- [ ] Were dependencies taken from manifests or imports, rather than from memory
      or a README diagram?

If the inventory is incomplete, stop and finish it. Layering an incomplete graph
hides the edges that matter.

---

## 1. Layers

- [ ] Does every package sit in exactly one layer?
- [ ] Are layers numbered from foundations at 0 up to products at the top?
- [ ] Does each layer have a name that describes the job of the packages in it?
- [ ] Are there empty layers? If so, have they been removed?
- [ ] Does any layer mix unrelated jobs (storage next to HTTP, formats next to CLI)?

---

## 2. Edges

- [ ] Does every dependency point to the same layer or a lower layer?
- [ ] Is every inversion listed with consumer, dependency, and both layer numbers?
- [ ] Are same-layer edges few and explained?
- [ ] Is the graph free of cycles, including cycles that stay inside one layer?
- [ ] Were test-only edges checked, or explicitly set aside with a reason?

---

## 3. Names and catch-alls

- [ ] Are packages named for their job (`format`, `storage`, `sql-plan`) rather
      than for leftover status (`core`, `common`, `util`, `shared`, `misc`)?
- [ ] If a package is named `core`, `common`, or similar, did you read its
      contents and confirm it has one job?
- [ ] Does any package export unrelated APIs that belong in separate packages?
- [ ] After a split, does each new package have a name a new reader can trust?

---

## 4. Suspicious edges

These can pass the layer rule and still be wrong.

- [ ] Does any core, runtime, or foundation package depend on extensions,
      plugins, or optional features?
- [ ] Does any low package depend on a higher concern (SQL, HTTP, UI, daemon)
      through a helper or "common" package?
- [ ] Does a mid-layer package import a product, CLI, or daemon?
- [ ] Does a format or grammar package depend on storage or runtime?
- [ ] For each remaining suspicious edge, is there a one-sentence justification?

---

## 5. Shape of the graph

- [ ] Are foundation packages small, low, and widely depended upon?
- [ ] Are product packages at the top, with few or no dependents?
- [ ] Is any package a magnet because it absorbed code that should have been split?
- [ ] Can a coding agent be scoped to one package plus the packages its layer
      may import?

---

## 6. Iteration

- [ ] After the last change, was the graph redrawn from the current packages
      and edges?
- [ ] Would another pass still move a package, split a catch-all, or cut an edge?
- [ ] Does the design graph match the implementation graph, if code exists?

Stop when every applicable item is yes, or when each remaining "no" has a
written exception the user accepted.

---

## Reporting

For each finding:

```
[kind] — [what's wrong, naming the package or edge]
→ [the specific change]
```

Example:

```
suspicious-edge — sqlite/sql-core (layer 3) depends on sqlite/ext (layer 2).
The layer rule passes. Core evaluation still should not need optional extensions.
→ Move the extension dispatch behind an interface in sql-core, or keep only
  the builtin hooks core actually owns. Leave optional date/printf/json
  helpers in ext, and wire them from a higher package.
```

Order findings by how much they tangle the graph: inversions and cycles first,
then catch-alls, then suspicious edges.
