# The Six Principles in Depth

Each principle below gives the mechanism (why it works), how to apply it, the failure modes,
and a worked before/after. Read the section for the principle you are applying — you do not
need to read the whole file.

---

## 1. Hick's Law

> Too many choices slow decisions. The more options users have, the longer it takes them to
> decide.

### Mechanism

Named for William Edmund Hick and Ray Hyman (1952). Decision time rises with the number of
options — roughly logarithmically, so the first few additions hurt most and each further one
hurts a little less. Complexity of the options matters as much as their count: five clearly
distinct choices are easier than three ambiguous ones.

The cost is paid by every user, including the ones who never wanted the extra option.

### Apply it

- **Reduce.** Ask what each option earns. Options that exist because the team disagreed are
  the first to go.
- **Default.** A good default removes the decision for the majority. Reserve choice for cases
  where users genuinely differ.
- **Defer.** Progressive disclosure — "Advanced", "More options", a second step. The option
  still exists; it stops taxing people who do not need it.
- **Chunk.** Long lists become scannable when grouped under headings. Grouping converts one
  20-way decision into a 4-way then a 5-way, which is faster.
- **Rank.** If you cannot cut, order by likely use and mark a recommended choice.
- **Split.** One long form becomes several short steps. Each screen asks less.

### Failure modes

- Nav bars that grew one item per stakeholder request.
- Pricing pages with more tiers than a person can hold in mind at once.
- Settings screens that expose every toggle at equal weight.
- Three buttons styled identically, so the user must read all three to choose.
- "Simplification" that hides critical options instead of the rare ones — deferring the wrong
  thing costs more than showing it.

### Worked example

**Before** — an export dialog with 8 checkboxes, 3 radio groups, and a filename field, all
visible, all at equal weight. The user wants a CSV.

**After** — a format dropdown defaulting to CSV, a filename field pre-filled from the current
view, an **Export** button, and a collapsed "Advanced options" holding the other 10 controls.
The common case is now two glances and one click; the rare case is one extra click.

---

## 2. Gestalt Principles

> People see patterns. Users naturally group related elements together. Use spacing,
> alignment, and proximity to create clear, intuitive layouts.

### Mechanism

From Gestalt psychology (Wertheimer, Koffka, Köhler, 1920s): perception organizes the visual
field into groups before conscious reading. The relevant principles for interfaces:

- **Proximity** — things close together are read as related. The strongest of the group.
- **Similarity** — things that look alike are read as the same kind of thing.
- **Common region** — things inside a shared boundary belong together.
- **Alignment / continuity** — the eye follows lines and shared edges.
- **Closure** — people complete implied shapes; a boundary need not be drawn to be seen.
- **Figure/ground** — one layer reads as foreground, the rest as background.

Visual grouping is processed before text. When it contradicts the logical structure, users
trust their eyes and the label loses.

### Apply it

- **Let spacing do the work.** The gap between groups must be clearly larger than the gap
  inside a group. If it is not, no divider will save the layout.
- **Attach labels to what they label.** A field label belongs closer to its input than to the
  field above.
- **Align to a grid.** Shared edges create implied lines that organize a page for free.
- **Keep same-kind things same-looking.** If two elements look different, users assume they
  behave differently.
- **Prefer whitespace over borders.** Boxes are usually a patch for spacing that is not doing
  its job. They add visual noise and consume space.
- **Order visually and semantically at once.** Reading order should follow the layout, not
  fight it.

### Failure modes

- Uniform spacing everywhere — the page flattens into one undifferentiated list and the user
  has to construct the structure themselves.
- Labels equidistant between two fields, so which one they name is ambiguous.
- Boxes inside boxes inside cards, each level adding a border and no meaning.
- Related actions split across opposite ends of a screen.
- Two different things that happen to share a visual style, so users expect them to behave alike.

### Worked example

**Before** — a settings page with 12 rows at identical 16px spacing, hairline dividers between
each. Everything looks like one long list; users scroll to find anything.

**After** — the same 12 rows in 4 groups of 3, 12px between rows within a group and 40px
between groups, with a small heading over each. Dividers removed. The page is now scannable
in one pass, and the user's search narrows to a group before it narrows to a row.

