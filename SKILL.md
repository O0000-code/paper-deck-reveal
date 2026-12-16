---
name: paper-deck-reveal
description: 把一篇学术论文（尤其实证心理学）做成可放映、投影就绪的 reveal.js HTML 汇报成片，含可内嵌幻灯片的「分步交互式实验演示」、去 AI 味演讲者备注、演讲者双屏，全程离线零 CDN。当用户要把论文/文献做成组会汇报、读书会、文献精读、journal club 的幻灯/deck/演示，说「把这篇论文做成 HTML 汇报」「做个能放映的 deck」「复刻实验流程给观众看」「写这篇汇报的演讲稿」，或英文说 "present this paper as a deck / slides for journal club / turn this paper into an interactive presentation" 时都触发，即便只说「帮我汇报这篇论文」。判别：要内嵌活交互、离线 HTML 放映、论文级排版→本 skill；要内容密集的 .pptx 报告成片→deck-craft（同仓 pptx 轨姊妹 skill）；轻量或单文件 .pptx→pptx。不适用：单图表、营销/商业 deck。
license: Apache-2.0. LICENSE.txt has complete terms
metadata:
  version: 1.9.8
  compatibility: Requires Node.js 18+ with Playwright (render QA) and Python 3.10+ with Pillow (figure tooling). Built for Claude Code; runs on any agent that loads SKILL.md.
---

# paper-deck-reveal

**运行要求**：Node.js 18+ 与 Playwright（render-QA），Python 3.10+ 与 Pillow（图像工具）。面向 Claude Code 构建；其他能加载 `SKILL.md` 的 agent 可按语义等价方式执行。

把一篇学术论文做成**可汇报的 reveal.js HTML 成片**：论证账本（论文宣称了什么、证据撑到哪）→ 逐页 Markdown 文字稿（每页同时写屏上、口述、备查三块）→ 用黑白灰组件系统（shadcn / Geist 风格）装配成离线 HTML deck → 在实验页**内嵌活交互**（复刻被试流程，或让听众亲做任务）→ 口述与备查装进演讲者视图 → 支持演讲者双屏。

文中案例 A、B 是多实验中介研究和单研究反转的自检例子。C、D 用于讨论提词方式，E 用于检查归因和推断，F、G 用于讨论多步组件和多研究汇报。案例编号仅用于串联例子。演示与图表请直接看随包的 `assets/motion_gallery/index.html`，示例数据均为虚构。

> 阅读约定：行文中的 D-N / critic #N / Stage X 为构建期决策与评审记录的编号，保留作证据追溯标记（记录本身未随发布）；SubAgent / run_in_background 等编排术语来自 Claude Code 工作流，在其他 agent 环境取其语义等价物（后台任务 / 委派子任务）。

## 这份成片给谁用（先于一切）

**汇报人和听众。** 汇报人应能理解每一页、照着备注讲出来。听众默认是没读过这篇论文的同行，重点讲本研究特有的做法与理由。跨学科或课堂场合按听众调整。核验和制作过程另存，不占用投影画面。

**开工先做三件事**：
1. 有本地 `references/presenter_profile.md` 时先读它。没有时参照 `assets/presenter_profile_template.md`，确认对内容的熟悉程度、备注形式和时段。询问是否已有笔记、高亮或讨论材料。有则优先采用获认可的结构和说法，暂缺时先做样张，之后再微调。填写过的个人档案只保留在本地。
2. 按体裁查看 `assets/md_templates/` 里的逐页模板。用 `assets/notes_script_template.md` 校准口述，打开 `assets/motion_gallery/index.html` 看排版和切换。若汇报人另给样稿，再以其口吻和密度为准。
3. 读完论文、写逐页稿之前，先填**论证账本**（`references/claims_ledger.md`）：论文宣称了什么、没宣称什么；设计能支持到哪一步；操纵之外还有什么一起变；引言每个前提背后那项研究实际测了什么；每份关联材料回答听众哪一问、进哪一页；**术语与口径表**（每个词一个意思、每个数一个口径）。主句只说账本里「能支持」的话。

