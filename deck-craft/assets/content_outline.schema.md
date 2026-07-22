# Content Outline Schema

The minimal data structure for a deck's content outline — the per-page spec the
build script reads. Write your outline in this shape so the build is mechanical:
every page knows its type, title, kicker, points, and image theme. Give image
**theme words**, not file names — the image-audit pass (`references/image_audit.md`)
resolves the actual file and corrected caption.

## Page-sequence overview (write this first)

A flat table of every page, so the chapter rhythm is visible before any copy:

| # | Chapter | Page title | Type |
|---|---|---|---|
| 01 | — | (deck title) | cover |
| 02 | Ch.1 | (chapter 1 name) | divider |
| 03 | Ch.1 | (page title) | bullets |
| 04 | Ch.1 | (page title) | table |
| ... | ... | ... | ... |
| NN | Ch.k | (closing line) | ending |

`type` is one of the eight layout templates (see `references/design_system.md` §5):
`cover` · `divider` · `bullets` (left text + right callout/image) · `cards` ·
`gallery2` / `gallery3` / `gallery4` · `table` · `compare` (two-column) · `ending`.

## Per-page entry

For each page give these fields. Example (a bullets-and-image content page):

```
- page: 11
  chapter: 3
  type: bullets
  kicker: "走进现场 · 空间导引"      # a theme tag — NEVER a person's name
  title: "空间导引与标识系统"
  subt: "进门第一程——它如何引导你走"   # optional small sub-title
  points:                            # (head, body) pairs; both stay >= 16 pt
    - ["入口动线意图", "地面标识‘仅入口·不可出’，单向引导。"]
    - ["彩色编码导览", "导览图以色彩区分展厅，识别而非回忆。"]
    - ["决策点指引", "线路指引牌设于转角与分叉路口。"]
  images:                            # THEME WORDS, not file names
    - "入口地面指引贴"
    - "彩色分区导览图"
    - "疏散示意图"
  discipline: "neutral-intro: design intent + highlights only; problems go to the diagnosis chapter"
```

A divider entry is lighter:

```
- page: 10
  chapter: 3
  type: divider
  num: 3
  total: 6
  title: "走进现场：我们看到了什么"
  lead: "评判之前，先把它看清楚——它如何被设计、有什么、好在哪。"
```

A table entry carries the rows inline:

```
- page: 23
  chapter: 4
  type: table
  kicker: "体验诊断 · 整合图谱"
  title: "整合诊断：维度 × 问题 × 严重度"
  header: ["维度", "核心问题（证据）", "违反原则", "严重度"]
  rows:
    - ["导引", "标识显著性低、被遮挡未感知", "SEEV·非注意盲视", "高"]
    - ["信息", "展板密度高、无层级", "认知负荷·WCAG", "高"]
  sev_col: 3                          # which column gets severity coloring
  footnote: "严重度 = 影响面 × 可感知 × 预期落差。"
```

## Notes

- Body points are slide-style: short phrases, not paragraphs. Reserve running prose
  for neutral-intro narration.
- `images` are theme words; the image-audit manifest maps each to a verified file
  and a corrected caption. Never put raw file numbers here.
- `discipline` notes on neutral-intro pages keep critique out (findings-first).
- The outline maps 1:1 onto `deck_kit` helper calls — see `scripts/example_build.py`
  for how each page type is rendered.