---

## 3. Von Restorff Effect (Isolation Effect)

> Make important things stand out. People remember what is visually different. Use contrast
> and emphasis to draw attention to key actions — not everything.

### Mechanism

Hedwig von Restorff (1933) found that an item differing from its neighbors is far more likely
to be noticed and recalled. The effect depends entirely on contrast with the surroundings — a
red button among gray ones is salient; a red button among red ones is not.

Treat emphasis as a fixed budget. Every additional emphasized element divides it.

### Apply it

- **One primary action per view.** It should be unmistakable at a glance and unique on the
  screen.
- **Build a clear hierarchy.** Primary → secondary → tertiary, with visibly different weight,
  color, or size. Two levels are usually enough; three is the practical limit.
- **Reserve the accent color.** If your accent is used for headers, illustrations, and
  backgrounds, it cannot also mark the action.
- **Differentiate danger.** Destructive actions must not look like safe ones. This is a
  correctness issue, not a styling one.
- **Emphasize the exception.** A "recommended" plan, a new item, an error — these earn contrast
  because they differ from their neighbors in meaning too.

### Failure modes

- Every button in the brand color, so none of them reads as primary.
- Bold used so widely it becomes the body weight.
- Badges ("New!", "Popular", "Limited") on most items, which cancel each other out.
- A page whose most emphasized element is a decorative illustration rather than the action.
- Delete styled exactly like Cancel.

### Worked example

**Before** — a plan comparison with three tiers, each in a filled brand-blue card with a
brand-blue button. The eye has nowhere to land, so users read all three in full or leave.

**After** — two tiers in plain outlined cards with outlined buttons; the recommended tier
raised slightly, given the filled treatment and the only solid button, plus a small
"Most popular" tag. Scanning now takes one glance, with the other options still fully available.

---

## 4. Serial Position Effect

> First and last impressions matter. People are more likely to remember the beginning and end
> of an experience. Make onboarding and completion moments count.

### Mechanism

Hermann Ebbinghaus. Recall of a sequence is strongest at the start (primacy — items got more
rehearsal into long-term memory) and at the end (recency — items are still in working memory).
The middle is weakest. It applies to lists, menus, steps in a flow, and whole sessions.

Related: the peak–end rule — an experience is judged largely by its most intense moment and
its ending, not by its average.

### Apply it

- **Strong positions for important things.** First and last in any nav, menu, or list. The
  middle is where low-priority items belong.
- **Invest in the first run.** The first screen sets the mental model everything after it is
  interpreted through. A confusing first screen is paid for on every subsequent one.
- **Invest in the ending.** Confirmations, success states, and the last screen before someone
  leaves shape how the whole flow is remembered. A blank dashboard after signup wastes the
  best moment you get.
- **Put the primary action last in a horizontal row** (or first, per platform convention) —
  and be consistent about it. Ambiguous button order at the end of a flow is a bad ending.
- **Watch what you bury.** Something important sitting mid-list is effectively hidden.

### Failure modes

- Nav ordered by internal org structure, so the most-used item lands at position 5 of 8.
- Onboarding that front-loads legal text and defers the value.
- Checkout ending on a bare order number with no next step.
- A long flow whose worst moment is right at the end — a slow spinner, a surprise fee, a
  final "are you sure?".
- A great product whose last screen before churn does nothing to acknowledge the user.

### Worked example

**Before** — a 5-step onboarding: legal consent, profile fields, team invites, integrations,
then "Done" → empty dashboard.

**After** — first screen shows a live preview of what the user gets and asks the single
question needed to personalize it; profile and invites move to a skippable middle; consent
folds into the account step; the final screen shows the user's own populated result with one
obvious next action. Beginning and end now carry the value, and the middle carries the admin.

---

## 5. Cognitive Load

> Don't make users think too hard. Every extra step adds mental effort. Keep interfaces
> simple, clear, and easy to navigate.

### Mechanism

John Sweller's cognitive load theory. Working memory holds only a few items at once. Load
splits into:

