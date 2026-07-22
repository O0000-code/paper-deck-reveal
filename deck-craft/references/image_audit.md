# Image Audit — figure number ≠ file number, and how to never ship a wrong image

A dedicated gate against wrong / mislabeled images. In the source project this is
what caught a gold relief wall captioned as a "photo-spot", a normal interactive
projector captioned as a "broken screen", and a history-timeline wall captioned as
"route signage" — each of which would have destroyed credibility on screen. Run
this audit BEFORE placing any image, and treat its output as the single source of
truth for which image goes where with what caption.

## The core principle

**Figure number ≠ file number. File names and original captions are not
trustworthy.** Source decks and reports routinely:
- reuse the same image file for several different "Figure N" captions, and
- write captions that describe a MINOR element in the frame, not the main subject.

So the only reliable caption is the one you write after LOOKING at the picture.
Never infer "image N ≈ file N" arithmetically — it will be wrong wherever images
are reused.

## The method

1. **Contact sheet first (batch triage).** Run `contact_sheet.py` on the image
   directory (or an explicit list). It produces a thumbnail grid with a RED filename
   label on each cell so the file is unmistakable while you check its subject.
   ```bash
   python3 scripts/contact_sheet.py --dir /path/to/images --out /tmp/contact.png
   # then Read /tmp/contact.png
   ```
2. **Full-resolution check for key / suspect images.** Any image that is a visual
   highlight, or whose subject is ambiguous at thumbnail size, gets opened at full
   resolution and confirmed individually. (Roughly: thumbnail-triage everything,
   full-res ~a third of them.)
3. **Write a correction list + manifest.** For every image you intend to use,
   record what it actually shows, the corrected caption, and its severity tier.
   Place ONLY verified images, with corrected captions.

## Correction-list format

Lead with a correction table for the images whose original caption / prior use
disagrees with the real content — these are the ones that matter when choosing:

| File | Original caption | Real main subject (eyes-on) | Problem | Severity | Correct use |
|---|---|---|---|---|---|
| (file) | (their caption) | (what you actually see) | (mismatch) | 🔴/🟡/⚪ | (right caption + where) |

Severity tiers:
- 🔴 **subject completely wrong** — would mislead the audience; must follow the
  "correct use" or not be used at all.
- 🟡 **caption skews to a minor element / wrong category** — main subject is
  mis-described; usable with the corrected caption.
- ⚪ **minor wording drift** — basically fine; tidy the caption.

Then a full manifest of every candidate image:

| File | Original caption | Real content (verified) | Suggested caption | Theme / chapter | Clarity | Suspect? |
|---|---|---|---|---|---|---|

And a "recommended images" shortlist grouped by theme (only high-clarity,
unambiguous ones), with 🔴 items annotated to ensure the "correct use" is honored.

## Discipline that prevents recurrence

- When two different images share a name or concept (e.g. two different walls both
  called "today's campus"), call out the distinction explicitly in the manifest so
  selection can't confuse them.
- Captions on neutral introduction pages stay neutral / highlight-toned (no
  critique); diagnosis-page captions may name the problem.
- Don't overstate what a low-resolution image shows — if a warning label isn't
  legible, don't claim it.
- The manifest is the ONLY selection source. Build-time image assignment reads the
  manifest, never the original figure numbers.
