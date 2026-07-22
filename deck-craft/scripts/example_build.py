# -*- coding: utf-8 -*-
"""
example_build.py — a minimal (~6-page) worked example of building a deck with
deck_kit. Run it to get a working .pptx, then render it (render_qa.py) to see the
design system on screen. Use it as a skeleton: replace the EXAMPLE content below
with your own, keep the structure.

    python3 example_build.py            # writes ./example_deck.pptx

The point of this file is to show the PATTERN: drive every page from data /
helper calls, not from hand-placed boxes. Cover -> chapter divider -> a bullets
page -> a gallery page -> a table page -> ending. Your real deck just has more
content pages and more chapters; the mechanics are identical.

EVERYTHING marked  # <-- REPLACE  is placeholder content. None of it is real.
"""
import os
import deck_kit as dk
from pptx.enum.text import PP_ALIGN

# --- 0. set your single accent color (quiet luxury: keep it desaturated) -------
dk.set_accent("#8A1C1C")            # <-- REPLACE with your brand accent hex
dk.FOOTER_TEXT = "Example Deck · deck-craft demo"   # <-- REPLACE (or "" for none)

OUT = os.path.join(os.path.dirname(__file__), "example_deck.pptx")
TOTAL_CHAPTERS = 2                   # <-- REPLACE with your chapter count

prs, BLANK = dk.new_deck()
pg = dk.PageCounter()

# --- 1. COVER (the ONLY page with people's names) ------------------------------
dk.cover(
    prs, BLANK,
    title="演示文稿标题",                    # <-- REPLACE
    subtitle="副标题：一行说明这份汇报是什么",   # <-- REPLACE
    kicker="课程 · 主题领域",                # <-- REPLACE
    tagline="一句话定位这份研究 / 报告的方法或立场",  # <-- REPLACE
    roles=[("成员甲", "分工一"), ("成员乙", "分工二"),
           ("成员丙", "分工三")],          # <-- REPLACE (or [] to omit the cards)
    meta="授课教师 · 单位 · 2026 年",        # <-- REPLACE
)

# --- 2. CHAPTER 1 DIVIDER ------------------------------------------------------
dk.divider(prs, BLANK, num=1,
           title="第一章标题",              # <-- REPLACE
           lead="这一章先交代背景与目标——为什么做、用什么标准。",  # <-- REPLACE
           ch=1, total=TOTAL_CHAPTERS)

# --- 3. A BULLETS + CALLOUT PAGE ----------------------------------------------
s = dk.new(prs, BLANK, pg.next(),
           kicker="研究背景 · 缘起",         # <-- REPLACE (a theme tag, never a name)
           title="为什么要做这件事")          # <-- REPLACE
dk.bullets(s, dk.ML, dk.CONTENT_TOP, dk.Inches(7.4), dk.Inches(4.7), [
    ("要点一标题", "要点一的说明文字，保持在投影可读的字号上。"),   # <-- REPLACE
    ("要点二标题", "要点二的说明文字。"),
    ("要点三标题", "要点三的说明文字。"),
    ("本研究立场", "先理解，再诊断，最后提改进。"),
], gap=12, lh=1.3)
dk.callout(s, dk.Inches(8.25), dk.CONTENT_TOP, dk.Inches(4.48), dk.Inches(2.6),
           "一个要强调的侧栏",              # <-- REPLACE
           [[("侧栏正文：放一句最值得被记住的话。",
              dk.FS['bbody'], dk.GREY, False, dk.SANS)]])

# --- 4. A GALLERY PAGE (images degrade gracefully if files are missing) --------
s = dk.new(prs, BLANK, pg.next(),
           kicker="走进现场 · 概览",          # <-- REPLACE
           title="先客观地看一遍（findings-first）")  # <-- REPLACE
dk.subt(s, "中性导览：有什么、怎么设计的、哪里好——问题留到诊断章再讲")
dk.gallery(s, [
    # (path, caption) — point these at real, image-audited files (see image_audit.md)
    ("/path/to/your/image_a.jpeg", "图注一（看图核验后写，勿信文件名/原图注）"),  # <-- REPLACE
    ("/path/to/your/image_b.jpeg", "图注二"),   # <-- REPLACE
    ("/path/to/your/image_c.jpeg", "图注三"),   # <-- REPLACE
], y=dk.Inches(2.4), bh=dk.Inches(3.4), n=3)

# --- 5. A TABLE PAGE (with a severity column) ----------------------------------
s = dk.new(prs, BLANK, pg.next(),
           kicker="体验诊断 · 整合图谱",      # <-- REPLACE
           title="把发现收敛成一张表")         # <-- REPLACE
dk.table(s, dk.ML, dk.Inches(1.78), [
    ["维度", "核心问题（证据）", "严重度"],                       # <-- REPLACE header
    ["维度一", "一句话描述问题与其证据来源", "高"],                 # <-- REPLACE rows
    ["维度二", "另一个问题的描述", "中"],
    ["维度三", "第三个问题的描述", "低"],
], col_w=[dk.Inches(2.6), dk.Inches(8.6), dk.Inches(0.93)],
    sev_col=2, row_h=dk.Inches(0.62),
    aligns=[PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.CENTER])