**每句话只有三个去向**，写之前先判：
- **屏上**：听众跟上主线需要它。
- **备查**（备注里不朗读的那块）：被追问才用得上的细节、限定、数字。
- **核验记录**（工作目录里的文件）：只有制作者需要的东西——依据哪个版本、查了哪些来源、哪里与原文对不上、哪里没核实到。

版本说明、口径说明、来源页码、「原文未报告」、汇报人的评价，都不属于屏上。`scripts/visible_text_lint.py` 查这一条。论文之外、但确实要上屏的内容（自制分析、外部参照、按公开数据算的数、汇报人为讲清楚做的梳理），在小标题或图注末尾挂来历标签 `.ui-prov`（`paper_decomposition.md` §7.2）：它标的是来历，不是评价。案例 F 组会上，没标来历的自制模拟和外部参照都被听众当成了论文的结果。

## 动手前先切换到「创作态」（最高总开关 · 详见 `references/creative_stance.md`）

你不是"把论文转成不会崩的 HTML 的构建者"，你是**为这篇论文创作一场值得被认真观看的汇报的设计师**——成功标准是「无可挑剔」，不是「稳定运行」，「能用了」是失败态。这里的无可挑剔指版面与手艺；内容的标准是上一节那两个使用者，不是「挑不出错」。harness 默认把你拉向"执行态"（遇不确定就退回样例→抄上一篇、堆元素、不敢凭品味判断），**对设计是致命的**。动手任何排版前，先读 `references/creative_stance.md` 把自己切到创作态，并记住分寸：

> **在构图上像艺术家一样大胆，在手艺上像工匠一样一丝不苟。**