- **Intrinsic** — difficulty inherent to the task. Cannot be removed, only supported.
- **Extraneous** — effort spent on the interface rather than the task. This is the part design
  controls, and the part to eliminate.
- **Germane** — effort that builds the user's mental model. Worth keeping.

Load is about how much thinking the screen demands, not how many pixels it uses. A dense table
a user can scan may be lighter than a sparse screen that forces a guess.

### Apply it

- **Recognition over recall.** Show the options; do not make people remember them. Autocomplete,
  visible defaults, recently used items, inline examples.
- **Consistency.** One pattern learned once and reused costs less than three variations. Same
  concept, same name, same place, everywhere.
- **Carry context forward.** Never ask for something the system already knows or the user
  already gave.
- **Chunk.** Group long inputs — phone numbers, card numbers, IDs — into readable pieces.
- **Immediate feedback.** Validate on blur, not on submit. Show state changes as they happen.
  Uncertainty is load.
- **Speak the user's language.** Internal jargon forces a translation step on every read.
- **Explain formats up front.** A hint under the field beats an error after it.
- **Make the next step obvious.** Every screen should answer "what do I do now?" without effort.

### Failure modes

- Submit-time validation that reveals five errors at once, having cleared the password field.
- The same action called "Delete", "Remove", and "Archive" in three places.
- A required field whose accepted format is only revealed by failing it.
- Modals that open modals, so the user must hold a stack in their head.
- Icon-only toolbars with no labels or tooltips, forcing recall of every glyph.
- Progress that gives no sense of how much remains.

### Worked example

**Before** — a payment form: one long unformatted card field, an "expiry" text input with no
format hint, a CVV field labeled "Security code (see card)", and validation on submit.

**After** — card number auto-spaced in groups of 4 with the detected card brand shown inline;
expiry as MM / YY with the format in the field; CVV with a small inline diagram on focus;
each field validated on blur with a message under the field it belongs to. Same fields, far
less thinking.

---

## 6. Simplicity — The Real Competitive Edge

> Simplicity wins. The simplest solution is often the best one. Remove unnecessary complexity
> and let users achieve their goals with ease.

### Mechanism

Complexity compounds. Every option multiplies states to design, document, test, and support;
every feature adds surface the user must scan past to find what they came for. Simplicity is
not a visual style — it is the absence of anything not serving the user's goal. It is reached
by removal, and removal is harder than addition because each thing removed had someone's
reason behind it.

Complexity cannot always be deleted, only moved. The question is who carries it: the user, or
the system. Prefer the system.

### Apply it

- **Start from the goal.** Name what the user came to do, then justify every element against it.
- **Delete first.** Before adding a mechanism, ask what happens if the thing it manages is
  removed instead.
- **Decide, don't defer.** A setting added because the team could not agree pushes the decision
  onto every user forever.
- **Absorb complexity into the system.** Detect it, infer it, default it — instead of asking.
- **Count the steps.** Then remove one. Then ask again.
- **Treat additions as permanent.** Features are far easier to ship than to remove.
- **Review flows whole.** Steps that each made sense in isolation are how flows get long.

### Failure modes

- A preferences panel that documents an unresolved internal argument.
- Features nobody can name a user for, kept because removing them feels risky.
- A "power user" mode that becomes the excuse to never simplify the default.
- Simplification that only hides complexity behind a menu, leaving the same work to do.
- Removing something genuinely load-bearing — simplicity means removing what is not needed,
  not removing until it breaks.

### Worked example

**Before** — a scheduling tool asking for timezone, working hours, buffer time, minimum notice,
and maximum bookings per day before the user can create their first link.

**After** — timezone detected from the browser, working hours defaulted to 9–5 weekdays, the
rest given standard defaults. The user creates a link in one step. Every one of those settings
still exists, one click away in the link's settings, for the minority who change them.

---

## Attribution

These six were framed by the "6 Psychology Principles Behind Great UX" carousel from
[@vistawebltd](https://www.tiktok.com/@vistawebltd); see [`source.md`](source.md) for the
transcription. The underlying principles are long-established published research — Hick and
Hyman, the Gestalt school, von Restorff, Ebbinghaus, and Sweller — and the depth, applications,
failure modes, and examples here are original.
