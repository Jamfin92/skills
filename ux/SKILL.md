---
name: ux
description: >
  Apply the psychology principles behind good UX — Hick's Law, Gestalt, Von Restorff,
  Serial Position, Cognitive Load, and simplicity — to interface and product decisions.
  Use when the user asks to: design or review a UI, screen, form, or flow; simplify a
  confusing interface; decide how many options or fields to show; fix a navigation or
  menu structure; choose what to emphasize on a page; design onboarding, empty states,
  or completion/success moments; reduce friction or drop-off in a funnel; critique a
  mockup, wireframe, or existing screen; or explain why a design feels cluttered,
  slow, or hard to use. Also triggers on "UX", "usability", "user experience",
  "Hick's Law", "Gestalt", "Von Restorff", "cognitive load", "design review".
version: 0.1.0
---

# UX — The Psychology Behind Great Interfaces

Design for people, not for screens. Six principles explain most of what makes an interface
feel effortless or exhausting. They are not style rules — they describe how human attention,
memory, and decision-making actually work, so an interface that ignores them costs the user
real effort no amount of visual polish recovers.

Use these principles to **make and defend design decisions**, not to decorate them after the
fact. When you review a screen, name the principle it violates and the concrete change that
fixes it.

## Use this skill when the user asks to

- Design or review a UI, screen, form, or flow
- Simplify an interface that feels cluttered or confusing
- Decide how many options, fields, or menu items to show
- Restructure navigation or an information hierarchy
- Choose what to emphasize on a page
- Design onboarding, empty states, or success/completion moments
- Reduce friction or drop-off in a funnel or signup
- Critique a mockup, wireframe, or shipped screen
- Explain why a design feels slow, heavy, or hard to use

## The six principles

### 1. Hick's Law — too many choices slow decisions

The more options a user has, the longer it takes them to decide. Decision time grows with the
number and complexity of the choices, so every option you add taxes every user who did not
want it.

**Apply it:** cut options to the ones that matter. Group the rest behind progressive disclosure
— "More options", a second step, an advanced panel. Set a sensible default so the common case
needs no decision at all. Break long forms into steps. Prefer one clear primary action per
screen over three equal ones.

**Smells:** a nav bar with 9 top-level items; a pricing page with 6 tiers; a settings screen
that opens on every toggle at once; three buttons styled identically.

### 2. Gestalt principles — people see patterns

Users group related elements automatically, before they read a word. Proximity, alignment,
similarity, and enclosure all say "these things belong together" — and they say it louder than
your labels do. If the visual grouping contradicts the logical grouping, the visual grouping wins.

**Apply it:** use spacing to encode relationships — related items close, unrelated items far
apart. Make the gap *between* groups larger than the gap *inside* a group. Align things on a
shared grid. Give items of the same kind the same visual treatment. Reach for whitespace before
you reach for a divider line or a box.

**Smells:** a label sitting nearer to the field above it than the field it names; uniform
spacing that flattens a page into one undifferentiated list; boxes drawn around everything to
compensate for spacing that does no work.

### 3. Von Restorff effect — the different thing is the remembered thing

People notice and remember what stands out from its surroundings. Contrast is a budget: spend
it on the one action that matters, and it works. Spend it everywhere and it buys nothing —
when everything is emphasized, nothing is.

**Apply it:** one primary action per view, visually distinct in weight, color, or size.
Demote everything else to secondary or tertiary treatment. Reserve your accent color for
action and meaning, not decoration. Make destructive actions look distinct from safe ones.

**Smells:** four buttons in the brand color; every heading bold and oversized; an accent
color used as a background wash, leaving the CTA nothing to stand out against.

### 4. Serial position effect — first and last impressions carry

People remember the beginning and end of an experience better than the middle. That applies
to a list, a menu, a form, and a whole session.

**Apply it:** put the most important items first and last in any list or nav — the middle is
the weakest position. Invest in onboarding: the first screen sets the mental model for
everything after it. Invest just as hard in completion — the confirmation, the success state,
the last screen before someone leaves. A flow that ends well is remembered as a flow that went
well.

**Smells:** a key nav item buried at position 5 of 8; a signup that ends by dumping the user
on a blank dashboard; a checkout whose final screen is a bare "Order #48213".

### 5. Cognitive load — every extra step costs mental effort

Working memory is small. Each decision, each thing the user has to hold in their head, each
inconsistency they have to reconcile spends some of it. Cognitive load is not about how much
is on the screen — it is about how much thinking the screen demands.

**Apply it:** show what is needed now, not everything that might be needed. Keep patterns
consistent so the user learns each one once. Use recognition over recall — show the options
rather than making the user remember them. Write labels in the user's words. Carry context
forward instead of asking the user to re-enter or re-remember it. Give feedback immediately
so nobody has to wonder whether something worked.

**Smells:** an error message shown only after submit, listing five problems at once; jargon in
a first-run flow; the same action named three different things in three places; a required
field whose format is only explained by the error it produces.

### 6. Simplicity is the real competitive edge

The simplest solution that solves the problem is usually the best one. Simplicity is not
minimal aesthetics — it is the absence of anything the user does not need to reach their goal.
It is also the hardest thing to get to, because it comes from removal, not addition.

**Apply it:** start from the user's goal and delete everything that does not serve it. Ask
what happens if a feature, field, step, or screen is removed — if the answer is "nothing much",
remove it. Solve the actual problem rather than adding a setting that lets the user solve it.
Treat every new option as a permanent cost paid by everyone.

**Smells:** a preference that exists because the team could not decide; a feature nobody can
name a user for; a flow whose steps each made sense individually and never got looked at
together.

## How to run a design review

1. **State the user's goal for the screen.** Everything below is judged against it.
2. **Count the decisions.** How many choices does the screen ask for? Which could have a
   default, be deferred, or be removed? *(Hick's Law)*
3. **Squint at it.** What groups do you see before reading? Do they match the real
   relationships? *(Gestalt)*
4. **Find the one thing.** What does the eye land on first? Is it the primary action?
   *(Von Restorff)*
5. **Check the ends.** What is first, what is last — in the list, the flow, the session?
   Are the strongest positions holding the most important things? *(Serial Position)*
6. **Trace the thinking.** Where must the user remember, re-enter, guess, or reconcile
   something? *(Cognitive Load)*
7. **Try deleting.** What can be removed with no real loss? *(Simplicity)*

Report findings as: **principle → what's wrong → the specific change**. Skip principles the
screen already handles well rather than padding the review with them.

## Rules for applying this

- **Name the principle, then the fix.** "Hick's Law — six equally weighted CTAs; pick one
  primary and demote the rest" beats "this feels busy".
- **Be specific.** Point at the element, the field, the step. A review the user cannot act
  on is not a review.
- **Principles guide, evidence decides.** These describe tendencies, not laws of physics.
  Where real user data or testing exists, it outranks the principle.
- **Do not stack every principle onto every screen.** Two or three real findings beat six
  forced ones.
- **Simplicity is a removal, not a redesign.** Prefer taking something out over adding a
  clever mechanism.

## References

- [`references/principles.md`](references/principles.md) — each principle in depth: mechanism,
  applications, failure modes, and worked before/after examples
- [`references/checklist.md`](references/checklist.md) — a pass/fail review checklist
- [`references/source.md`](references/source.md) — the source carousel, transcribed
