# Build & QA — python-pptx technique, the render loop, and the two macOS/zsh traps

How the deck is actually built and verified: the helper library, the one CJK
technique everything depends on, aspect-fit images, the render→look→fix loop, and
the two shell traps that repeatedly broke the render chain in the source project.
The scripts in `scripts/` already implement all of this — this reference explains
WHY so you can extend them safely.

## Contents
- [1. The CJK font fix (most important low-level technique)](#1-the-cjk-font-fix)
- [2. Helper library overview](#2-helper-library-overview)
- [3. Aspect-fit images + photo border + missing-file tolerance](#3-aspect-fit-images)
- [4. Tables: multi-line cells + severity coloring](#4-tables)
- [5. The QA render loop](#5-the-qa-render-loop)
- [6. The two macOS / zsh traps](#6-the-two-macos--zsh-traps)
- [7. Font download / install / render-verify](#7-font-download--install--render-verify)
- [8. Reading a long session transcript (pre-work tool)](#8-reading-a-long-session-transcript)

---

## 1. The CJK font fix

python-pptx only sets `a:latin` by default, so Chinese glyphs silently fall back to
a default font. You must write all three typefaces — `a:latin`, `a:ea`, `a:cs`:

```python
def _set_font(run, name):
    rPr = run._r.get_or_add_rPr()
    for tag in ("a:latin", "a:ea", "a:cs"):
        el = rPr.find(qn(tag))
        if el is None:
            el = parse_xml('<a:%s xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"/>'
                           % tag.split(":")[1])
            rPr.append(el)
        el.set("typeface", name)
```

Needs `from pptx.oxml.ns import qn` and `from pptx.oxml import parse_xml`. This is
the same trick `insert_notes.py` uses (its `set_ea`). It is the first thing to fix
and the thing never to bypass — `deck_kit.txt()` routes every run through it.

## 2. Helper library overview

`deck_kit.py` defines three constant dicts at the top (FS / colors / canvas-margins)
and references them everywhere so there are no scattered magic numbers. The helpers:

| Helper | Job |
|---|---|
| `_set_font(run, name)` | CJK three-typeface write (§1) |
| `new_deck()` / `PageCounter` | blank 16:9 presentation; self-incrementing page numbers |
| `txt(...)` | multi-paragraph, multi-run text box; run tuple `(text, size, color, bold, font)`; margins zeroed; auto `_set_font` |
| `rect / hline / bg` | rectangle (shadow off), horizontal rule, full-page background |
| `footer(s, page)` | footer rule + running `FOOTER_TEXT` + 2-digit page number (Inter) |
| `new(prs, blank, page, kicker, title)` | content-page factory: bg + kicker + H1 + accent rule + footer |
| `subt(s, text, y)` | small grey sub-title under H1 |
| `bullets(...)` | `[(head, body), ...]`; marker + head Bold, body Regular |
| `callout(...)` | tinted box + left accent bar + H2 + body |
| `add_image_fit(...)` | aspect-fit image with photo border + missing-file tolerance (§3) |
| `gallery(s, items, y, bh, n)` | n=2/3/4 auto column span + x-origins, batches `add_image_fit` |
| `table(...)` | hand-drawn table, multi-line cells, severity coloring, quote column (§4) |
| `diag_bar / chip` | bottom diagnostic strip (diagnosis pages only); small label chip |
| `cover / divider / ending` | the three white-background special pages |

Drive pages from data (see `example_build.py`); don't hand-place boxes.

## 3. Aspect-fit images

```python
with Image.open(path) as im: pw, ph = im.size
box_ar = bw/bh; img_ar = pw/ph
if img_ar > box_ar: w = bw; h = Emu(int(bw/img_ar))   # wider -> fit width
else:               h = bh; w = Emu(int(bh*img_ar))   # taller -> fit height
l = Emu(int(bl+(bw-w)/2)); t = Emu(int(bt+(bh-h)/2))  # center in box
# white "photo-paper" border, 0.0075 in (11430 EMU) inset:
rect(s, l-Emu(11430), t-Emu(11430), w+Emu(22860), h+Emu(22860),
     fill=WHITE, line_color=LINE_DK, line_w=Pt(1.0))
s.shapes.add_picture(path, l, t, w, h)
```

If `path` doesn't exist, `add_image_fit` draws a TINT2 placeholder + caption instead
of crashing — a missing image never aborts the whole build.

## 4. Tables

`table()` is hand-drawn (rects + text), not a pptx table, for full control:
- header row: per-column `rect(fill=ACCENT)` + white Bold centered text.
- body rows: alternating fill `fills[i%2]`, per-cell `rect(line=LINE, 0.5pt)`.
- multi-line cells: `row[j].split("\n")` → one paragraph per line, vertically
  centered (`anchor=MIDDLE`).
- severity column (`sev_col`): colored by SEV_HI/MD/LO based on the label text and
  bolded.
- quote column (`quote_col`): ACCENT + SERIF for a testimonial feel.

## 5. The QA render loop

**Prerequisites.** The render loop needs three external tools: `fc-list`
(fontconfig), `soffice` (LibreOffice), and `pdftoppm` (poppler), plus Python's
Pillow. On macOS: `brew install fontconfig poppler` for the CLI tools and install
LibreOffice (`brew install --cask libreoffice` or the .app); `pip install
python-pptx pillow` for the Python side. `render_qa.py` already probes for `soffice`
under common paths and errors clearly if a tool is missing.

python-pptx is invisible; only a render shows real quality. The loop
(`render_qa.py` automates it):

```bash
python3 build.py                                   # ① build
soffice --headless --convert-to pdf "OUT.pptx"     # ② pptx -> pdf
mkdir -p /tmp/qa && pdftoppm -png -r 88 OUT.pdf /tmp/qa/s   # ③ pdf -> per-page png
# ④ PIL overview grid; ⑤ Read the PNGs -> find problems -> fix script -> back to ①
```

Look at high-risk layouts first (cover, card grids, dense tables, multi-image
pages). DPI 80–100 is enough to judge layout. The two PIL stitchers (overview grid
+ tall detail montage) are in `render_qa.py`. In the source project this loop caught
wrong images, too-small fonts, oversized gallery gaps, and un-reddened quotes,
none of which were visible in the script.

**No LibreOffice?** The render loop is how you SEE the deck — you can't skip seeing
it, but you can substitute the renderer. Open the `.pptx` in PowerPoint or Keynote
and export a PDF (or per-slide thumbnails / PNG export), then read those images for
the same alignment / overflow / CJK-fallback / line-break checks. The discipline is
the same (iterate only on a real render); only the tool that produces the render
changes. Once any PDF exists, `pdftoppm` + the PIL stitchers in `render_qa.py` still
apply to it.

## 6. The two macOS / zsh traps

These repeatedly broke the render chain; both are handled in `render_qa.py`, but
know them when running ad-hoc commands:

1. **macOS has no `timeout`.** `timeout 120 soffice ...` → `command not found:
   timeout`. Run `soffice` directly, or `brew install coreutils` and use `gtimeout`.
2. **zsh aborts a whole `&&` chain on an empty glob.** `pdftoppm ... && montage
   /tmp/qa/*.png` fails with `no matches found: *.png` when no PNGs exist yet, and
   the WHOLE chain dies at the prior step. Fix: run render and montage as SEPARATE
   commands (render to disk first, then a separate PIL step), and build PNG
   filenames explicitly with `range()` / `f"s-{n:02d}.png"` instead of a bare `*`.

## 7. Font download / install / render-verify

`install_fonts.sh` probes for premium CJK fonts, pulls Noto Sans/Serif SC (variable
TTF, OFL) from google/fonts if absent, runs `fc-cache`, and verifies family names
with `fc-list`. Key URLs:

```
https://raw.githubusercontent.com/google/fonts/main/ofl/notosanssc/NotoSansSC%5Bwght%5D.ttf
https://raw.githubusercontent.com/google/fonts/main/ofl/notoserifsc/NotoSerifSC%5Bwght%5D.ttf
```

**Then render-verify before a full build.** Variable fonts sometimes don't
distinguish Regular/Bold in LibreOffice — generate a sample page with serif
Regular/Bold, sans Regular/Bold, and Inter, render it (`render_qa.py`), and confirm
both weights are visibly distinct before committing the whole deck to that font.
Empirical-first: prove the font renders, don't assume it.

Also tell the user: a .pptx on a machine without these fonts will fall back; for
sharing / projecting, prefer the embedded-font PDF.

## 8. Reading a long session transcript (pre-work tool)

When a task starts from a session jsonl that contains base64 images (can be many
MB), don't Read it whole. First `python3` to count `type` distribution and learn the
schema, then walk each line and emit by role: user message, assistant text,
thinking summary, tool_use summary (truncate command / large text to ~200 chars +
"…[truncated]"), tool_result summary (drop base64, truncate long results). Write a
readable `transcript.md` for review sub-agents. The key trick is truncating tool
commands / big text and skipping base64 image blocks entirely, or the "readable"
version still explodes.
