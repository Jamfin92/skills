# Drawing the package graph

The graph is a list of packages, a layer for each package, and a list of
directed edges. Produce it with whatever the language already supports. A
visualizer is optional.

Edge direction in this skill: **consumer → dependency**. On a layered drawing,
that arrow points down or sideways when the layering is legal.

---

## Minimum output

Always include these three blocks.

### Layers

```
Layer 0 — Foundations: bedrock/std, sqlite/common
Layer 1 — Formats: sqlite/format, sqlite/s3, sqlite/grammar, sqlite/json
Layer 2 — Storage and extensions: sqlite/storage, sqlite/search, sqlite/ext
Layer 3 — Runtime and SQL core: sqlite/runtime, sqlite/sql-rows, sqlite/sql-core, sqlite/sql-search
Layer 4 — Planners and engines: sqlite/sql-write, sqlite/sql-plan, sqlite/sql-repl, sqlite/sql-branch, sqlite/sql-exec
Layer 5 — API and products: sqlite/rt, sqlite, daemon, hlekk, sqlite/ext-abi
```

### Edges

```
sqlite/sql-core -> sqlite/ext          # suspicious: core depending on extensions
sqlite/sql-core -> sqlite/storage
sqlite/storage  -> sqlite/format
sqlite/format   -> sqlite/common
```

Mark each inversion and each suspicious edge with a short comment.

### Findings

```
inversion — app/ui (layer 1) -> app/cli (layer 3)
→ Move shared flags into app/config at layer 0, and keep cli as a consumer of ui or of config.

catch-all — pkg/common holds bytes, SQL LIKE, and S3 name checks
→ Split bytes into foundations; move SQL text helpers next to the SQL packages that own them.
```

---

## Mermaid

Use a flowchart with one subgraph per layer. Put layer 0 at the bottom by
listing subgraphs from high to low and drawing edges toward dependencies.

```mermaid
flowchart TB
  subgraph L2["Layer 2 — API"]
    cli[cli]
  end
  subgraph L1["Layer 1 — Domain"]
    orders[orders]
  end
  subgraph L0["Layer 0 — Foundations"]
    ids[ids]
  end
  cli --> orders
  orders --> ids
```

If the diagram gets crowded, draw the layer table and the edge list, and use
Mermaid only for the packages involved in findings.

Graphviz DOT is fine when the repo already uses it:

```
digraph packages {
  rankdir=TB;
  cli -> orders;
  orders -> ids;
}
```

---

## Extracting dependencies

Use declared dependencies first. Then scan imports if the language allows a
package to import another package without declaring it.

### JavaScript / TypeScript

- Read `package.json` `dependencies` / `workspace:` entries for each workspace package.
- Confirm with a source scan for `import` / `require` of workspace package names.
- Optional tools: `pnpm why`, `npm ls`, `dependency-cruiser`, `madge`.

### Rust

- `cargo metadata --format-version 1` lists packages and resolve edges.
- Workspace `Cargo.toml` members are the package inventory.
- Optional: `cargo tree -e normal` (and `-e dev` separately).

### Go

- `go list -m all` for modules; `go list -deps ./...` or `go list -json` for packages.
- In a single module, treat top-level directories with a public API as the unit
  if that is how the repo is organized.

### Python

- Read `pyproject.toml` / `setup.cfg` for distribution dependencies.
- For an internal layout, scan imports of top-level packages.
- Optional: `grimp`, `pydeps`, `import-linter` contracts.

### Java / Kotlin

- Gradle: `./gradlew projects` and each module's `dependencies`.
- Maven: reactor modules and each `pom.xml`.
- Optional: `jdeps` for compiled edges.

### Other languages

1. List the package units.
2. Read each unit's manifest if one exists.
3. Scan source for imports of other units.
4. Write the edge list by hand if the repo is small.

Do not invent edges. If a dependency is unclear, mark it `unconfirmed` and
say what you checked.

---

## What to count as a dependency

Count an edge when the consumer needs the other package to build, type-check,
or run in production.

| Kind | Count it? |
| --- | --- |
| Runtime / normal dependency | Yes |
| Compile / type dependency | Yes |
| Re-export of another package's API | Yes |
| Dev / test-only dependency | Record separately; still flag inversions |
| Optional / plugin loaded only at the product layer | Prefer wiring at the top layer |
| Docs or scripts that import a package | Out of scope unless the user asks |

---

## Useful counts

These are optional. They help a review; they are not required to pass.

- **Fan-in:** how many packages depend on this one. High fan-in packages must
  stay low and small.
- **Blast radius:** how many packages would be affected if this one changed.
- **Dependency cone:** how many packages this one pulls in, directly or
  indirectly. A top-level product can have a large cone. A foundation package
  with a large cone is a smell.

Compute them from the edge list. A spreadsheet or a short script is enough.

---

## Cross-layer edges

After layers are assigned, group edges by `consumer layer -> dependency layer`.
Same-layer and downward edges are legal. Upward edges are inversions.

```
5 -> 4, 5 -> 3, 5 -> 0
4 -> 3, 4 -> 2
3 -> 2, 3 -> 1, 3 -> 0
2 -> 1, 2 -> 0
1 -> 0
```

Any pair where the dependency layer is greater than the consumer layer is a
finding.
