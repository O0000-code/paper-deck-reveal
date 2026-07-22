# Design System — projection-ready, content-dense decks

The complete, reusable design system for a projection deck: type scale, color
tokens, fonts, grid/spacing, eight layout templates, and a do/don't list. Every
number here is ready to write straight into python-pptx (inches / points / RGB),
and `deck_kit.py` already encodes all of it. Treat this as the **design
authority**: when content and design conflict, content wins on copy and design
wins on layout/size/color.

This is the generic, brand-agnostic version. The single accent color is a token
(`ACCENT`); pick your own desaturated brand color. The neutral foundation, type
scale, grid, and templates are invariant — change them only with a measured
reason.

## Contents

- [0. Core decisions (read this first)](#0-core-decisions-read-this-first)
- [1. Type scale (the projection floor is 16 pt)](#1-type-scale)
- [2. Fonts (three typefaces, two weights)](#2-fonts)
- [3. Color tokens (quiet luxury)](#3-color-tokens)
- [4. Spacing & 12-column grid](#4-spacing-and-grid)
- [5. Eight layout templates](#5-eight-layout-templates)
- [6. Do / Don't (avoiding the AI look)](#6-do--dont)

---

## 0. Core decisions (read this first)

- **Projection readability floor = 16 pt.** Anything carrying real information
  (body / table body / bullets) is >= 16 pt. Only non-critical metadata (footer,
  source, units) may drop to 11–13 pt and never carries comprehension. A 13.333 in
  canvas projected onto a 2–4 m screen, viewed from 3–8 m, has a far smaller
  visual angle than a web page at arm's length — hence the floor.
- **Type scale:** base body = 16 pt, ratio 1.25 (Major Third); big titles jump
  harder (cover 60, chapter number 150) for drama. Full table in §1.
- **Three fonts:** serif (Noto Serif SC) for "history weight" — covers, dividers,
  page H1, closing line, big serial numbers, pull-quotes; sans (Noto Sans SC) for
  "projection clarity" — body, bullets, tables, labels, footer; Inter for pure
  latin words & numbers. Two weights only: Regular + Bold.
- **Quiet luxury:** white / near-white foundation (~90% of every page) + neutral
  grey scale + a SINGLE desaturated accent used only as garnish (<5% of area).
  No full-page color blocks.
- **Cover** is a calm vertical composition on white (no big color band). **Chapter
  dividers** carry a fixed "chapter X of N" progress indicator. **Ending** is one
  centered serif line on white — nothing else.

---

## 1. Type scale

Base B = 16 pt, ratio r = 1.25. Up: 16 → 20 → 25 → 31 → 39 → 49 → 61 (rounded into
a clean set), with larger jumps for display. line-height decreases as size grows:
body 1.4–1.5; titles 1.1–1.2; display 1.0–1.08.

| Role | pt | Font | Weight | line_spacing | Where |
|---|---|---|---|---|---|
| Cover title | 60 | SERIF | Bold | 1.0 | cover headline only |
| Cover subtitle | 24 | SANS | Regular | 1.15 | cover sub |
| Cover kicker | 15 | SANS | Bold | 1.0 | tiny top label |
| Chapter number | 150 | SERIF | Bold | 1.0 | divider "01–NN" |
| Chapter title | 40 | SERIF | Bold | 1.1 | divider name |
| Chapter lead | 17 | SANS | Regular | 1.45 | divider one-liner |
| Closing line | 34 | SERIF | Bold | 1.25 | ending headline |
| Page H1 | 30 | SERIF | Bold | 1.1 | every content page title |
| Page kicker | 14 | SANS | Bold | 1.0 | "NN · module" above title — never a name |
| Card / section H2 | 18 | SANS | Bold | 1.1 | card titles, callout titles |
| Bullet head | 17 | SANS | Bold | 1.35 | leading keyword of a bullet |
| Bullet body | 16 | SANS | Regular | 1.4 | bullet text, body, callout body |
| Paragraph | 17 | SANS | Regular | 1.5 | running narrative, neutral intro |
| Table header | 15 | SANS | Bold | 1.0 | white-on-accent header row |
| Table body (std) | 15 | SANS | Regular | 1.05 | <= 4 column tables |
| Table body (dense) | 14 | SANS | Regular | 1.05 | >= 5 column / long-text tables (only <16 exception) |
| Big number | 48–96 | SERIF | Bold | 1.0 | card serials ①②③, key stats; default 72 |
| Caption | 13 | SANS | Regular | 1.15 | image caption |
| Pull-quote | 15 | SERIF | Regular | 1.2 | interview lines, in accent color |
| Footer text | 11 | SANS | Regular | 1.0 | running footer |
| Page number | 12 | LAT (Inter) | Regular | 1.0 | bottom-right |
| Metadata / source / unit | 12–13 | SANS / LAT | Regular | 1.1 | citations, footnotes |

Floor restated: the smallest size that carries comprehension = 16 pt (dense tables
14 pt is the only concession). The `FS` dict in `deck_kit.py` encodes this set.

---

## 2. Fonts

| Constant | Family | Role | Weights |
|---|---|---|---|
| `SERIF` | Noto Serif SC | cover title · divider number+name · page H1 · closing line · big card serials · pull-quotes | Bold (titles/numbers); Regular (quotes) |
| `SANS` | Noto Sans SC | body · bullets · H2 · table header+body · kicker · captions · callout · footer · chips | Bold (emphasis/H2/header) + Regular (body) |
| `LAT` | Inter | pure latin words & arabic numbers: ISO 9241 / WCAG 4.5:1 / 2002 / page numbers | Regular |

Rules: two weights only (Regular ↔ Bold; no thin/light/extra-bold). Titles always
SERIF, body always SANS — serif for weight, sans for projection clarity, never
mixed. For mixed CJK+latin runs, the CJK run uses SANS/SERIF (Noto includes latin
glyphs; set latin/ea/cs all to the CJK font via `_set_font`); only obvious latin
term lines / page numbers / ratios get their own Inter run. Don't split per
character.

---

## 3. Color tokens

```python
# Single accent (token — set yours; keep it desaturated, quiet-luxury):
ACCENT      # the one accent color           (deck_kit default is an example oxblood-neutral)
ACCENT_DK   # darker edge on accent fills
ACCENT_PALE # pale text ONLY on accent backgrounds
# Neutral foundation (~90% of every page; INVARIANT, tuned for AA on white):
INK    = #1F1F1F   # near-black body (~15.3:1)
GREY   = #555555   # secondary text (~7.4:1, passes AA)
GREY_L = #808080   # weak/metadata (~3.9:1; only >=14 pt or non-critical)
LINE   = #DDD8D6   # divider lines / card borders (warm neutral)
LINE_DK= #C4BEBB   # stronger divider (table edges / photo border)
TINT   = #F7F2F2   # ultra-low-chroma warm fill (callouts)
TINT2  = #FAF9F8   # near-white card fill (one step off white)
WHITE / PAPER = #FFFFFF
# Severity trio (earthy / desaturated; accent + ALWAYS a text label):
SEV_HI = ACCENT    # high
SEV_MD = #9A733F   # mid  = muted bronze
SEV_LO = #6E7A70   # low  = muted sage
```

Usage rules:
1. White / near-white is the foundation (~90%): page bg always `PAPER`; cards
   `TINT2` or `WHITE`+border; callouts `TINT`.
2. **Accent is garnish, not background.** It appears only on: the short title rule,
   kicker text, table header rows, thin card bars (<= 0.08 in), divider number +
   progress bar, severity "high", chips. **No full-page accent blocks** (cover /
   ending / divider are all white). Total accent area < 5%.
3. Severity colors always carry a text label ("high/mid/low") — color never
   conveys meaning alone (WCAG).
4. Lines use `LINE` (0.75 pt) / `LINE_DK` (0.5 pt table grid). Never pure black.
5. Key body is always `INK`; secondary `GREY`; weakest metadata `GREY_L` and only
   >= 14 pt.

---

## 4. Spacing and grid

Base unit 0.1 in (≈7.2 pt, the 8 pt system on a 13.333 in canvas). T-shirt
spacing: XS 0.10 / S 0.18 / M 0.28 / L 0.42 / XL 0.60 / XXL 0.90 (inner small,
outer large).

Page margins / safe area (content pages):

| Quantity | Value (in) |
|---|---|
| L/R margin | 0.60 (right edge x = 12.733) |
| Content width | 12.13 |
| Top → kicker | 0.42 |
| Header height | 1.30 |
| Content safe-area top | 1.62 |
| Content safe-area bottom | 6.85 |
| Footer rule y | 7.02; footer text y 7.08 |

12-column grid (content width 12.13, gutter 0.18, single column ≈ 0.846). Common
spans (use directly):
- Half (6 col): 5.965; left x=0.60, right x=6.765
- Third (4 col, 3 cards/images): 3.95; x=0.60/4.73/8.86; gx 0.18 (images 0.19)
- Quarter (3 col, 4 images/cards): 2.948; x=0.60/3.728/6.857/9.985; gx 0.13
- Full (12 col): 12.13, x=0.60

These spans, x-origins, and `gx` values are **already encoded inside `deck_kit.py`**
(`gallery()`, `cards()`, `compare()`); don't hand-place boxes from them. `gx` is the
effective inter-column gap that results from the span + x-origins — it is here for
understanding, not a call parameter you pass. You read these numbers to reason about
the layout; the helpers write them.

Component spacing: card padding 0.24 in (L/R) / 0.20 in (T/B); card top/left bar
0.07 in; card border 0.75 pt; bullet gap 8 pt, lh 1.4; paragraph lh 1.5; image→
caption 0.06 in; photo white border 0.75 pt + 0.0075 in white inset; table rows
0.40 in std / 0.58–0.92 multi-line / 0.42 header.

---

## 5. Eight layout templates

All content pages (except cover / divider / ending) = `PAPER` white + unified
title area + content + footer. Cover / divider / ending carry NO footer.

**① Cover** — top accent kicker → short accent rule → huge serif headline (60, y≈1.55)
→ subtitle (24 GREY) → one qualifier line (15 GREY_L) → an N-person role-card row
(2.28 wide, TINT2 + left accent bar; name 16 INK Bold + role 13 GREY) → footer rule
+ meta line. No color band. (`cover()` in deck_kit.)

**② Chapter divider** — white. Huge serif number on the left (150 ACCENT, x=0.55
y=1.75) → chapter name on the right (40 INK, x=3.45) → short accent rule → one-line
lead (17 GREY). **Fixed top-right progress indicator**: "chapter X of N" (12 GREY,
right) + a row of N equal segments (each 0.40×0.09, gap 0.06, right-aligned to
x=12.733; reached chapters incl. current filled ACCENT, rest LINE). (`divider()`.)
The chapter label text, the segment coordinates, and the right-aligned packing are
all hard-coded in `divider()` — these numbers are for understanding the layout, not
for hand-placement; to relabel for an English deck, change the `CHAPTER_LABEL` token
in `deck_kit.py` rather than re-deriving the coordinates.

**③ Unified title area** (all content pages): kicker (0.60,0.42, 14 ACCENT Bold
SANS — never a name) / H1 (0.60,0.74, 30 INK Bold SERIF) / short accent rule
(0.62,1.46, 0.95 long, 2.6 pt) / content from y≈1.62. (`new()`.)

**④ Bullets / cards page** — left half (5.965) bullets (marker `—` ACCENT + head 17
Bold INK + body 16 Regular GREY, gap 8 pt, lh 1.4), right half a callout or image.
Callout = TINT box + left accent bar + H2 (18 Bold ACCENT) + body (16 GREY). 3-card
row: 3.95 wide, gx 0.18, card = big serial (SERIF 40–72 ACCENT) + H2 + body.

**⑤ Table page** — header accent-on-white-text (15 Bold), body 15 (dense 14), rows
0.40 std / 0.58–0.92 multi-line; first column Bold; severity column SEV_* with a
text label; alternating row fill (WHITE, TINT2); a 12–13 pt GREY_L footnote line
below. Column widths from the grid spans, total <= 12.13. (`table()`.)

**⑥ Gallery page (2/3/4 images)** — 2: box 5.965, x=0.60/6.765, h≈4.3, y=1.72; 3:
box 3.95, x=0.60/4.73/8.86, gx 0.19, h≈3.9, y=1.75; 4: box 2.948,
x=0.60/3.728/6.857/9.985, gx 0.13, h≈3.85, y=1.75. Each image via `add_image_fit`
(aspect-fit + photo-paper border). Caption below 0.06 in, 13 pt GREY, 1–2 lines.
Optional `diag_bar` at the page foot — **diagnosis pages only**, never neutral
intro pages (don't critique before introducing). (`gallery()`.)

**⑦ Two-column compare** — two equal 5.965 blocks, x=0.60/6.765, y=1.75. Each: a
0.55 in top color band (left neutral/SEV_MD, right ACCENT or by semantics) + H2 18
white + inner bullets 16 pt. Or a 3-column `table()` (dimension | A | B).

**⑧ Ending** — white. Centered serif line (1–2 short lines, 34 INK Bold) + centered
short accent rule (1.2 long, centered x=6.067) + one grey sub-line (16) + one
signature line (13 GREY_L). References moved out. Centering is allowed here because
it's only one headline + one short sub-line. (`ending()`.)

---

## 6. Do / Don't

**Do** — white/near-white foundation (~90%), accent only as garnish (<5%); body
>= 16 pt, sizes in a set, hierarchy via size+weight+color+space; two weights only,
serif titles / sans body; 12-col alignment, one dominant alignment (left), white
space generous (when unsure, go up a notch); cards grouped by thin border / pale
fill (common region), related near & unrelated far (proximity); severity / status
always with a text label; photos get a paper white border, captions verified by
audit; neutral intro + highlights first, problems later; table first column bold,
header accent-on-white, rows >= 0.40 in, dense tables only down to 14 pt; cover /
divider / ending white, ceremony from huge serif + minimal accent.

**Don't** (each is an AI tell the source project or its v1 actually committed) —
big color block + small text → white bg + big text; cramped, no breathing room →
go up a spacing notch; cheap high saturation (neon, full red/blue blocks, rainbow
coding) → one accent + three earthy tones; centered long paragraphs → body always
left, centering only for cover/ending 1–2 short lines; colored title that looks
like a link → H1 in INK serif, accent only kicker/number/severity; many fonts /
weights → three fonts, two weights; pure-black body / pure-black lines / too-bright
grey → INK #1F1F1F, warm LINE, key body never GREY_L; per-page name kickers →
de-name (names only on the cover role cards); stacked colored side-bars → at most
one thin <= 0.08 in bar; vague / wrong captions → audit each image; overloaded
ending → one line + one sub-line + one signature.
