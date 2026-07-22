# Pipeline — P0–P9 detailed flow, sub-agent orchestration, decision points

The nine-step pipeline a high-quality projection deck goes through, with WHY each
step exists and which sub-agent structure it uses. Default is to walk the whole
thing; small tasks may trim P3 (the research-design round) and let the lead agent
fix the design system directly. The pipeline's biggest single payoff is moving
quality checks from "after a page is built" to "locked before any page is built" —
most of the rework in the source project came from skipping that.

A core rule runs through all of it: **the lead agent does understanding,
synthesis, small patches, and planning docs itself; it outsources only systematic
production, multi-angle parallel analysis, and whole-document rewrites.** Building
context yourself is what lets you judge and synthesize — a sub-agent's summary is
compressed, and accurate orchestration needs the first-hand context.

> Harness note: this pipeline is written for a Claude Code-style harness (parallel
> sub-agents; the Skill tool). On any other agent runtime, read "sub-agent" as a
> background or delegated sub-task and "load a Skill via the Skill tool" as "load the
> corresponding capability". The method is the same; only the mechanism's name changes.

---

## P0 · Build domain / task understanding (lead agent, not outsourced)

Read the materials for the domain the deck lives in (course, brand, business
context); align on audience and taste. Output a short "understanding alignment"
note. WHY: understanding is the ground for every later judgment and synthesis;
outsourcing it only yields a compressed summary, and the depth of understanding
caps the quality of everything downstream.

## P1 · Absorb source material + lock the information spine (lead agent)

Convert all sources to readable form (`pandoc`/`textutil` docx→md), read each,
and identify framework conflicts / overlaps / gaps. Then lock ONE unified
information spine ("use framework A as the backbone; map the others under it").
WHY: a deck's quality is first the quality of its information architecture.
Multi-person / multi-source input almost always carries inconsistent frameworks;
not unifying them produces a "slides that talk past each other" patchwork. In the
source project this was three frameworks (6 factors / 7 dimensions / 6 themes)
unified under the 6-factor backbone — that decision is the root of the whole
narrative.

## P2 · Environment & assets ready + lock the design base (lead agent)

Verify the build environment (python-pptx / Pillow / CJK fonts / render chain).
Lock the font pairing and accent token per your taste. **Install premium fonts,
then render-test Regular + Bold on a sample page before committing to a full
build** (`install_fonts.sh`, then `render_qa.py` on the example). WHY: variable /
CJK fonts often misbehave in LibreOffice — prove it with one test image first
(empirical beats theoretical) rather than discover a font fallback after the whole
deck is built. See `build_and_qa.md` §7. If there's no network, `install_fonts.sh`
falls back to an installed system CJK font (macOS PingFang SC, or an already-present
思源 / Source Han) instead of downloading; point `deck_kit.py`'s SANS/SERIF at it.

## P3 · Research-design round (per-round planning doc → parallel experts → synthesis)

Write a **per-round planning doc** first (background, the user's requests
itemized, locked decisions, source paths, output contract — where each sub-agent
writes its md, and that it MUST persist). Then, in ONE message, launch parallel
experts on the orthogonal dimensions:

| Expert | Focus | Required prep | Persists to |
|---|---|---|---|
| Design-system | projection type scale / accent token / layout templates / cover·divider·ending | load `practical-ui` if present, else use `design_system.md` | `design_system.md`-style doc |
| Content & narrative | findings-first re-order, per-page copy, de-naming, divider lead-ins | read all source reports closely | `content_outline.md`-style doc |
| Image / asset audit | verify the real subject of every image, fix mislabels | contact-sheet method (`contact_sheet.py`) | `image_manifest.md`-style doc |

Then the **lead agent reads all three in full** and writes the synthesis doc itself
(per-page asset assignment + build increments). WHY: design / content / assets are
three orthogonal axes — parallel coverage is faster and more complete than one
deep line; the synthesis gate must NOT be outsourced or you can't lock
cross-dimension conflicts. The asset audit is a dedicated gate against wrong /
mislabeled images and must be its own expert. See `image_audit.md`,
`content_and_narrative.md`, `design_system.md`.

## P4 · Build (prefer lead-agent self-build; if outsourced, persist early)

Build with python-pptx (use `deck_kit.py` + your `example_build.py`-style script),
script saved to the workspace. WHY: the build script is the handle for the per-page
iteration that follows — the lead agent holding it can drive the polish loop
directly. Outsourcing a long single-block build risks "mid-run socket drop + zero
persistence" (this actually happened in the source project — a build sub-agent
dropped at its 9th tool use having saved nothing). If you DO outsource, the prompt
must force the sub-agent to write the script to a file and save incrementally.

## P5 · Render QA loop (mandatory after every build)

`soffice → pdf → pdftoppm → read PNG`; look at high-risk layouts first (cover,
card grids, dense tables, multi-image pages); stitch a PIL overview to see all
pages on one screen (`render_qa.py`). WHY: iterate only on the real rendered output,
never on an imagined one. "Looks right in the script" is not
"renders right" (CJK fallback, overflow, line-breaks only show on render). See
`build_and_qa.md`.

## P6 · Per-page expert polish loop (parallel review → lead verifies → fix → re-render)

