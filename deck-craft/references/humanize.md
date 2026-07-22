# Humanize — removing the AI tone from deck text (and not swapping one tell for another)

AI tone is the last mile of a deck's quality. This is how to remove it without
manufacturing new AI patterns in the process. The actual pattern library lives in
the `humanizer-zh` Skill — **op7418's public MIT skill** (derivation chain:
blader/humanizer © Siqi Chen → op7418/Humanizer-zh → hardikpandya/stop-slop; repo
https://github.com/op7418/Humanizer-zh). This skill only *uses* it — it bundles none
of its bytes and keeps the attribution chain intact. This reference is the
deck-specific overlay: what deck text hits most, the strict "change how, not what"
rule, and the mandatory second pass.

## Load the pattern library first

Before editing, load `humanizer-zh` for its full set of AI-writing tells. **If it
isn't installed, install it on demand** — `npx skills add op7418/Humanizer-zh` (or
`git clone https://github.com/op7418/Humanizer-zh`) into your own skills directory,
then load it. Don't skip it on a "couldn't load" excuse when it can simply be
installed. **Only if you truly can't install it (offline / sandboxed)** does the
fallback apply: this skill ships no notes-voice linter of its own, so go through the
deck-specific tells listed below by hand instead. Either way, build your copy in a
plain register from the START (don't defer de-toning to the end — that's how the
source project ended up with a whole separate cleanup pass it didn't need).

## The tells deck text hits most

These are the ones that recur in report slides specifically:

- **Em-dash stacking** — dashes used to glue clauses together.
- **Rule-of-three** — everything packaged in triplets.
- **Negation parallelism** — "not just X, but Y" / "不只是X，而是Y".
- **Range cliché** — "from X to Y" / "从X走向Y" as an empty arc.
- **Poetic / personified sub-headings** — "breathing light", etc.
- **"When X meets Y" titles** — "当照片遇见原话".
- **Mechanical bolding** — bolding for emphasis everywhere until nothing stands out.
- **Empty upbeat endings** — hollow inspirational closers.
- **Promotional register** — marketing-brochure phrasing in a research deck.

Plain titles, plain claims, no dash stacking, no triplets, no negation/range
clichés, no decorative bolding, no slogan endings.

## The strict rule: change HOW it's said, not WHAT is said

De-toning must never alter content. Technical parameters (4.5:1, ±150 mm, ≤25
people), theory names (SEEV / peak-end / WCAG / Nielsen / Norman / Morville),
citations, table data, and problem items all stay exactly as they were. **Prove
it** with a grep count: count the technical terms / citations before and after and
confirm they're identical (the source project verified 36 technical terms unchanged
and em-dashes dropped 34→1). Reading by eye is not reliable for this.

For a layout-coupled deck, the lead agent edits the slide text itself, because each
change can shift text length and must be re-rendered to confirm the layout didn't
break. Pure long-form prose docs can be outsourced to a sub-agent — but the prompt
must carry the same strict rule and the grep-count self-proof, and the lead agent
spot-checks the result.

## The mandatory second self-check

De-toning is NOT done after one replacement pass. **Re-read / re-render and check
that you didn't swap one AI pattern for another.** The classic failure (which
happened in the source project): replacing a "from-X-to-Y" range cliché with a
"not-just-X-but-Y" negation cliché — trading one tell for another. When you find
that, fix it again until it lands on genuinely plain phrasing.

After editing deck text, re-render: a changed string can change line-breaks and
break the layout. Confirm on the rendered page, not in the script.
