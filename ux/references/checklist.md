# UX Review Checklist

Run this against a screen, flow, or mockup. Each item is a yes/no question — a "no" is a
finding. Report findings as **principle → what's wrong → the specific change**.

Skip sections that do not apply. Two or three real findings beat a full sweep of forced ones.

---

## 0. Frame it

- [ ] Can you state, in one sentence, what the user came to this screen to do?
- [ ] Does the screen's most prominent element serve that goal?

If the first is unanswerable, stop and answer it. Everything below is judged against it.

---

## 1. Choices — Hick's Law

- [ ] Is the number of options on this screen as low as the task allows?
- [ ] Does every option earn its place, or do some exist only because a decision was avoided?
- [ ] Do the common cases have sensible defaults, so most users decide nothing?
- [ ] Are rare or advanced options deferred (a second step, a collapsed panel) rather than
      shown at equal weight?
- [ ] Are long lists grouped under headings instead of presented flat?
- [ ] Is there exactly one obvious primary action?
- [ ] If this is a form: is it split into steps rather than one long page?

---

## 2. Grouping — Gestalt

- [ ] Squint at the screen. Do the groups you see match the real relationships?
- [ ] Is the space *between* groups clearly larger than the space *inside* a group?
- [ ] Is every label closer to the thing it labels than to anything else?
- [ ] Do elements align to a shared grid, with consistent edges?
- [ ] Do items of the same kind share a visual treatment — and items of different kinds differ?
- [ ] Is whitespace doing the grouping, rather than borders and boxes patching over it?
- [ ] Does the reading order follow the visual layout instead of fighting it?

---

## 3. Emphasis — Von Restorff

- [ ] What does your eye land on first? Is it the primary action?
- [ ] Is the primary action visually unique on the screen?
- [ ] Is there a clear step down from primary to secondary to tertiary?
- [ ] Is the accent color reserved for action and meaning, not decoration?
- [ ] Do destructive actions look distinct from safe ones?
- [ ] Count the emphasized elements. Is the number small enough that emphasis still means
      something?

---

## 4. Position — Serial Position Effect

- [ ] Are the most important items first and last in each list, menu, or nav?
- [ ] Is anything important buried in the middle of a long list?
- [ ] Does the first screen of the flow establish value and the mental model — not admin
      or legal text?
- [ ] Does the flow end on a deliberate moment: confirmation, populated result, obvious next
      step — rather than a dead end or a blank state?
- [ ] Is button order at the end of the flow consistent with the rest of the product?
- [ ] Is the worst moment of the experience (a wait, a surprise, a hard question) kept away
      from the end?

---

## 5. Effort — Cognitive Load

- [ ] Where must the user remember something from an earlier screen? Can it be shown instead?
- [ ] Does the screen ask for anything the system already knows or the user already gave?
- [ ] Is every pattern here consistent with how the rest of the product does the same thing?
- [ ] Is each concept called the same name everywhere it appears?
- [ ] Are input formats explained before the user gets them wrong, not after?
- [ ] Does validation happen as the user goes, rather than all at once on submit?
- [ ] Are error messages next to the field they concern, in plain language, saying how to fix it?
- [ ] Is there any internal jargon a new user would have to translate?
- [ ] Do icon-only controls carry labels or tooltips?
- [ ] Does every action give immediate feedback that it worked?
- [ ] Does the screen answer "what do I do next?" without the user having to work it out?

---

## 6. Removal — Simplicity

- [ ] Take each element in turn: what breaks if it is removed?
- [ ] Is any setting here standing in for a decision the team should have made?
- [ ] Could any question be answered by inference or a default instead of being asked?
- [ ] Count the steps in the flow. Can one be removed or merged?
- [ ] Read the flow end to end. Does its length make sense as a whole, even though each step
      made sense on its own?
- [ ] Is complexity being genuinely removed, or just moved behind a menu?

---

## Reporting

For each finding:

```
[Principle] — [what's wrong, pointing at the specific element]
→ [the specific change]
```

Example:

```
Hick's Law — the export dialog shows 11 controls at equal weight for a task that is
usually "give me a CSV".
→ Default the format to CSV, prefill the filename, collapse the remaining 9 controls
  under "Advanced options".
```

Order findings by how much they cost the user, not by the order of this checklist.