dk.txt(s, dk.ML, dk.Inches(6.3), dk.CONTENT_W, dk.Inches(0.4),
       [[("严重度 = 影响面 × 可感知 × 预期落差；高严重度优先处理。",
          dk.FS['meta'], dk.GREY_L, False, dk.SANS)]])

# --- 6. CHAPTER 2 DIVIDER ------------------------------------------------------
dk.divider(prs, BLANK, num=2,
           title="第二章标题",              # <-- REPLACE
           lead="这一章把发现收敛成结构——几个并列要点，再做一次对比。",  # <-- REPLACE
           ch=2, total=TOTAL_CHAPTERS)

# --- 7. A CARDS PAGE (a row of numbered cards — the "N 因素" layout) ------------
s = dk.new(prs, BLANK, pg.next(),
           kicker="核心要素 · 拆解",          # <-- REPLACE
           title="把它拆成几个并列的因素")      # <-- REPLACE
dk.cards(s, [
    ("01", "因素一", "一句话说明这个因素是什么、为什么重要。"),   # <-- REPLACE
    ("02", "因素二", "第二个因素的说明文字。"),
    ("03", "因素三", "第三个因素的说明文字。"),
], y=dk.Inches(2.0), ch=dk.Inches(3.7), n=3)

# --- 8. A COMPARE PAGE (two-column before/after or A vs B) ----------------------
s = dk.new(prs, BLANK, pg.next(),
           kicker="改进对照 · 前后",          # <-- REPLACE
           title="现状与改进，并排来看")        # <-- REPLACE
dk.compare(s,
           left=("现状", [                    # <-- REPLACE (header, [lines])
               "问题一：一句话描述当前的不足。",
               "问题二：另一处可改进的地方。",
               "问题三：第三处。",
           ]),
           right=("改进后", [                  # <-- REPLACE
               "对策一：对应问题一的改法。",
               "对策二：对应问题二的改法。",
               "对策三：对应问题三的改法。",
           ]),
           y=dk.Inches(2.0), h=dk.Inches(4.0))

# --- 9. ENDING (minimal, white, one line) --------------------------------------
dk.ending(prs, BLANK,
          quote_lines=["底子很好，", "缺的只是这些细节。"],   # <-- REPLACE (1-2 short lines)
          sub="一句收束的副句，承接整份报告的态度。",          # <-- REPLACE
          sign="课程 · 项目名 | 2026 年")                  # <-- REPLACE

prs.save(OUT)
print("SAVED:", OUT, "| slides:", len(prs.slides._sldIdLst))

# ===============================================================================
# SCALING UP: from this 6-page demo to a real multi-chapter deck
# ===============================================================================
# The demo above hand-writes each page so you can see every helper. A real report
# has many chapters, each with several pages — so drive it from an OUTLINE (the
# data) and a dispatch loop, not hand-placed calls. The pattern (pseudo-code, the
# mechanics are identical to what runs above):
#
#   OUTLINE = [
#     {"title": "背景与目标", "lead": "为什么做、用什么标准。", "pages": [
#         {"type": "bullets", "kicker": "...", "title": "...", "items": [...]},
#         {"type": "gallery", "kicker": "...", "title": "...", "images": [...]},
#     ]},
#     {"title": "发现与对照", "lead": "把发现收敛成结构。", "pages": [
#         {"type": "cards",   "kicker": "...", "title": "...", "cards": [...]},
#         {"type": "table",   "kicker": "...", "title": "...", "rows": [...]},
#         {"type": "compare", "kicker": "...", "title": "...",
#          "left": (...), "right": (...)},
#     ]},
#   ]
#
#   for ci, chapter in enumerate(OUTLINE, start=1):
#       dk.divider(prs, BLANK, num=ci, title=chapter["title"],
#                  lead=chapter["lead"], ch=ci, total=len(OUTLINE))
#       for page in chapter["pages"]:
#           s = dk.new(prs, BLANK, pg.next(), page["kicker"], page["title"])
#           t = page["type"]
#           if t == "bullets":
#               dk.bullets(s, dk.ML, dk.CONTENT_TOP, dk.Inches(11.5),
#                          dk.Inches(4.7), page["items"])
#           elif t == "cards":
#               dk.cards(s, page["cards"], y=dk.Inches(2.0),
#                        ch=dk.Inches(3.7), n=len(page["cards"]))
#           elif t == "compare":
#               dk.compare(s, page["left"], page["right"],
#                          y=dk.Inches(2.0), h=dk.Inches(4.0))
#           elif t == "gallery":
#               dk.gallery(s, page["images"], y=dk.Inches(2.4),
#                          bh=dk.Inches(3.4), n=len(page["images"]))
#           elif t == "table":
#               dk.table(s, dk.ML, dk.Inches(1.78), page["rows"],
#                        col_w=page["col_w"], sev_col=page.get("sev_col"))
#           # ... extend with your own page types as needed
#
# That single divider-then-dispatch loop is the whole jump from "6-page demo" to
# "real multi-chapter report". `TOTAL_CHAPTERS` above becomes `len(OUTLINE)`.
