# Content & Narrative — findings-first, a unified spine, and the per-page outline

How to organize a content-dense report deck so it tells one coherent story instead
of a patchwork of slides. The two load-bearing ideas: a SINGLE unified information
spine, and a findings-first narrative arc. Everything else is the per-page outline
format and a self-check.

## 1. Unify the information spine first

Multi-person / multi-source input almost always carries inconsistent analytical
frameworks. Before building anything, pick ONE backbone and map the others under
it. In the source project the upstream had three frameworks (6 experience factors /
7 usability dimensions / 6 interview themes); the decision was "6 factors is the
backbone; the 7 dimensions and 6 themes map beneath it; the theories are lenses".
That single decision is the root of the whole narrative.

WHY: a deck's quality is first the quality of its information architecture. Carrying
several coexisting frameworks into the build produces slides that talk past each
other. Write the chosen spine into the planning doc before any page is built.

## 2. Findings-first narrative arc

For evaluation / diagnosis decks, default to **findings-first**: introduce the
object objectively before critiquing it.

> "If you don't introduce it, how can you talk about its flaws? The context isn't
> even built yet." — the user's correction that drove this rule.

The arc: **introduce → diagnose → improve → close.** Concretely, a dedicated
neutral "walk through what's there" chapter (space / exhibits / digital /
environment / service / highlights, in that source project) comes BEFORE the first
diagnosis chapter. Establish the cognitive baseline first; criticism then has
something to attach to.

Discipline to keep it from leaking: on each neutral introduction page, present only
design intent and highlights — push every problem to the diagnosis chapter. (The
source outline put a "page discipline note" on each intro page to enforce this; the
`diag_bar` helper is deliberately NOT used on intro pages.)

## 3. Structural conventions that follow from this

- **De-name everywhere but the cover.** Member names appear once, on the cover
  role cards. Content-page kickers are section/theme tags, never "who did this" —
  per-page signatures are noise that fractures the narrative.
- **A chapter divider before every chapter, with progress.** Each chapter opens
  with an "insight" page carrying "chapter X of N" so the audience always knows
  where they are.
- **Per-page copy is slide-style:** short phrases, bullets, tables — not long
  paragraphs. Reserve running prose for neutral-intro narration.
- **Tie content back to the audience's frame.** For a course / specific audience,
  connect each point back to that course's theories and the instructor's own
  work / standards; it upgrades generic advice into "best for this context". The
  sharpest version of this lever is to **loop back to the audience's or reviewer's
  OWN published standard or results** — cite the rubric they wrote, the metric they
  champion, the paper they authored — not just the textbook theory. A point framed
  in the evaluator's own terms lands far harder than the same point framed
  generically; this is the single biggest move from "competent" to "best for this
  reviewer".

## 4. Per-page outline format

Write the outline as a per-page spec the build can read directly. For each page
give: **chapter / page title / kicker / body points (final text) / image theme
word**. Give image THEME WORDS, not file names — the image-audit step resolves the
actual file (see `image_audit.md`). A schema example lives at
`assets/content_outline.schema.md`.

Page types map to the eight layout templates (see `design_system.md` §5): cover,
divider, bullets/cards, gallery (2/3/4), table, two-column compare, ending. Choose
the type per page in the outline so the build is mechanical.

## 5. Narrative self-check (before building)

- findings-first: every neutral-intro page is critique-free; problems are
  concentrated in the diagnosis chapter(s).
- introduce-before-flaws: there is a chapter that establishes "what it is / what's
  there" before the first diagnosis.
- de-named: outside the cover, no kicker or body text contains a person's name.
- one divider per chapter, each with progress indication.
- cover simplified; ending minimal (one line).
- page count in a sane range for the talk length.
- image accuracy handed off: the outline gives theme words; suspect / easily-
  confused subjects are named explicitly for the image-audit pass.
- write the copy in plain, non-AI register from the start (see `humanize.md`) —
  don't defer de-toning to the end.
