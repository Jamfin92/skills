# skills

Claude skills by [@Jamfin92](https://github.com/Jamfin92).

## Skills

### `ux` — The psychology behind great interfaces

Apply the psychology principles behind good UX to interface and product decisions: **Hick's
Law**, **Gestalt**, **Von Restorff**, **Serial Position**, **Cognitive Load**, and
**simplicity**. Use it to design or review a screen, cut options down, fix a hierarchy,
reduce friction in a flow, or explain why a design feels cluttered and slow. Reviews come out
as *principle → what's wrong → the specific change*.

- Skill: [`ux/SKILL.md`](ux/SKILL.md)
- References: [`ux/references/`](ux/references/) — principles in depth, review checklist, source

**Command:** invoke it as `/ux` once the skill is installed.

### `ste` — Simplified Technical English (ASD-STE100) for docs

Write, rewrite, and check technical documentation with **Simplified Technical English (STE)**.
The skill applies the principles of the ASD-STE100 standard — short sentences, active voice, one
idea per sentence, plain words, and consistent terminology — pragmatically to software docs
(READMEs, API docs, setup guides, onboarding). It also helps make text sound less AI-generated.

- Skill: [`ste/SKILL.md`](ste/SKILL.md)
- References: [`ste/references/`](ste/references/) — writing rules, word substitutions, checklist

**Command:** invoke it as `/ste` once the skill is installed.

### `layers` — Layered package graphs that keep code from becoming spaghetti

Force a **layered package graph**: every package sits in a layer, and dependencies
may only point to the same layer or a lower one. Use it to design a package layout
before writing code, review architecture, untangle LLM-generated or legacy code,
or check a dependency graph. The skill flags **layer inversions**, **cycles**,
catch-all packages named `core` or `common`, and suspicious edges that still pass
the layer check, then iterates until the layering and the dependencies make sense.
Works in any language; a text table or Mermaid diagram is enough.

- Skill: [`layers/SKILL.md`](layers/SKILL.md)
- References: [`layers/references/`](layers/references/) — graph formats, review checklist, source

**Command:** invoke it as `/layers` once the skill is installed.

## Third-party skills

Skills by other authors are vendored unmodified under [`third-party/`](third-party/), each with
its upstream source, pinned commit, and license. See [`third-party/README.md`](third-party/README.md).

## Install

Copy a skill folder into your Claude skills directory:

```bash
# User-level (available everywhere)
cp -R ux ~/.claude/skills/ux

# Or project-level
cp -R ux /path/to/project/.claude/skills/ux
```

## Credits

The `ux` skill was built from the "6 Psychology Principles Behind Great UX" carousel by
[@vistawebltd](https://www.tiktok.com/@vistawebltd). The underlying principles are
long-established published research (Hick and Hyman, the Gestalt school, von Restorff,
Ebbinghaus, Sweller); the expanded guidance, examples, and checklist are original.

The `layers` skill was built from a post by Matt
([@tantaman](https://x.com/tantaman)) on layered package graphs:
[https://x.com/tantaman/status/2135392044642365885](https://x.com/tantaman/status/2135392044642365885).
The example graph is from his SQLite rewrite,
[tantaman/sqlite-mvcc](https://github.com/tantaman/sqlite-mvcc). The procedure,
checklist, and graph formats are original.

## Copyright

The `ste` skill is an **unofficial aid**. It is not affiliated with or endorsed by ASD or STEMG.
ASD-STE100 and Simplified Technical English are a copyright and trademark of **ASD** (AeroSpace
and Defence Industries Association of Europe), Brussels. The skill summarizes the STE rules in its
own words and uses original examples; it does **not** reproduce the copyrighted dictionary. Get
the free official standard at [asd-ste100.org](https://www.asd-ste100.org).