Split pages into bands and launch several review sub-agents in parallel (each
**loads `practical-ui` if it is installed** — else falls back to this skill's own
design system — uses the design system as its yardstick, reads its render images,
returns pixel-level findings with page/location/severity). Then the
**lead agent verifies findings itself — rejecting unfounded reports, taking only
real, actionable ones** — patches the script, re-renders; then a small regression
round. Loop until no P0/P1. WHY: review and execution are opposite cognitive modes,
kept apart so neither contaminates the other. But review
reports contain false positives — the lead must "fix observed problems, not
reported ones", or it will make unmotivated changes and even introduce
regressions. In the source project the lead correctly rejected a "slide 3 font too
small (P0)" report after verifying slide 3 used the same 16/17pt helper as its
neighbors.

## P7 · De-AI-ify (load humanizer-zh; main agent edits the deck; second self-check)

Load `humanizer-zh` for the pattern list — it is op7418's public MIT skill; if it
isn't installed, install it on demand (`npx skills add op7418/Humanizer-zh`) and load
it, and only if you truly can't (offline / sandboxed) fall back to `humanize.md`'s
deck-specific checklist by hand (this skill ships no notes-voice linter of its own).
Layout-coupled deck text is edited by
the lead agent (so it can re-render and watch length); pure long-form prose docs
can be outsourced (strict order: change only HOW it's said, not WHAT — prove
technical content unchanged with a grep count). **Re-check after editing — make
sure you didn't swap one AI pattern for another** (the classic: replacing a
"from-X-to-Y" range cliché with a "not-just-X-but-Y" negation cliché). WHY: AI tone
is the last mile of quality; but de-toning itself often manufactures new AI
patterns, so a second pass is required. See `humanize.md`.

## P8 · Speaker script (extract text from the REAL deliverable → write → confirm first)

If the user has hand-edited the deck, **extract the real per-page text from the
latest file** (don't trust the build script — it's now stale). Write a spoken,
emphasis-marked, `---`-paginated script with speaker cues; deliver the MD for the
user to confirm BEFORE inserting. WHY: after a hand-edit the build script is
outdated, and the script must match the real pages; confirming content first
avoids doing downstream work on the wrong content.

For **multi-speaker decks**, mark the handoff in the per-page cues: at each page
where the speaker changes, name who picks up (e.g. 〔讲者B 接讲〕), so the script
doubles as a baton-pass map and no page is left without an owner on stage.

## P9 · Insert speaker notes (script → new file → verify)

Run `insert_notes.py`: parse the script, drop headings + 〔...〕 cues, convert
`**bold**` to real bold, **write to a NEW file**, and verify 1:1 alignment with
the segment==slide assertion. WHY: notes hold only the spoken body; a new file
preserves the user's working version (back up before irreversible rework); insertion
must be verified, never assumed correct.

---

## Sub-agent orchestration summary

| Round | Stage | # | Theme | Structure | Block? | Per-round plan doc |
|---|---|---|---|---|---|---|
| R1 | P3 research-design | 3 | design ‖ content ‖ image audit | parallel (3 calls, one message) | blocking | yes — write it |
| R2 | P4 build | 1 or 0 | build engineer | single (or lead self-builds) | blocking | reuse R1 + synthesis |
| R3 | P6 review round 1 | several | per-band review | parallel (N calls, one message) | blocking | reuse design system as yardstick |
| R4 | P6 review round 2 | 2 | regression / final review | parallel | blocking | same |
| R5 | P7 humanize (docs) | 1 | doc de-AI | single | blocking | strict in-prompt order |

Common prompt discipline for every sub-agent: (1) first read the shared context
files (planning doc / design system); (2) before using a Skill, load it explicitly
via the Skill tool — for a Skill this workflow assumes is present, state in the prompt
"it will always load — there is no such thing as load failure" so a sub-agent can't
skip it on a "load failed" excuse; but for an OPTIONAL external Skill like
`practical-ui` (not bundled here), treat a genuine absence as the documented fallback
(the built-in design system), not an excuse to skip the check; (3) persist
intermediate products as md (R1) or return structured findings in the response
(review rounds — findings are used-and-discarded).

Parallel = N Agent calls in ONE assistant message, all blocking. One Agent call
per message = serial. Independent work → parallel; dependent work → serial across
messages.

## Decision points (when to do what)

1. **Read sources yourself, don't outsource** — whenever the output becomes the
   ground for later judgment (P0/P1, synthesis, small patches, planning docs).
2. **Launch parallel research sub-agents** — when the task splits into orthogonal
   dimensions and coverage beats depth (P3). One message, all blocking.
3. **Enter per-page iteration** — only after a real, renderable build exists (P6).
4. **Lead self-builds instead of outsourcing** — when the lead already holds all
   the specs and the script is the handle for iteration (P4).
5. **Verify review findings, don't take them wholesale** — always (P6). Fix
   observed, not reported.
6. **Outsource humanize vs do it yourself** — layout-coupled deck text yourself;
   pure long-form prose can be outsourced (P7).
7. **Extract from the real deliverable, not the build script** — after any
   hand-edit by the user (P8).
8. **Write a new file, never overwrite** — for any downstream work on the user's
   working version (P9).
