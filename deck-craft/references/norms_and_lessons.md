# Norms & Lessons — the full norm list, the right/wrong lessons, and the quality gates

This is the complete, explicit list of norms this skill carries — both the
deck-making norms surfaced while building the source deck, and the skill's own
built-in working discipline. It also distills the right-things-to-keep and
wrong-things-to-avoid into prevention rules, and folds everything into three
quality gates. The SKILL.md body has a one-page quick version; this is the full
reference behind it.

> **On "the source project" / "the source deck":** this skill's norms were distilled
> from one real, anonymized reporting project — an evaluation-style deck reworked
> repeatedly until each rule earned its place. Every "source project / source deck /
> its v1" mentioned below (and across the references) points to that single
> anonymized case; the specifics (institution, people, chapters) were removed, the
> hard-won rules kept.

## Contents
- [A. The 13 deck-making norms (requirement / why / how)](#a-the-13-deck-making-norms)
- [B. The skill's built-in working discipline (self-contained)](#b-the-skills-built-in-working-discipline-self-contained)
- [C. Right things to keep](#c-right-things-to-keep)
- [D. Wrong things to avoid → prevention rules](#d-wrong-things-to-avoid)
- [E. Quality gates (before / after build / before delivery)](#e-quality-gates)

---

## A. The 13 deck-making norms

Each is requirement + why + how. These are the domain knowledge of "make a
high-quality projection deck".

**1. findings-first.** Before diagnosing, introduce the object systematically and
objectively — what it is, what's there, how it interacts, what's done well. *Why:*
"if you don't introduce it, how can you talk about its flaws? The context isn't
even built." *How:* a dedicated neutral "walk-through" chapter precedes the first
diagnosis chapter; arc = introduce → diagnose → improve → close.

**2. De-name everywhere but the cover.** Member names appear once on the cover role
cards; no kicker / body / footer repeats "who did this". *Why:* per-page signatures
are noise that fractures the narrative. *How:* keep the cover role cards; content
kickers become section/theme tags.

**3. A chapter divider per chapter, with progress.** Every chapter opens with an
insight page carrying "chapter X of N". *Why:* a long report needs structural
anchors so the audience can always locate progress. *How:* white page + huge serif
chapter number + name + one-line lead + top-right "chapter X of N" + an N-segment
progress bar (reached chapters filled accent).

**4. Projection font floor: body >= 16 pt.** Anything carrying real information is
>= 16 pt; sizes go up but not so far they break proportion. *Why:* a 13.333 in
canvas on a 2–4 m screen viewed from 3–8 m has a far smaller visual angle than a web
page at arm's length; the source v1 body at 10–13 pt was unreadable projected.
*How:* a full type scale, base 16, ratio 1.25; dense tables (>=5 col) 14 pt is the
only concession; 11–13 pt only for non-critical metadata.

**5. Premium fonts (serif title + sans body + Inter numbers), render-tested.** Not
bare system serif. *Why:* fonts set the design tier. *How:* Noto Serif SC (titles)
+ Noto Sans SC (body) + Inter (latin/numbers); **install, then render-verify both
weights before a full build** (variable fonts may not separate Regular/Bold in
LibreOffice). Tell the user a .pptx falls back without these fonts — share the
embedded-font PDF.

**6. Every image verified by eye — figure number ≠ file number.** Each embedded
image must match its caption. *Why:* a wrong image destroys credibility (the source
v1 captioned a gold relief wall as a "photo-spot"); files are reused and original
captions describe minor elements. *How:* a dedicated image-audit pass — contact
sheet for batch triage + full-resolution check for key/suspect images; use only
verified images with corrected captions; don't overstate what a low-res image shows.

**7. Simplified cover.** Remove redundant explanatory lines; lay the rest out on
white. *Why:* an overloaded first page weakens the first impression. *How:* white
restrained vertical composition — top accent kicker + huge serif title + short
accent rule + subtitle + one role-card row + meta line; accent only as garnish.

**8. Minimal ending.** Replace a busy ending with one line on white. *Why:* a
full-red, reference-stuffed ending is cluttered. *How:* white, one centered serif
line + a short accent rule + one small signature; references moved out.

**9. Design yardstick: practical-ui if present, else built-in; quiet-luxury color.**
*Why:* constrain design with objective usability / typography / contrast / hierarchy
/ spacing principles, not by feel. *How:* if `practical-ui` is installed, the
design-system expert and every per-page review expert load it as the yardstick — it
is a copyrighted-book adaptation this skill does not bundle, so when it is absent they
fall back to this skill's own design system (`design_system.md`); either way, white +
grey foundation + a single accent (<5% area; no full-page color blocks).

**10. After building, render each page and hand to several parallel experts for
polish — not one-and-done.** *Why:* a visual deliverable's quality can only be
judged on the rendered frame; one pass rarely lands. *How:* build → render → several
parallel per-page reviewers (each loads practical-ui if present, else the built-in design system, returns pixel-level findings)
→ lead verifies findings → fix → re-render → regression round; iterate to no P0/P1.

**11. De-AI-ify with humanizer-zh.** Remove all AI-tone expression. *Why:* AI tells
(dash overuse, rule-of-three, negation parallelism, poetic sub-heads, empty upbeat
endings) are obvious and cheapen the work. *How:* load humanizer-zh (op7418's public
MIT skill; install on demand with `npx skills add op7418/Humanizer-zh` if absent, else
run `humanize.md`'s checklist by hand — see `humanize.md` for provenance and the
fallback); change HOW it's said, not WHAT (prove technical content unchanged with a
grep count); **second self-check** so you don't swap one tell for another.

**12. Speaker script.** A verbatim spoken script, paginated by `---` to match each
page, colloquial, emphasis highlighted, no filler. *Why:* it's read aloud on stage.
*How:* extract the real per-page text from the latest .pptx (after a hand-edit,
don't trust the build script); deliver the MD for the user to confirm BEFORE
inserting.

**13. Insert notes: spoken body only.** Drop title lines and 〔...〕 stage cues;
convert `**bold**` to real bold; assert segment count == slide count. *Why:* notes
are what the speaker reads; headings and cues are scaffolding. *How:*
`insert_notes.py` strips headings + 〔...〕, converts bold, writes a NEW file
(preserving the user's working version), verifies 1:1 mapping.

Also standing throughout: **highest quality, resources no object, generous parallel
sub-agents** — be generous with parallel Opus sub-agents in research / design /
audit; the lead holds the build script to drive iteration; multiple strict review
experts in the audit phase.

---

## B. The skill's built-in working discipline (self-contained)

This skill carries its own working discipline; it depends on no external rule files,
and everything needed to follow it is stated right here. These are the habits the
deck work runs on — each with the deck-specific touch-point; the deeper "why each
matters here" sits in the relevant reference's WHY notes, not duplicated into this
list.

- **Lead, don't just execute** (supervise / judge / plan / organize; build context
  yourself): the lead reads all sources and self-builds; small edits by hand.
- **Plan as research design**: per-round planning doc → parallel research → synthesis
  gate (decisions + risk distillation) → build.
- **Audit, then execute**: image audit and per-page review emit findings lists; the
  lead edits in a separate stage.
- **Back up before irreversible rework**: keep v1 as baseline; archive superseded
  versions; new file when touching a user-edited deck.
- **Iterate only on rendered output**: render after every layout change; fix
  observed, not reported.
- **Quiet-luxury color**: neutral foundation, single desaturated accent.
- **Structured project layout**: four-zone directories + vN.M naming.
- **Match context depth to task size**: big tasks deep research; small edits direct.
- **Every change justifies itself**: in iteration every change states its benefit
  (this is what kills false-positive review findings).
- **Resolve conflicts by authority level**: design / copy / image authorities + lead
  synthesis; conflicts resolve by level.
- **Verify citations**: verify any cited literature before delivery.
- **Empowering hand-off notes**: write clear, context-rich prompts for any new
  session or sub-agent.

These habits are internal to the skill; none of them requires reading an external
rule file. When a deck-specific instruction elsewhere in this skill conflicts with
one of these habits, prefer the more specific instruction and note the deviation.

---

## C. Right things to keep

Read your own sources to build first-hand understanding before acting; unify the
frameworks before building; findings-first; audit images one by one and correct;
parallel per-page review + lead verification rejecting false positives; second
self-check after de-toning; conclude only after rendering; non-destructive new
versions + archiving; render-test fonts before committing.

---

## D. Wrong things to avoid → prevention rules

1. **Inferring image placement by "figure ≈ file" arithmetic → wrong image.**
   *Rule:* verify every image by eye first; use a contact sheet; files / captions /
   numbers are untrustworthy.
2. **Writing AI-toned copy up front and cleaning only at the end.** *Rule:* write
   plain from the start (plain titles, no dash stacking), then a final humanizer
   pass — don't make de-toning the first time you address it.
3. **Fonts too small for projection.** *Rule:* 16 pt body floor, set before layout.
4. **Narrative leads with flaws, no introduction.** *Rule:* findings-first.
5. **Outsourcing a heavy build → socket drop + zero persistence → rework.** *Rule:*
   prefer lead self-build (the lead already holds the specs and needs the script for
   iteration); if outsourced, force the sub-agent to persist the script to a file
   and save incrementally.
6. **Per-page name kickers.** *Rule:* de-name everywhere but the cover.
7. **macOS/zsh shell traps** (no `timeout`; empty-glob aborts a chain). *Rule:* run
   render and montage as separate commands; use explicit filenames, not bare globs.

The unifying lesson: nearly every mistake came from skipping a before-build gate and
writing pages directly. The cure is to move these checks from after-the-fact rescue
to before-build locks — which is the skill's biggest single value.

---

## E. Quality gates

### Gate ① — Before build (lock understanding & design; pass before writing a page)
1. Lead has read all sources itself and can restate the task/domain in its own words.
2. Multiple frameworks unified into one backbone + the rest mapped under it (in the
   planning doc).
3. Narrative locked as findings-first: introduce → diagnose → improve; a setup
   chapter precedes the first diagnosis.
4. Image-audit list produced: each image's real content + corrected caption + use;
   figure number / file name / original caption all distrusted.
5. Type scale locked: projection body >= 16 pt (dense table <= 14 pt); titles /
   numbers scaled; size fixed before layout.
6. Copy written to humanizer standard: plain titles, no dash stacking, no
   rule-of-three, no negation parallelism, no mechanical bolding, no slogan ending.
7. Premium fonts installed and render-verified (incl. Bold).
8. Content tied back to the course/audience theories and the instructor's own
   work/standards.
9. Names only on the cover role cards; content pages don't repeat them.
10. Heavy build done by the lead self-building the script; if outsourced, the
    sub-agent persists the script first and saves incrementally.

### Gate ② — After build (every fix round / review must pass)
11. Every layout-affecting change is re-rendered and eyeballed before judging.
12. Pages rendered per band, several parallel review experts (each loads
    practical-ui if present, else uses the built-in design system), returning
    page/location/severity findings.
13. Lead verifies high-impact findings on the render itself; rejects false
    positives; skips unfounded regressions.
14. Render chain adapted to macOS/zsh: no `timeout`; `mkdir -p` first; explicit
    filenames, not bare globs.
15. A regression review round confirms fixes landed and no new P0/P1.

### Gate ③ — Before delivery (the last door)
16. After de-toning, re-render / re-read and confirm no "one AI pattern swapped for
    another"; fix any residue.
17. Versioning: new version `_vN.M` to deliverables; superseded versions archived;
    a user-edited file is always copied to a new file, never overwritten.
18. Known boundaries / residual risks listed (font fallback, version drift, a
    suspected typo) with a fallback (e.g. a locked PDF); don't silently re-edit the
    user's hand-edited content.
19. If the deck cites literature, verify citations per academic-reference-
    verification before delivery.