三件事落地（细节在 creative_stance）：① **三层架构**——L1 手艺（色/字/间距/**绝不发明数据**）铁板一块、L2 构图（archetype 菜单 + 每 deck 一个 signature 旋钮）大胆求变、L3 让形式追随**这篇**论文的特性（**因论文不同而形式不同**＝成功标准，不是复制上一场）；② **派任何构建 SubAgent，其提示词第一句即 creative_stance §1.2 的「激活咒语」**；③ 收尾走**三遍自检**（字号 / 溢出换行 / 对齐光学居中）。

**形式从内容的形状推出来，不从手上的组件出发**（`references/visual_thinking.md`，1.9.0 的核心）：每页在逐页稿里先写一行视觉规格——带走的一句｜内容形状｜形式｜推进（几步、什么变、什么不动）｜对照页。写不出某一格就先别排这页。按内容形状在 `assets/motion_gallery/README.md` 中查找对照页。

## 不可违反的 4 条硬约束（宪法级，最先满足）

1. **内容安全 file→file**：敏感刺激/用户讲稿正文经脚本抽为外置数据文件，HTML 只引用全局变量，**你（及任何子 Agent）绝不直接键入**敏感正文。用 `scripts/extract_stimuli.py` / `scripts/replace_notes_from_md.py`。
2. **零 CDN 离线**：reveal.js 与字体**已内置在 `assets/reveal/` 与 `assets/fonts/`**——装配时 copy 进 deck，绝不引外链；`file://` 双击可放映、0 网络请求。
3. **字体 woff2 本地内嵌**：只用 Geist + Geist Mono（`assets/fonts/`，OFL）；中文走系统 PingFang，**不内嵌**任何设计型中文字体。
4. **交付前论文级正确性门**（不可省）：统计斜体 + APA 引用 + 内容归因核实 + 图表审计 + 引用 DOI 核验。见 `references/paper_correctness.md`。门查出的问题改在内容上；核验的过程与结论写进核验记录，不写到屏上。

**工序纪律（同等重要）**：改成片前先 `.before-{change}.html` 备份（可一键回滚）；单文件 deck 的**可见层 / `<aside>` notes 层 / iframe 交互层三者分离编辑**，改一层不碰另一层——这是 audit-then-execute 能在单文件 deck 上安全成立的前提。

**维护与隐私**：本地部署和公开仓库可以有不同的素材与依赖。只逐项合并可复用的改进，不要用公开副本覆盖私人配置。不要提交已填写的档案、未公开样稿、会话、截图或本机路径。优先用能复现问题的测试保护通用规则。

## 工作流（内容先于形式；完整依赖图见 `references/pipeline.md`）

```
论文 →[读档案与样张 · 判结构]→ 论证账本 + 关联材料登记 →[判特性]→ 逐页 MD（每页：屏上 / 口述 / 备查）
   → 样张先行：挑四到六页（每种页型一页）装配出来给汇报人看，方向对了再铺全片
   → 装配 HTML 成片（section_templates 骨架 + inline_icons）├ 交互页 → faithful 组件（零结果）
                    └ render-QA #1 · visible_text_lint
   → 时间表（预算由口述字数 ÷ 语速得出）→ 备注装入 notes → notes_budget_check → render-QA #2
   → 五道把关（照着讲一遍 + 问答演练 / 同行审读 / 设计评审 / render-QA / 正确性门）→ 离线投影就绪成片
   → 汇报后：现场转写 → talk_retro.py → 读数写回汇报人档案
```

**输入判别**：默认入口是论文全文；若用户已有**逐页 MD 文字稿或现成非论文材料**，走 `pipeline.md §0.5` 直接装配入口——跳过判结构与拆解，从页型清单＋装配起步，备注/render-QA/五道把关照常，正确性门按输入性质裁剪。

**★ 五道把关**（详 `references/pipeline.md §3.5`）：① **照着讲一遍**（汇报人看得懂、讲得出吗——首选汇报人本人逐页过；他不在场时，你照他的口吻把每页讲一遍。再按这群听众的口径演练一次被打断的提问，看提词区接不接得住：`peer_review_checklist.md`「问答演练」。案例 F 的同行审读预测了三个最难的问题，组会上一个都没出现；被问住的是测量、被引研究怎么做和内容来历）② **同行审读**（推理站不站得住、听众必问的备好没有、手上的材料用上没有、哪段在给同行上课——不共享制作对话的懂行读者，可由独立读者完成，`references/peer_review_checklist.md`）③ **设计评审**（"美 / 贴合"，**有权打回重做**）④ **render-QA**（"崩 / 溢出 / 遮挡 / 断链"）⑤ **正确性门**（"统计 / 引用 / 推断强度 / 真图"）。第一道回答「能不能拿去讲」，第二道回答「懂行的人听了会不会挑出硬伤、问住汇报人」。**把关提出的意见，默认的处置是改写得更清楚或移进备查，不是往屏上加字**；要新增一个分步、一个交互、一页，先说出它为听众改进了什么，说不出就不加。

**分工**：主讲内容、论文判断与设计由主 Agent 负责。按所在环境和用户的授权安排核验与独立审读。记录审读意见和处置，再修改成片。没有独立读者时注明这一限制。

**先写逐页 Markdown 内容稿、再套 HTML**——这是被验证的工作流锁定，不是偏好。装配靠 `assets/section_templates.html` **复制填充**（reveal 本身就是 HTML，**不用 build 脚本**）。

## 上手前先和用户确认这几个参数（写死任一默认都会在别的论文上出错）

- **★ 判特性**：写一句话"**本篇核心张力 / 叙事骨架是什么**"（反转？多实验中介？综述对比？）——它决定整体形式与各页 archetype 的选择。**在论证账本之后写**：先写会把作者的说法直接变成全片主线，后来知道的限定只进得了备查（案例 E：「两组改善幅度一样」写进第一天的理解文件，屏上与口述一路照它说，21 处说过头）。详见 `references/creative_stance.md` §2(L3)/§4。
- **论文结构**：先判体裁（实证 / 理论建模 / 综述 / 方法工具 / 立场论证，见 `paper_decomposition.md §0.5`；实证是一等公民主场景）；实证再判多 Study（→逐实验四段式）还是单一研究（→降级模板）。体裁与结构共同决定走哪套 `md_templates`。
- **每个交互**：忠实还原被试当年看到/操作的**程序本身**（`mode:"faithful"`，纯被试第一人称、零结果、零旁白）。可让听众亲手做任务，但**仍不揭示任何结果**（结果在结果页）。"experiential 揭示结果作高潮"已废弃。务必读 `interactive_components.md` **§0 根本视角**。
- **口述从哪来、备注什么形态**：先看档案；没有记录就问。来源三种：他对着成片逐页口述（首选）、他自写整篇（首选）、你照他的口吻代拟。形态两种：完整口述 + 备查，或短提词；按他熟不熟选（`speaker_notes_method.md §0.1 / §6`）。
- **时段、提问余量、熟 / 不熟**：这场几分钟、留多少给插话（组会默认 15%）、哪些页汇报人已经吃透、哪些页不熟。这三样只有汇报人知道。用户给的密度数字（「每页 3–4 条」）是代理指标，先问它代理的约束是什么再编码，别守着条数丢了约束（案例 C 守了条数、每条仍 50–190 字）。
- **可选页要不要**：Take-away（可借鉴的研究做法）、汇报人的评述、与他选题的关联，都是他要才做的页。问一句；问不到就不做，并在交付说明里写明。
- **narration_style**：`objective-with-critical-nodes`（介绍他人成果，默认）/ `argument-driven`（论证自己的切口）/ `user-authored`。
- **听众**：默认同行研究者（见上）。听众不是同行（本科课堂、跨学科报告）时改这一项，解释深度随之调。
- **外观**：内页默认黑白灰，不用问。用户明确要机构色时才走 `references/accent_presets.md`，只改 `tokens.css` 三行 `--accent*`。首页与 Thank you 用 `section_templates.html` 的白底封面与结尾（`design_layers.md` §3）。
- **thesis_boundary**：是否需要在汇报里回避汇报人自己的研究方向（组会场景常需要）。

## 何时读哪个 reference（触发式路由）

| 当你要…… | 读 |
|---|---|
| **开工时了解汇报人、逐页文字与样例** | `assets/presenter_profile_template.md`、`assets/notes_script_template.md`、`assets/motion_gallery/README.md` |
| **动手任何设计前（切创作态、判本篇特性、L1/L2/L3 哪层可动、archetype 菜单 / signature、一次成型流程）** | **`references/creative_stance.md`（姿态与架构 authority — 先读它，再读 design_spec）** |
| **任何设计 / 版面 / 排版动作（组件选型、强调方式、版面判据、APA 屏上格式、自动检查、交付前清单）** | **`references/design_spec.md`（设计 authority；外观由 `assets/` 的 tokens / components / layouts / section_templates 决定，照骨架装配）** |
| **读完论文、写逐页稿之前：论文宣称什么、证据撑到哪、什么一起变、前提背后的研究测了什么、材料登记** | **`references/claims_ledger.md`**（空白表 `assets/claims_ledger_template.md`） |
| 全片写完、交付前：同行审读、问答演练（两份派 Codex 的简报都在这里） | `references/peer_review_checklist.md` |
| 不确定整体怎么走 / MD 怎么变成 `<section>` / 文件怎么放 / 验收落点 | `references/pipeline.md` |
| 拆论文、写逐页 MD、判结构、做作者页/元数据页 | `references/paper_decomposition.md` |
| 汇报人要一页 take-away（可选页：结构外亮点 / 结构内做法，绑定证据与迁移情形） | 先读 `references/paper_decomposition.md` §5.1，再读 `references/page_types_and_layout.md` 的 `final-answer` 行与 `references/pipeline.md` §2 |
| 定/改设计 token、配色、字体、投影字号（"为什么这样定"）；新增组件要找成熟组件的原值 | `references/design_system.md`；原值出处 `references/design_sources/` |
| 选页型、排某一页、判某页质量（逐页审核 rubric） | `references/page_types_and_layout.md` |
| 做交互、复刻实验流程、体验型交互、刺激 schema | `references/interactive_components.md` |
| 双屏不同步 / 焦点丢失 / 方向键串到预览页 | `references/speaker_dual_screen.md` |
| 写口述与备查、装进 speaker notes、填时间表、去 AI 味、汇报后复盘 | `references/speaker_notes_method.md`（§0.1 两种备注形态 先读） |
| 统计量斜体、APA 引用、内容核实、图表审计、拼图 | `references/paper_correctness.md` |
| 验收成片（render-QA 该查什么） | `references/render_qa.md` |
| **排任何一页之前：这页的形式怎么从内容推出来（原理、视觉规格一行、无先例时怎么推、见过的失败形态）** | **`references/visual_thinking.md`**；可运行示例 `assets/motion_gallery/index.html` |
| 页面要有状态（Tab、分步、高亮、滑块、数字滚动、图表）；调动效；演讲者视图卡 | `references/motion_runtime.md` |
| 画结构示意图（模型结构、设计、几种解释、拆解）：plotter 画法 | `references/explanatory_diagrams.md`（工具在 `vendor/plotter/`） |
| 换外观的某一层（字体、组件库的 token）；做首页与 Thank you | `references/design_layers.md` |
| 这篇是作者一条研究线上的一环；背景怎么写成问题链；统计讲到哪 | `references/paper_decomposition.md` §6.5、§5、§7（丁） |
| 换一套整体视觉世界观（非默认气质；**experimental**） | `references/worldviews/_index.md`（入口与时机在 `pipeline.md §1.5` 外观决策点） |
| 判某页主内容「复用还是生成」、定 craft 权重（两速系统） | `references/reuse_spectrum.md`（世界观子系统 · **experimental**） |
| 换肤/换世界观时守哪些科学底线（跨世界冻结不变量） | `references/science_invariants.md`（世界观子系统 · **experimental**；默认 #0 下这些底线由 design_spec / paper_correctness 直接承载） |
| 想看「同一套 skill 因论文不同而异形」的实证对照自测 | `references/self_test_two_papers.md` |
| 用户明确要机构色时（自报 hex 校验修正 / 预设 / 数据色冲突判定） | `references/accent_presets.md`（可跑工具：`scripts/accent_tools.py`） |

## 你复制进 deck 的 assets / 跑的 scripts

**assets/**（复制到 deck）：`tokens.css`(值的单一真源) · `theme.css`(底层：reveal 外壳与通用件) · `layouts.css`(页型版式) · `components.css`(组件与文字角色) · `gen-ui.css`(生成式组件：Tab、字段条、结论条、步骤、结构图状态) · `deck.css`(本篇专属，空壳，最后加载) · `motion.css`(整页推移翻页) · `deck_ui.js` + `spring.js`(运行时：与 fragment 绑定的 Tab / 分步 / 高亮 / 同步 / 数字滚动；弹簧) · `vendor/`(number-flow、shadcn 图表离线包、GSAP，可选) · `charts_src/`(图表源码与 `BUILD.md`，不复制进 deck) · `page_gsap.js`(首尾与分割页的跟随惯性，可选) · `deck_scaffold.html`(index.html 骨架：窗口身份、加载顺序、可选行) · `section_templates.html`(30 个页型骨架 + 7 个生成式组件骨架，每个带用途注释) · `fonts/`(Geist + Geist Mono) · `icons/`(lucide 子集) · `interactive_template/{faithful,faithful_choice}.html`+`speaker_sync.js`+`iframe_nav.js` · `reveal_focus_patch.js`(双屏焦点层) · `deck_notes_editor.js`(演讲者视图里直接改提词，⌘S 导出整片提词 md，格式与 `replace_notes_from_md.py --split h2` 一致) · `deck_edit_overlay.js`(页内批注 `e` / 直接编辑 `t`) · `reveal/`。
**写作用的模板（不复制进 deck）**：`md_templates/` · `claims_ledger_template.md`(论证账本) · `rechecks_template.md`(本篇已改过的判断，防复发) · `learning_notes_template.md`(给汇报人的私下学习笔记) · `notes_script_template.md` · `cue_sheet_template.md` · `time_plan_template.md` · `increment_points_template.md` · `presenter_profile_template.md`。

**scripts/**：装配 `inline_icons.py`(图标占位 → 内联 SVG) · `deck_pages.py`(按页名列 / 取 / 换 / 插 / 移 / 停放 / 放回，不删内容) · `extract_stimuli.py` · `acquire_stimuli.py` · `replace_notes_from_md.py` · `inject_edit_ids.py` · `stitch_panels.py` · `contact_sheet.py` · `export_pdf.mjs`(绝不用 `?print-pdf`) · `package_deck.sh`；**检查**（每个都在旧版本上验证过会变红）`render_qa.mjs`(溢出 / 遮挡 / 断链 / 交互 / 双屏) · `hue_scan.mjs`(无彩色) · `token_conformance.mjs`(字号与颜色只取 token，含内联 SVG 的有效字号) · `layout_audit.mjs`(游离横线 / 上挤下空 / 并排不齐 / 卡内空洞 / 盒内裁切 / 同排首行顶不齐 / 同列起点近似对齐 / 块间空洞) · `apa_lint.py` · `claim_lint.py`(不显著写成相等) · `cite_explained.py`(屏上引用在口述或备查里讲了内容；首选 `--deck` 直接读成片) · `stat_italic_lint.py` · `visible_text_lint.py`(屏上的制作痕迹；论文之外的内容没挂来历标签) · `screen_voice_lint.py`(屏上腔调：对比框架、口语问句当标签、口号碎片、文学化命名) · `css_collision.py`(本篇类名撞旧主题规则) · `term_lint.py`(按账本术语表扫「不用的叫法」) · `check_notes_voice.py` · `notes_budget_check.py` · `takeaway_contract_check.py` · `qa_notes_editor.mjs` · `template_check.py`(改了出厂样式或骨架后跑；改了检查脚本先跑 `tests/test_check_scripts.py`) · `accent_tools.py`；**汇报后** `talk_retro.py`。

## Gotchas（最高价值——每条都是返工挣来的，别重蹈）

- **一致性 > 创新（同类页必须同构）**：结构相同的页面（各实验的目的/设计/结果页）必须用**完全相同的形式**，别给每页换花样——论文重复度高，强行换形式＝制造不一致＝降质。只有内容确实不同（如某实验是全新范式）才允许形式分化，且仍落在同一套组件语言里。改一类页就**一改全改**该类所有平行页（同一组 CSS 类驱动），交付前横向扫同构。完整规则与 12 翻车点见 `references/design_spec.md`（设计 authority）。
- **外观由出厂文件决定，照骨架装配**：从 `section_templates.html` 复制页型骨架，只用组件类，文字样式不在页面里另写；本篇专属的版式写进 `deck.css`。新旧不混——换了组件风格还留着游离横线、封面分割线、分割页编号，汇报人一眼就挑出来（案例 E）。版面四判据：横线只在容器里、撑满正文区、并排顶底对齐、不放无用实体；标题与正文之间只靠间距（`design_spec.md` §5）。
- **强调不靠颜色**：一句话里的重点用字重；同组里「本篇 / 作者的假设」用深色边 + 写明含义的实心徽章，一组至多一个；一页要带走的话用提示块，一页至多一个；有 / 无用 ✓ 与 —。粉底加左竖条、浮起阴影都已退役。
- **页标题 = 结构标签，不是内容句**：子页写成面包屑「章名 › 页名」（「研究背景 › 理论预期」「结果 (a) › 核心结果」）；概括、结论、张力不进标题；Tab 名、卡片标题、表头同样用中性的学术名词短语，不用口语问句（「谁在用、用多少」）、比喻（「两把尺」）、文学化命名（「作者的两难」）。命名标杆在 `paper_decomposition.md §7 硬规则 5` 与 §7.1。封面的 **h1 是论文完整原题**——不截断、casing 照原文；期刊卷期不上封面。结尾页只显示 Thank you。
- **主句只说证据撑得住的话**（案例 E，79 处改动里 21 处）：不显著写「未检出显著差异」，不写「没有差别 / 两组相同」；贝叶斯证据、等效检验、未检出差异分开说；「变的只有 X」先回账本查什么一起变了；作者借一项研究说的前提，先核那项研究测了什么（「真诚」那句，被引研究没测真诚）。`claim_lint.py` 查措辞，其余靠账本与同行审读。
- **批评打在作者要回答的问题上**：作者没宣称的事（没先证明干预有效、没做 benchmark、统称不是验证过的构念）不当硬伤，放进「结论的边界」的「常见质疑与作者的回应」一栏并写理由。
- **研究问题停在构念层**：「人们认为倾诉对象是 AI 还是真人，会不会影响…」，不写「回复都由同一个 AI 实时生成时…」；实现方式放操纵页。
- **听众必问的提前备好**（案例 E 有 15 处没备；案例 F 组会上测量与被引研究的追问占一半）：自变量和结局一样讲透（原题、选项分布、谁作答，`paper_decomposition.md` §4）；屏上每项被引研究的对照组做了什么；每个上屏数字的含义（量尺、锚点、编码）、总题量、原文有校名就写校名、为什么是这个时长 / 这几个结局 / 这几种策略（没有依据就照实说查了什么）、「控制住了」控制到哪一步。清单在 `peer_review_checklist.md` 第 4 类。
- **手上的材料要用上**（案例 E 有 13 处没用）：前作、后续教程、附件、预注册开工时就要登记用途；前作讲清结果与对本篇的价值，不只列名字；操纵物是被构建出来的系统（提示词、刺激生成）且有公开材料时，上规格表与「开发过程与空白」两张条件页。
- **不替论文找补，统计讲到听懂结果为止**（案例 F：为证明一篇问卷研究「也很严谨」做的约 10 页——证据链、测量质量、模型设定、为什么不用普通模型——做出来又删掉）。「为什么值得听」答的是：它回答了什么问题、这个问题为什么只能这样设计、它在作者的研究线里是哪一环（`paper_decomposition.md` §5、§6.5）。
- **背景写成问题链，作者的研究线放在研究问题之后**：每项研究回答一个问题、留下下一个，最后落到本篇；作者自己的一串研究按「研究什么 → 怎么研究 → 结果 → 下一个问题」排，一条线递进，不在「AI 能 / 不能」之间来回跳（`paper_decomposition.md` §7（丁）、§6.5）。
- **讨论区默认：核心发现 → 研究讨论 → 结论的边界**。研究局限只在有实质内容时另加；不做「供讨论的问题」这类让老师们答题的页。
- **改对的说法会复发**：零知识读者、同行审读、汇报人纠正过的说法，登记进 `assets/rechecks_template.md` 的副本，每次改写后对一遍（案例 E：「两类理论预期正好相反」改对后又写回去）。
- **备注是给台上的汇报人用的（案例 C、D、F）**：装进 `<aside>` 的要么是完整口述加备注两段（时长、要点不进提词区，操作写成备注第一条；备注每页至多两问，问答速查放结尾页，完整备查只留在逐页稿），要么是几条短提词，按对内容熟不熟选；口述的讲法是每页先说回答什么问题，一句方法、一句结果、一句引出下一页，每个 Tab 一两句，不讲防御性的方法说明；他说的「讲稿」就是演讲者视图里这一份。首选他对着成片逐页口述、你只润色；代拟稿照档案里的口吻写。预算 = 口述字数 ÷ 语速（`speaker_notes_method.md §0.1 / §3 / §6 / §7`，`notes_budget_check.py` 把关）。
- **屏上文字另交一次**：改过屏上措辞或新写了整页，就把全片屏上文字抽成纯文字稿给零知识读者读一遍（案例 F 两轮分别列出 149、108 条），再跑 `screen_voice_lint.py`。作者自读查不出自己的腔调。
- **零知识读者读的是口述（听一遍能不能跟上），不是替屏上找「缺什么」**：他会报「这里缺效应量」「这句信息太多」，照单全收的结果是屏上长满限定语、口述被推向教科书。读者报的「缺」，默认去向是备查；该讲多深由同行审读判。
- **屏上的句子，汇报人得讲得出来**：表格先写结论、数字跟在后面；结论把比较的两头说全；小标题是一句判断；问句写全谁对谁；专业术语保留原名、标原文英文，修辞性说法才换成平常话；口述先观点、再一两句研究；调查数字回原始报告查样本与分母。改前改后的实例在 `paper_decomposition.md §7.1`。
- **汇报人的评述与 Take-away 是他要才做的页**，AI 不代写评价；「研究结论」只在它说了核心发现没说的东西时才加。
- **交互 = 还原被试当年真正用的程序本身**（`interactive_components.md` §0，最高原则）：判断每个元素只问「被试当年屏上看得到吗」。① 纯被试第一人称、零旁白；② 结果永不进程序（结果归结果页）；③ 说明、方法学、版权声明移到设计页或备注，开始屏只放被试看到的第一句话（量表分段标题可括注所测构念）；④ 时间线从第一屏走到结束屏，没公开的部分用少量注明的模拟题代表；⑤ 动画极简，选中只用深色边框。多段材料依次呈现时手写时间线，答案变化就地更新、不重建整屏（`render_qa.mjs` 会查）。
- **刺激/讲稿正文 file→file**，你绝不直接键入敏感正文（内容安全 + 单一真源）。
- **统计斜体只用 `<em>`**，按 token 判：拉丁单字母统计量斜体，希腊字母、缩写（ACME、AIC）、数字正体；别用整块 class 套斜体（会把数字也斜）。
- **占位符比原则更有约束力**：Skill 里凡是可直接照抄的形态（模板占位符、示例标题、Gotcha 一句话）效力都高于段落里的原则，两者冲突时被抄的赢。v1.2.0 五处可抄的主张式副题压过了唯一一处正确原则，一篇成片 20 余处标题被整批删掉；案例 E 里「不显著：两组模式相同」这句错示例同样被照抄。改规则先改占位符、示例与出厂文件，再改原则；发现两者打架，信原则、修模板。
- **信成片不信规划**：页数/页型数以**渲染后的成片**为准，不以任何文档声称为准。
- **离线只认真外链**：判据是 `src`/`href` 指向 `http(s)://` 的资源与运行期的网络请求（`render_qa.mjs`），别 `grep -i cdn`（脚手架注释里的「零 CDN」会误报）。
- **改成片前先 `.before-{change}.html` 备份**；单文件 deck 的**可见层 / `<aside>` notes 层 / iframe 交互层三者分离编辑**，改一层不碰另一层。
- **演讲者视图在普通页按 S 开**（在交互页时焦点在 iframe、S 会被接走）。开一次后双屏一直同步。
- **内容期的三条纪律**（案例 F 第七到第十四轮）：新写的页动手前对照一张汇报人认可的页，复用它的骨架（否则默认落成表格加段落）；汇报人只给了新内容时用原版式装，不借机重新设计；「暂时删掉」是停放（`deck_pages.py park`），当晚就可能放回来。页一律按 `pg-*` 名字管理，不写页号（`pipeline.md` §5.3.1）。
- **页面状态与动效只表达变化**：静态内容不做入场动画；同一位置几种情形用 Tab，一个状态只有一个指示器，Tab 不滥用；不变的东西一动不动；位置走弹簧、可打断。数据图可以用真实数值重画（`paper_correctness.md` Gate 5 ⑧），结构图走 plotter 画法。原理在 `visual_thinking.md`，标记与数值在 `motion_runtime.md`。
- **视觉迭代看真实渲染**：改版面后跑 `render_qa.mjs` 与 `layout_audit.mjs` 再判。**量度全零仍不等于没问题**，改完文案逐页看原尺寸截图（缩略拼图看不出遮挡与裁切），尤其 `flex:1` 容器所在的页。**截图看不见动效**：有 Tab、分步的页再跑 `motion_audit.mjs`，并把切换录下来看一遍（案例 G：静态全过，放起来数字叠印、分割页没有跟随）。
- **评审对照终版，用同一套工具**：判一份新成片「达标」之前，如有汇报人认可的上一份终版，将它放在旁边，用同样的探针各量一遍（动效层、叠印、分配出来的空隙、卡内空隙）；只拿检查清单对照，清单之外的退步看不见（案例 G 的整片复看就这样漏过了动效与留白）。
- **导 PDF 绝不用 reveal 的 `?print-pdf`**（本主题会全部挤到页角），用 `scripts/export_pdf.mjs`；同一路径重打包后旧标签页不会自动重载，「改了没生效」先刷新再判。

## 反过拟合（贯穿全程的头号纪律）

这套资产从**一篇**论文提炼，最大风险是把"这一篇的填充"当普适规律。**普适 = 方法/骨架/护栏进 skill；填充（实验数、强调色、刺激 schema、测量类型、缩写白名单、图清单、配色语义、具体增量点、用户口头禅）一律走参数槽，绝不写死。** 每建一页/一个交互/一段讲稿，问一句"这在另一篇不同范式的论文上还成立吗？要参数化什么？"——一个样本只能定义一个点。

> 本 skill 用 skill-creator 流程构建并经多轮对抗式评审；端到端验证用一篇范式不同的论文（单研究/行为指标/多作者）跑通"判结构→降级模板→faithful 行为选择交互（零结果）→argument 讲稿"。
