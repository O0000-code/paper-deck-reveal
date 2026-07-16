# science_invariants — 科学不变量冻结层（跨所有世界观恒载 · 任何世界观 recipe 都不可 override）

> **这是世界观系统的地板。** 选了哪个世界观，变的只是**手艺美学（L1-craft：色/字/装饰/版式/signature/气质）**；下面这些**论文级科学规则（L1-science）跨所有世界观冻结**——它们决定一份汇报是「论文级」还是「漂亮但不严谨的 pitch」。
>
> **用法（渐进披露·恒载层）**：上手任何论文 deck 即载入本文件、全程不卸。它是**指针式**的——每条指向其权威定义处，不在此重写（避免副本漂移）。装配任一页时，agent 实际持有的 = {本文件 + 选中的 1 个世界观 recipe + 当前页 1 个复用档}。
>
> **判别准则**：移除它会让「论文级学术汇报」塌成「漂亮但不严谨」→ science（冻结）；只是「换一种美学气质、不伤科学诚实与可读性」→ craft（随世界观变，见各 `worldviews/<world>.md`）。
> ⚠ 注意：`design_spec §1` 审美偏好（红<5% / 淡粉焦点带 / 发丝边 / 无实心块）**绝大多数是世界观#0 的 craft，不是普适 science**——别误冻结，否则扼杀新世界观。

---

## A · 科学诚实（最高优先 · 含 render-QA P0 一票否决）
1. **真图必真 · 绝不自绘数据图**：屏上任何「像数据」的东西（曲线/散点/趋势/均值图）必来自论文真图 `<img>` 或真实数值表；版权受阻图→明确标注「示意」的占位/抽象替身/诚实流程图。→ `render_qa.md A.3a`（P0）、`creative_stance.md §2 L1`、`paper_correctness.md` Gate 5。**铁证：本 skill 就是被「agent 自绘假数据图、活过 5 轮」逼出来的；这条在「自由生成」的 C-craft 页最易破——故 render_qa 设了结构硬闸（见 `reuse_spectrum.md` C-craft 行 + `render_qa.md`），不靠 recipe 散文。**
2. **零造数据语义色**：论文图数据编码色（如 Grisanzio 金=正/蓝=中/绿=负）属论文、不可改、绝不复用世界 accent；重绘结果数据图必用论文语义色。→ `design_system.md §3`。**推论：世界观 accent 必须取暖/中性、远离论文真图的数据色（否则打架）。**
3. **统计排版**：拉丁单字母统计量斜体（仅 `<em>`）、希腊/缩写正体、数字正体、`tabular-nums`。→ `design_spec.md §3`、`paper_correctness.md` Gate 1。**字体随世界观变、但「斜体/tabular 规则」不变**（各 recipe 的 type-scale 必含科学内容 token：`stat-figure`/`stat-symbol-italic`/`table-cell-num`/`fig-caption`/`source-line`，其存在冻结、取值随世界）。
4. **内容归因 + APA 引用 + DOI 核验 + 作者 bio 多源核实**。→ `paper_correctness.md` Gate 2/3/4、`paper_decomposition.md §6.3`。

## B · 学术信息架构（论文汇报的骨架 · 与美学无关 · 跨世界共享结构）
5. **结果页三段式**：统计方法 → 统计结果(数据) → 结论(沉底)，统计量右对齐拎出。→ `design_spec.md §1E`。
6. **实验段信息架构**：研究问题 → 被试 → 实验设计(测量并入) → 结果；**不剧透**。→ `paper_decomposition.md §2`。
7. **被试漏斗完备**：招募 N → 剔除 M(标准/χ²) → 分析 N + 人口学字段尽量放全（剔除明细不得为美观挤走）。→ `design_spec.md`（`.e-funnel`）、`paper_decomposition.md §4.2`。
8. **变量按统计角色标注**：IV/DV/中介/操纵 分清。→ `design_spec.md §2 翻车7`。
9. **概念定义先行**：先「是什么」再「怎么测」，深度靠分页承载、不削减。→ `paper_decomposition.md §4.1`。

## C · 去 AI / 客观文案（横跨边界 · 本层是其所有者）
10. **标题与正文客观实证**：无营销腔/修辞问句/★星标/label:冒号罗列页/对称堆砌/元注释上屏。→ `paper_decomposition.md §7`、`design_spec.md §1F`。
11. **讲稿 notes 去 AI**：两条硬禁忌（「不是…而是」否定式排比 / label:colon 内联标题）配额=0。→ `speaker_notes_method.md §5`、`scripts/check_notes_voice.py`。
12. **关键构念首次出现标论文原始英文**（载荷构念，不过量；翻译歧义/定义页必标）。→ `paper_decomposition.md §7`。

## D · 交互保真（faithful · 跨世界观恒定 · 这是复用轴 C-faithful，与 C-craft 不同）
13. **被试第一人称、零旁白**；**任何态零结果泄漏**（无均值/系数/曲线/「你像 X 岁组」个体归类桥接）；真实刺激；删到不能再删；动画极简。→ `interactive_components.md §0`、`render_qa.md C`。

## E · 技术底座（离线放映工程 · 与美学解耦）
14. **内容安全 file→file**：敏感刺激/讲稿正文外置，agent 绝不直接键入。→ `interactive_components.md` I-4、`scripts/extract_stimuli.py`。
15. **零 CDN 离线 + 字体本地 woff2 内嵌**（中文走系统 CJK 不内嵌；**新世界观字体也必须本地化进 `assets/worldviews/fonts/`，绝不留 Google Fonts CDN**）。→ `design_system.md §4`。
16. **固定舞台 / 零溢出 / split-don't-shrink**：内容超档→拆页不缩字；逐页 `scrollHeight-clientHeight ≤ 2px`；**面板不重叠**（grid 面板可视觉相交而 scrollHeight 测不出，须包围盒检测）。→ `render_qa.md A / A.2`。
17. **双屏同步 + 焦点守卫 + 边界翻页工程**。→ `speaker_dual_screen.md`。

## F · 字号原则（值是 craft，原则是 science）
18. 固定小档位集（只从该世界 `--ts-*` 选、不造散值）+ 同角色同档 + 标题档不泄漏进正文 + 投影下限不下探（正文 ≈25px@720）。→ `design_system.md §2/§2A`。**具体 em 值随世界观可重定。**

## G · 工序纪律（流程级冻结）
19. 三道把关（设计评审有权打回 / render-QA / 正确性门）+ audit-then-execute + 信成片不信规划 + 改前备份 + 三层分离编辑 + **内容先于形式（选世界观后仍先逐页 MD 再套 HTML）**。→ `pipeline.md`。

---
**色彩科学底线（窄·关键）**：跨世界冻结的不是「红<5%」，而是「**数据语义色冻结（A2）+ 配色绝不损害统计可读性与数据诚实**」。新世界观可用更 committed 的色，只要守此底线 + 去饱和高级感方法论（要点内联：白/近白+无彩灰阶作地基〔约 90% 面积〕，色彩只作点睛不作地基；前景信号用略含饱和的大地色系，底/填充只用超低彩度 tint；整体低饱和、高对比、留白当材料——取 sage 不取 emerald、取 oxblood 不取正红）。
