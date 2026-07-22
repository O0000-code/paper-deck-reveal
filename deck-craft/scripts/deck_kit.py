# -*- coding: utf-8 -*-
"""
deck_kit.py — reusable python-pptx toolkit for projection-ready, content-dense decks.

This is the HEART of the deck-craft skill: a small, import-able library of the
constants + helpers that make a deck look "quiet-luxury" and read clearly when
projected (audience 3-8 m from a 2-4 m wide screen). Import it from your own
build script (see example_build.py) and feed it your content as data.

WHY a library, not a copy-paste template:
- The design system (font sizes, colors, margins, 12-column grid) is the same for
  every projection deck. You should never re-derive it. Tweak only the ACCENT token
  and your content.
- Every helper writes CJK fonts correctly via _set_font (a:latin / a:ea / a:cs —
  see below). This is the #1 reason Chinese text silently falls back to a wrong
  font in python-pptx. Do not bypass it.

WHAT TO CHANGE for your deck:
- ACCENT / ACCENT_DK / ACCENT_PALE — your single accent color (see set_accent()).
- FOOTER_TEXT — the running footer line (project name). Defaults to "".
- Everything else (FS, neutral greys, grid, helpers) is the invariant design system;
  leave it alone unless you have a measured reason.

The original (project-specific) deck this was distilled from hard-coded an
institution name, a few people's names, a single brand accent, several chapters of
content, and absolute image paths. ALL of that has been removed or parameterized
here. example_build.py shows how to supply your own.

Requires: python-pptx, Pillow. (pip install python-pptx pillow)
"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from pptx.oxml import parse_xml
import os
import sys

# Pillow is only needed if you embed images; import lazily so text-only decks run
# even without it installed.
try:
    from PIL import Image
    _HAS_PIL = True
except ImportError:
    _HAS_PIL = False

# ======================================================================
# 1. FONTS (three typefaces, two weights)
# ======================================================================
# SERIF carries "weight / history" — covers, dividers, page H1s, the closing line,
#   big serial numbers, pull-quotes.  SANS carries "projection clarity" — body,
#   bullets, tables, labels, footer.  LAT is for pure latin words & arabic numbers
#   (ISO 9241, 4.5:1, page numbers) so they don't ride on the CJK face.
# Defaults below assume Noto Serif SC / Noto Sans SC / Inter are installed
# (run install_fonts.sh first, and ALWAYS render-test both weights before a full
# build — variable fonts occasionally don't distinguish Regular/Bold in LibreOffice).
SANS = "Noto Sans SC"
SERIF = "Noto Serif SC"
LAT = "Inter"

# ======================================================================
# 2. FONT SIZES (the projection type scale — body floor is 16 pt)
# ======================================================================
# WHY 16 pt floor: a 13.333 in canvas projected onto a 2-4 m screen, viewed from
# 3-8 m, has a far smaller visual angle than a web page at arm's length. Anything
# carrying real information (body / bullets / table body) stays >= 16 pt. Only
# non-critical metadata (footer, source, units) may drop to 11-13 pt; dense tables
# (>= 5 columns) may drop to 14 pt as the single exception.
FS = dict(
    cover_title=60, cover_sub=24, cover_kick=15,
    div_num=150, div_title=40, div_lead=17, div_prog=12,
    end_quote=34, end_sub=16,
    h1=30, kick=14, h2=18, sub=17,
    bhead=17, bbody=16, para=17,
    th=15, td=15, td_dense=14,
    bignum=72, cap=13, quote=15, foot=11, page=12, meta=12,
)

# ======================================================================
# 3. COLORS (quiet luxury — neutral foundation, single accent as garnish)
# ======================================================================
# The neutral greys are the foundation (~90% of every page) and are INVARIANT —
# they are tuned for AA contrast on white and are not project-specific.
# The ACCENT trio IS project-specific; change it via set_accent() or by editing
# the three lines below. Default is a restrained deep oxblood-neutral; pick your
# own brand color but keep it desaturated (quiet luxury: sage not emerald,
# oxblood not fire-engine red).
ACCENT = RGBColor(0x8A, 0x1C, 0x1C)        # single accent (EXAMPLE default — replace)
ACCENT_DK = RGBColor(0x66, 0x14, 0x14)     # darker accent for edges on accent fills
ACCENT_PALE = RGBColor(0xEE, 0xCB, 0xCB)   # pale accent text ONLY on accent backgrounds

INK = RGBColor(0x1F, 0x1F, 0x1F)    # near-black body (not pure black; ~15.3:1 on white)
GREY = RGBColor(0x55, 0x55, 0x55)   # secondary text (~7.4:1, passes AA)
GREY_L = RGBColor(0x80, 0x80, 0x80)  # weak text / metadata (~3.9:1; only >=14 pt or non-critical)
LINE = RGBColor(0xDD, 0xD8, 0xD6)   # divider lines / card borders (warm neutral)
LINE_DK = RGBColor(0xC4, 0xBE, 0xBB)  # stronger divider (table edges / photo border)
TINT = RGBColor(0xF7, 0xF2, 0xF2)   # ultra-low-chroma warm fill (callouts)
TINT2 = RGBColor(0xFA, 0xF9, 0xF8)  # near-white card fill (one step off pure white)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
PAPER = RGBColor(0xFF, 0xFF, 0xFF)  # page background — always white

# Severity trio (earthy / desaturated; used ONLY as accents + always with a text label).
SEV_HI = RGBColor(0x8A, 0x1C, 0x1C)  # high  = accent (kept in sync by set_accent)
SEV_MD = RGBColor(0x9A, 0x73, 0x3F)  # mid   = muted bronze
SEV_LO = RGBColor(0x6E, 0x7A, 0x70)  # low   = muted sage


def set_accent(hex_str):
    """Set the single accent color from a hex string like '#8A1C1C' (or '8A1C1C').

    Derives a darker edge and a pale-on-accent variant, and keeps SEV_HI in sync.
    Call this once at the top of your build script if you don't want to edit the
    constants above. WHY a token: the accent is the ONE color that changes between
    brands; everything else (the neutral foundation) is fixed.
    """
    global ACCENT, ACCENT_DK, ACCENT_PALE, SEV_HI
    h = hex_str.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    ACCENT = RGBColor(r, g, b)
    ACCENT_DK = RGBColor(max(r - 38, 0), max(g - 38, 0), max(b - 38, 0))
    # Pale variant = blend each channel 82% toward white. Interpolating (rather than
    # the old "+90/+180/+180" per-channel bump, which only happened to work for a red
    # accent) preserves the accent's hue for any color — red, green, blue, bronze all
    # yield a believable pale tint of THAT hue instead of drifting to near-white.
    ACCENT_PALE = RGBColor(
        int(r + (255 - r) * 0.82),
        int(g + (255 - g) * 0.82),
        int(b + (255 - b) * 0.82),
    )
    SEV_HI = ACCENT


# ======================================================================
# 4. CANVAS / MARGINS (16:9, 12-column grid)
# ======================================================================
SW, SH = Inches(13.333), Inches(7.5)        # 16:9 canvas
ML = Inches(0.60)                            # left margin (right edge x = 12.733)
CONTENT_W = Inches(12.13)                    # content width = 13.333 - 0.60*2
CONTENT_TOP = Inches(1.62)                   # content safe-area top (below header)
# Common column spans on the 12-col grid (gutter 0.18 in):
#   half (6 col)  = 5.965 in   right half starts at x = 6.765
#   third (4 col) = 3.95  in   x = 0.60 / 4.73 / 8.86
#   quarter(3 col)= 2.948 in   x = 0.60 / 3.728 / 6.857 / 9.985

# Running footer text. Set this once for your deck (project / report name) or leave
# empty. Replaces the original project-specific footer string.
FOOTER_TEXT = ""

# Chapter-progress label on the divider. A module constant so an English deck can
# swap it to "Chapter {i} of {n}" in one place instead of editing divider() (this
# skill defaults to Chinese / mixed CJK-latin decks; see SKILL.md §1).
CHAPTER_LABEL = "第 {i} 章 · 共 {n} 章"


# ======================================================================
# 5. THE CJK FONT FIX (the single most important low-level technique)
# ======================================================================
def _set_font(run, name):
    """Write a:latin / a:ea / a:cs typefaces on a run.

    python-pptx only sets a:latin by default, so CJK glyphs silently fall back to
    a default font. Writing all three typefaces forces the chosen font for Chinese,
    latin, and complex-script text alike. EVERY helper below routes through this;
    insert_notes.py uses the identical trick. Never set a font without it.
    """
    rPr = run._r.get_or_add_rPr()
    for tag in ("a:latin", "a:ea", "a:cs"):
        el = rPr.find(qn(tag))
        if el is None:
            el = parse_xml(
                '<a:%s xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"/>'
                % tag.split(":")[1]
            )
            rPr.append(el)
        el.set("typeface", name)


# ======================================================================
# 6. PRESENTATION FACTORY + PAGE COUNTER
# ======================================================================
def new_deck():
    """Create a blank 16:9 presentation and return (prs, blank_layout)."""
    prs = Presentation()
    prs.slide_width = SW
    prs.slide_height = SH
    return prs, prs.slide_layouts[6]


class PageCounter:
    """Self-incrementing page counter (footer page numbers). Use pg.next()."""
    def __init__(self):
        self.n = 0

    def next(self):
        self.n += 1
        return self.n


# ======================================================================
# 7. PRIMITIVE HELPERS (text / shapes / lines / background / footer)
# ======================================================================
def txt(s, l, t, w, h, paras, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
        line_spacing=1.15, space_after=4, wrap=True):
    """Multi-paragraph, multi-run text box.

    paras = list of paragraphs; each paragraph = list of run tuples
    (text, size_pt, color, bold, font_name). Margins are zeroed and CJK fonts are
    written via _set_font. This is the workhorse every other text helper builds on.
    """
    tb = s.shapes.add_textbox(l, t, w, h)
    tf = tb.text_frame
    tf.word_wrap = wrap
    tf.vertical_anchor = anchor
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        p.space_after = Pt(space_after)
        p.space_before = Pt(0)
        for (s_, sz, col, bold, fn) in para:
            r = p.add_run()
            r.text = s_
            r.font.size = Pt(sz)
            r.font.bold = bold
            r.font.color.rgb = col
            r.font.name = fn
            _set_font(r, fn)
    return tb


def rect(s, l, t, w, h, fill=None, line_color=None, line_w=None):
    """Rectangle with default shadow removed. fill=None -> transparent."""
    sp = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, l, t, w, h)
    sp.shadow.inherit = False
    if fill is None:
        sp.fill.background()
    else:
        sp.fill.solid()
        sp.fill.fore_color.rgb = fill
    if line_color is None:
        sp.line.fill.background()
    else:
        sp.line.color.rgb = line_color
        sp.line.width = line_w or Pt(0.75)
    return sp


def hline(s, l, t, w, color=LINE, weight=Pt(0.75)):
    """Horizontal rule via a straight connector (no shadow)."""
    ln = s.shapes.add_connector(2, l, t, l + w, t)
    ln.line.color.rgb = color
    ln.line.width = weight
    ln.shadow.inherit = False
    return ln


def bg(s, color=PAPER):
    """Full-page background rectangle."""
    rect(s, 0, 0, SW, SH, fill=color)


def footer(s, page):
    """Footer rule + running text (FOOTER_TEXT) + right-aligned 2-digit page no."""
    hline(s, Inches(0.60), Inches(7.02), Inches(12.13), color=LINE, weight=Pt(0.75))
    if FOOTER_TEXT:
        txt(s, Inches(0.60), Inches(7.08), Inches(9), Inches(0.28),
            [[(FOOTER_TEXT, FS['foot'], GREY_L, False, SANS)]])
    txt(s, Inches(11.95), Inches(7.08), Inches(0.78), Inches(0.28),
        [[("%02d" % page, FS['page'], GREY_L, False, LAT)]], align=PP_ALIGN.RIGHT)


# ======================================================================
# 8. CONTENT-PAGE FACTORY + TITLE-AREA HELPERS
# ======================================================================
def new(prs, blank, page, kicker, title):
    """Content-page factory: page + bg + kicker + H1 + short accent rule + footer.

    Returns the slide. kicker is the small label above the title — keep it a
    SECTION/THEME tag, never a person's name (per the de-naming rule). pass a
    PageCounter().next() value as `page`.
    """
    s = prs.slides.add_slide(blank)
    bg(s)
    txt(s, ML, Inches(0.42), Inches(11), Inches(0.30),
        [[(kicker, FS['kick'], ACCENT, True, SANS)]])
    txt(s, ML, Inches(0.74), CONTENT_W, Inches(0.72),
        [[(title, FS['h1'], INK, True, SERIF)]], line_spacing=1.1)
    hline(s, Inches(0.62), Inches(1.46), Inches(0.95), color=ACCENT, weight=Pt(2.6))
    footer(s, page)
    return s


def subt(s, text, y=Inches(1.60)):
    """Small grey sub-title under the H1."""
    txt(s, ML, y, CONTENT_W, Inches(0.34), [[(text, FS['sub'], GREY, False, SANS)]])


# ======================================================================
# 9. CONTENT HELPERS (bullets / callout / images / gallery / table / chips)
# ======================================================================
def bullets(s, l, t, w, h, items, size=None, gap=8, lh=1.4, marker="—",
            mcolor=None, headcol=INK, bodycol=GREY):
    """Bullet list. items = [(head, body), ...].

    The marker and head are bold; body is regular. head=17 INK Bold, body=16 GREY
    Regular by default — both >= 16 pt (projection floor). marker defaults to an
    em-dash in the accent color.
    """
    mcolor = mcolor or ACCENT
    size = size or FS['bbody']
    paras = []
    for head, body in items:
        run = [(marker + "  ", FS['bhead'], mcolor, True, SANS),
               (head, FS['bhead'], headcol, True, SANS)]
        if body:
            run.append(("　" + body, size, bodycol, False, SANS))
        paras.append(run)
    txt(s, l, t, w, h, paras, line_spacing=lh, space_after=gap)


def callout(s, x, y, w, h, title, body_paras, fill=TINT, bar=None):
    """Tinted callout box with a left accent bar, H2 title, and body."""
    bar = bar or ACCENT
    rect(s, x, y, w, h, fill=fill, line_color=LINE, line_w=Pt(0.75))
    rect(s, x, y, Inches(0.07), h, fill=bar)
    txt(s, x + Inches(0.24), y + Inches(0.16), w - Inches(0.4), Inches(0.4),
        [[(title, FS['h2'], ACCENT, True, SANS)]])
    txt(s, x + Inches(0.24), y + Inches(0.62), w - Inches(0.46), h - Inches(0.7),
        body_paras, line_spacing=1.35, space_after=6)


def add_image_fit(s, path, bl, bt, bw, bh, caption=None, border=True):
    """Aspect-preserving image fit inside a box, centered, with a "photo-paper"
    white border. If the file is missing, draws a tinted placeholder + caption so a
    missing image NEVER aborts the whole build. Requires Pillow when the file exists.
    """
    if not os.path.exists(path) or not _HAS_PIL:
        rect(s, bl, bt, bw, bh, fill=TINT2, line_color=LINE)
        if caption:
            txt(s, bl, bt + bh + Inches(0.04), bw, Inches(0.34),
                [[(caption, FS['cap'], GREY, False, SANS)]], align=PP_ALIGN.CENTER)
        return
    with Image.open(path) as im:
        pw, ph = im.size
    box_ar = bw / bh
    img_ar = pw / ph
    if img_ar > box_ar:                      # image wider -> fit width
        w = bw
        h = Emu(int(bw / img_ar))
    else:                                    # image taller -> fit height
        h = bh
        w = Emu(int(bh * img_ar))
    l = Emu(int(bl + (bw - w) / 2))
    t = Emu(int(bt + (bh - h) / 2))
    if border:                               # white paper border, 0.0075 in inset
        rect(s, l - Emu(11430), t - Emu(11430), w + Emu(22860), h + Emu(22860),
             fill=WHITE, line_color=LINE_DK, line_w=Pt(1.0))
    s.shapes.add_picture(path, l, t, w, h)
    if caption:
        txt(s, bl, bt + bh + Inches(0.06), bw, Inches(0.40),
            [[(caption, FS['cap'], GREY, False, SANS)]],
            align=PP_ALIGN.CENTER, line_spacing=1.15)


def gallery(s, items, y, bh, n=None):
    """Image gallery row. items = [(path, caption), ...]. n in {2,3,4} picks the
    column span / x-origins automatically (else full width). Each image goes through
    add_image_fit, so missing files degrade gracefully.
    """
    n = n or len(items)
    if n == 4:
        bw = Inches(2.948)
        xs = [Inches(0.60), Inches(3.728), Inches(6.857), Inches(9.985)]
    elif n == 3:
        bw = Inches(3.95)
        xs = [Inches(0.60), Inches(4.73), Inches(8.86)]
    elif n == 2:
        bw = Inches(5.965)
        xs = [Inches(0.60), Inches(6.765)]
    else:
        bw = CONTENT_W
        xs = [Inches(0.60)]
    for i, (p, c) in enumerate(items[:n]):
        add_image_fit(s, p, xs[i], y, bw, bh, caption=c)


def cards(s, items, y, ch, n=None, fill=TINT2, bar=None,
          num_size=None, num_color=None):
    """A row of N (2/3/4) numbered cards — the "six-factors" layout (template ④).

    items = [(num, title, body), ...]; num is the big serial (e.g. "01" / "①").
    n in {2,3,4} picks the 12-column span + x-origins automatically (matching
    gallery() so cards and images line up across pages):
      3 cards -> 3.95 in, x=0.60/4.73/8.86  (gutter 0.18)
      4 cards -> 2.948 in, x=0.60/3.728/6.857/9.985 (gutter 0.13)
      2 cards -> 5.965 in, x=0.60/6.765
    Each card = `fill` (TINT2) body + a thin 0.07 in top accent bar + a large SERIF
    serial + an H2 title + GREY body. `ch` is the card height in inches/EMU.
    Drive it from data, the same way gallery()/table() are driven.
    """
    bar = bar or ACCENT                      # resolve at CALL time so set_accent() wins
    n = n or len(items)
    if y + ch > Inches(6.95):                # overflow guard (parity with table())
        sys.stderr.write(
            "deck_kit.cards: cards run past the safe area (bottom=%.2fin > 6.95in); "
            "lower ch or shorten the body.\n" % ((y + ch) / 914400.0))
    if n == 4:
        cw = Inches(2.948)
        xs = [Inches(0.60), Inches(3.728), Inches(6.857), Inches(9.985)]
    elif n == 3:
        cw = Inches(3.95)
        xs = [Inches(0.60), Inches(4.73), Inches(8.86)]
    elif n == 2:
        cw = Inches(5.965)
        xs = [Inches(0.60), Inches(6.765)]
    else:                                    # full-width single card fallback
        cw = CONTENT_W
        xs = [Inches(0.60)]
    num_size = num_size or FS['bignum']
    num_color = num_color or bar
    pad = Inches(0.24)
    for i, (num, title, body) in enumerate(items[:n]):
        x = xs[i]
        rect(s, x, y, cw, ch, fill=fill, line_color=LINE, line_w=Pt(0.75))
        rect(s, x, y, cw, Inches(0.07), fill=bar)          # top accent bar
        txt(s, x + pad, y + Inches(0.22), cw - pad * 2, Inches(1.0),
            [[(num, num_size, num_color, True, SERIF)]], line_spacing=1.0)
        txt(s, x + pad, y + Inches(1.30), cw - pad * 2, Inches(0.5),
            [[(title, FS['h2'], INK, True, SANS)]], line_spacing=1.1)
        if body:
            txt(s, x + pad, y + Inches(1.78), cw - pad * 2, ch - Inches(1.9),
                [[(body, FS['bbody'], GREY, False, SANS)]], line_spacing=1.35)


def compare(s, left, right, y, h, left_bar=None, right_bar=None):
    """Two-column compare block (template ⑦): two equal 5.965 in columns.

    left / right = (header, [line, line, ...]). Each column is a 5.965 in block at
    x=0.60 / 6.765 with a 0.55 in top color band (left neutral/SEV_MD, right ACCENT
    by default — recolor per semantics) carrying a white H2 header, and the lines
    below rendered as bullets inside the block. `h` is the block height.
    Use it for before/after, A vs B, problem/fix — anything that reads as two sides.
    """
    left_bar = left_bar or SEV_MD            # resolve at CALL time so set_accent() wins
    right_bar = right_bar or ACCENT
    if y + h > Inches(6.95):                  # overflow guard (parity with table())
        sys.stderr.write(
            "deck_kit.compare: columns run past the safe area (bottom=%.2fin > 6.95in); "
            "lower h or shorten the lines.\n" % ((y + h) / 914400.0))
    blocks = [(Inches(0.60), left, left_bar), (Inches(6.765), right, right_bar)]
    bw = Inches(5.965)
    band_h = Inches(0.55)
    for x, (header, lines), bar in blocks:
        rect(s, x, y, bw, h, fill=TINT2, line_color=LINE, line_w=Pt(0.75))
        rect(s, x, y, bw, band_h, fill=bar)                # top color band
        txt(s, x + Inches(0.24), y, bw - Inches(0.48), band_h,
            [[(header, FS['h2'], WHITE, True, SANS)]],
            anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.0)
        bullets(s, x + Inches(0.24), y + band_h + Inches(0.20),
                bw - Inches(0.48), h - band_h - Inches(0.36),
                [(ln, "") for ln in lines], gap=8, lh=1.35)


def table(s, l, t, rows, col_w, header_fill=None, sev_col=None, quote_col=None,
          fs_head=None, fs_body=None, row_h=Inches(0.40), head_h=Inches(0.42),
          aligns=None, fills=(WHITE, TINT2), sev_map=None):
    """Hand-drawn table (rects + text, not a pptx table — far more control).

    rows[0] is the header (accent fill, white bold). Body rows alternate fill.
    - Multi-line cells: put "\\n" in a cell; each line becomes its own paragraph,
      vertically centered.
    - sev_col: that column is colored by SEV_* (high=SEV_HI, mid=SEV_MD, low=SEV_LO)
      and bolded. To keep the mapping reliable, pass a CONTROLLED VOCABULARY via
      `sev_map` ({cell_text: 'hi'|'mid'|'lo'}); when given it is authoritative. With
      no sev_map, the substring fallback matches 高/High → hi, 中/Mid → mid, 低/Low →
      lo. A cell that matches NEITHER prints a stderr warning and falls to SEV_MD
      (mid), never SEV_LO — silently painting an unmatched (possibly high-severity)
      cell the safest color is a WCAG hazard, so fail loud + mid, not quiet + low.
    - quote_col: that column renders in ACCENT + SERIF for a testimonial feel.
    - Overflow guard: if the table's bottom edge passes the content safe area
      (y > 6.95 in) a stderr warning fires (reduce rows / row_h / split the page).
    Returns the y after the last row.
    """
    header_fill = header_fill or ACCENT
    fs_head = fs_head or FS['th']
    fs_body = fs_body or FS['td']
    ncol = len(col_w)
    aligns = aligns or [PP_ALIGN.LEFT] * ncol
    # Overflow guard (A5): warn (don't crash) if the table runs past the safe area.
    y_end = t + head_h + len(rows[1:]) * row_h
    if y_end > Inches(6.95):
        sys.stderr.write(
            "deck_kit.table: table overflows safe area (y_end=%.2fin > 6.95in); "
            "reduce rows / lower row_h / split across pages.\n" % (y_end / 914400.0))
    y = t
    x = l
    for j in range(ncol):
        rect(s, x, y, col_w[j], head_h, fill=header_fill)
        txt(s, x + Inches(0.10), y, col_w[j] - Inches(0.20), head_h,
            [[(rows[0][j], fs_head, WHITE, True, SANS)]],
            align=aligns[j], anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.0)
        x += col_w[j]
    y += head_h
    for i, row in enumerate(rows[1:]):
        x = l
        fill = fills[i % 2]
        for j in range(ncol):
            rect(s, x, y, col_w[j], row_h, fill=fill, line_color=LINE, line_w=Pt(0.5))
            color = INK
            bold = (j == 0)
            fnt = SANS
            if sev_col is not None and j == sev_col:
                v = row[j]
                tier = None
                if sev_map is not None:
                    tier = sev_map.get(v)            # controlled vocabulary wins
                if tier is None:
                    # Substring fallback on the conventional label words.
                    if "高" in v or "High" in v:
                        tier = "hi"
                    elif "中" in v or "Mid" in v:
                        tier = "mid"
                    elif "低" in v or "Low" in v:
                        tier = "lo"
                if tier is None:
                    # Unmatched: warn and fall to MID (never the safest LO color).
                    sys.stderr.write(
                        "deck_kit.table: severity cell %r matched no tier "
                        "(use a controlled vocabulary or pass sev_map); "
                        "defaulting to MID.\n" % v)
                    tier = "mid"
                color = {"hi": SEV_HI, "mid": SEV_MD, "lo": SEV_LO}[tier]
                bold = True
            elif quote_col is not None and j == quote_col:
                color = ACCENT
                fnt = SERIF
            cps = [[(ln, fs_body, color, bold, fnt)] for ln in row[j].split("\n")]
            txt(s, x + Inches(0.10), y, col_w[j] - Inches(0.20), row_h, cps,
                align=aligns[j], anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.05)
            x += col_w[j]
        y += row_h
    return y


def diag_bar(s, text, y=Inches(6.05), label="诊断"):
    """Bottom-of-page diagnostic strip (tinted). Use ONLY on diagnosis pages, never
    on neutral introduction pages (so you don't critique before you've introduced).
    """
    rect(s, ML, y, CONTENT_W, Inches(0.78), fill=TINT, line_color=LINE, line_w=Pt(0.75))
    txt(s, Inches(0.82), y + Inches(0.12), Inches(11.7), Inches(0.6),
        [[(label + "　", FS['bbody'], ACCENT, True, SANS),
          (text, FS['bbody'], GREY, False, SANS)]],
        line_spacing=1.25, anchor=MSO_ANCHOR.MIDDLE)


def chip(s, x, y, text, fill=TINT, txtcol=None, w=Inches(1.2), h=Inches(0.34)):
    """Small labeled chip (category / status tag)."""
    txtcol = txtcol or ACCENT
    rect(s, x, y, w, h, fill=fill, line_color=LINE, line_w=Pt(0.5))
    txt(s, x, y, w, h, [[(text, FS['foot'], txtcol, True, SANS)]],
        align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)


# ======================================================================
# 10. SPECIAL PAGES (cover / divider / ending) — all white-background
# ======================================================================
def cover(prs, blank, title, subtitle, kicker, tagline, roles, meta):
    """Cover page (white background, no big color block).

    title    : the deck's headline (large serif)
    subtitle : one line under it
    kicker   : tiny accent label at the very top
    tagline  : a smaller grey qualifier line
    roles    : list of (name, role) for the division-of-work cards — THE ONLY place
               names appear in the whole deck. Pass [] to omit.
    meta      : footer-ish meta line (course / institution / date)
    Cover/divider/ending pages carry NO footer (they keep their ceremonial breathing room).
    """
    s = prs.slides.add_slide(blank)
    bg(s, PAPER)
    txt(s, Inches(0.90), Inches(0.86), Inches(11.5), Inches(0.34),
        [[(kicker, FS['cover_kick'], ACCENT, True, SANS)]])
    hline(s, Inches(0.92), Inches(1.28), Inches(0.62), color=ACCENT, weight=Pt(2.6))
    txt(s, Inches(0.88), Inches(1.55), Inches(11.6), Inches(1.35),
        [[(title, FS['cover_title'], INK, True, SERIF)]], line_spacing=1.0)
    txt(s, Inches(0.92), Inches(2.95), Inches(11.6), Inches(0.5),
        [[(subtitle, FS['cover_sub'], GREY, False, SANS)]])
    if tagline:
        txt(s, Inches(0.92), Inches(3.58), Inches(11.5), Inches(0.4),
            [[(tagline, FS['cover_kick'], GREY_L, False, SANS)]])
    if roles:
        cw = Inches(2.28)
        gap = Inches(0.075)
        x0 = Inches(0.92)
        cy = Inches(4.45)
        ch = Inches(1.05)
        for i, (n, r) in enumerate(roles):
            x = Emu(int(x0 + i * (cw + gap)))
            rect(s, x, cy, cw, ch, fill=TINT2, line_color=LINE, line_w=Pt(0.75))
            rect(s, x, cy, Inches(0.06), ch, fill=ACCENT)
            txt(s, x + Inches(0.18), cy + Inches(0.17), cw - Inches(0.3), Inches(0.4),
                [[(n, 16, INK, True, SANS)]])
            txt(s, x + Inches(0.18), cy + Inches(0.58), cw - Inches(0.3), Inches(0.4),
                [[(r, FS['cap'], GREY, False, SANS)]])
    hline(s, Inches(0.94), Inches(6.15), Inches(11.45), color=LINE, weight=Pt(0.75))
    if meta:
        txt(s, Inches(0.92), Inches(6.34), Inches(11.5), Inches(0.4),
            [[(meta, FS['kick'], GREY, False, SANS)]])
    return s


def divider(prs, blank, num, title, lead, ch, total):
    """Chapter-divider / "insight" page with a fixed top-right progress indicator.

    num   : chapter number (drawn huge in accent serif)
    title : chapter name
    lead  : one-sentence lead-in
    ch    : this chapter's index (1-based)
    total : total number of chapters (the progress bar has `total` segments)
    A divider before EVERY chapter, with "chapter X of N", lets the audience always
    locate their progress. White background, no footer.
    """
    s = prs.slides.add_slide(blank)
    bg(s, PAPER)
    txt(s, Inches(0.55), Inches(1.75), Inches(5.8), Inches(2.8),
        [[("%02d" % num, FS['div_num'], ACCENT, True, SERIF)]], line_spacing=1.0)
    txt(s, Inches(3.45), Inches(2.55), Inches(9.2), Inches(1.2),
        [[(title, FS['div_title'], INK, True, SERIF)]], line_spacing=1.1)
    hline(s, Inches(3.47), Inches(3.78), Inches(0.95), color=ACCENT, weight=Pt(2.6))
    txt(s, Inches(3.47), Inches(4.06), Inches(9.0), Inches(1.8),
        [[(lead, FS['div_lead'], GREY, False, SANS)]], line_spacing=1.45)
    txt(s, Inches(9.4), Inches(0.62), Inches(3.33), Inches(0.3),
        [[(CHAPTER_LABEL.format(i=ch, n=total), FS['div_prog'], GREY, False, SANS)]],
        align=PP_ALIGN.RIGHT)
    segw = Inches(0.40)
    seg_h = Inches(0.09)
    ggap = Inches(0.06)
    for i in range(total):
        # right-aligned packing to x = 12.733
        seg_x = Emu(int(Inches(12.733) - (total - i) * (segw + ggap) + ggap))
        rect(s, seg_x, Inches(0.98), segw, seg_h, fill=ACCENT if i < ch else LINE)
    return s


def ending(prs, blank, quote_lines, sub, sign):
    """Minimal closing page: one centered serif line (1-2 short rows) + a short
    centered accent rule + one grey sub-line + a signature line. White, no footer.
    Centering is allowed here ONLY because it's 1 headline + 1 short sub-line.
    """
    s = prs.slides.add_slide(blank)
    bg(s, PAPER)
    paras = [[(ln, FS['end_quote'], INK, True, SERIF)] for ln in quote_lines]
    txt(s, Inches(1.2), Inches(2.55), Inches(10.93), Inches(1.6), paras,
        align=PP_ALIGN.CENTER, line_spacing=1.25)
    hline(s, Inches(6.07), Inches(4.55), Inches(1.2), color=ACCENT, weight=Pt(2.6))
    if sub:
        txt(s, Inches(1.2), Inches(4.85), Inches(10.93), Inches(0.6),
            [[(sub, FS['end_sub'], GREY, False, SANS)]],
            align=PP_ALIGN.CENTER, line_spacing=1.35)
    if sign:
        txt(s, Inches(1.2), Inches(6.55), Inches(10.93), Inches(0.4),
            [[(sign, FS['cap'], GREY_L, False, SANS)]], align=PP_ALIGN.CENTER)
    return s
