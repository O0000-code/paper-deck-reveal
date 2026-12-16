# pipeline：论文→成片的端到端工序

> **何时读我**：开工一篇新论文时先读我建立全局工序观；卡在"逐页 MD 写好了、怎么变成 `index.html` 里的 `<section>`"时读 §2 装配映射；问"哪步先哪步后 / render-QA 跑几次 / 改成片怎么不互相破坏"时读 §1/§3/§5。
>
> 我是 hub，把各 reference 串成一条**可跑的流水线**。具体"怎么写 MD"看 `paper_decomposition.md`，"页型 CSS 长什么样"看 `page_types_and_layout.md`，"验收查什么"看 `render_qa.md`——我只负责把它们排进正确的顺序与交接。

## 0. 一句话工序

论文 →〔读汇报人档案与样张 · 问汇报人手上的学习材料 · 判结构〕→〔论证账本 + 关联材料登记〕→ 逐页 MD（每页：屏上 / 口述 / 备查）→〔样张先行：几页给汇报人看〕→〔装配成 HTML〕→ **render-QA #1** + 屏上文字检查 →〔时间表 → 备注装入 notes → budget check〕→ **render-QA #2** →〔五道把关〕→ 离线投影就绪成片 →〔汇报后复盘，读数写回档案〕。

工序是**串行主干 + 一处三分叉**。主干顺序是硬的——下面 §1 解释为什么不能乱序。

## 0.5 第二入口：已有逐页 MD / 非论文材料（直接装配）

输入判别：若用户拿来的不是论文，而是**已成形的逐页 MD 文字稿**（或已整理好的其他材料），跳过〔判结构〕与 `paper_decomposition.md` 拆解段，从「页型清单 →〔装配〕」起步——§2 判定表照用，§1.5 外观决策点照走，标 🖱 的页照常做交互识别。其后工序完全不变：render-QA #1 → 时间表 → 备注（口述来源见 `speaker_notes_method.md §6`）→ file→note 装入 → `notes_budget_check.py` → render-QA #2 → 五道把关（同行审读按输入性质裁剪：非论文材料可跳过）。输入的 MD 没有口述时，装配前先把每页的口述补上。**正确性门按输入性质裁剪**：输入无统计内容则统计斜体 / 引用 DOI 子门自然空转；内容归因核实退化为「成片对输入材料忠实、不添改不润色」。不新建管线，只是换了进入主干的位置。

## 1. 依赖图（为什么是这个顺序，不是凑数的步骤）

```
论文 PDF/全文
  ├─〔问材料〕：汇报人自己和导师、AI 讨论过这篇吗？有没有对话导出、笔记、高亮？      → 本地档案（可选）或 assets/presenter_profile_template.md
  │    有就作为结构与措辞的首要依据：认可的主线、研究问题、讲法照用原话（案例 F 第三到第六轮都在补这一步）
  │    作者是不是在做一条研究线（博士论文、实验室系列）？是就把主线上的论文拿全文     → paper_decomposition.md §6.5
  └─〔判实证结构：多 Study？单研究？〕                         → paper_decomposition.md
        ↓  先判结构再选模板——单研究硬套四段式 = 把一个研究切成假的多块（B2）
   〔论证账本 + 关联材料登记〕                                → claims_ledger.md
        │  论文宣称了什么 / 没宣称什么；设计能支持到哪一步；操纵之外还有什么一起变；
        │  引言每个前提背后那项研究实际测了什么；每份材料（前作、后续教程、附件、预注册）回答听众哪一问、进哪一页
        │  术语与口径表：每个反复出现的词只一个意思、每个反复出现的数写清分母（改写时对照，读者八轮抓的大多是这一类）
        │  「本篇核心张力」那一句在账本之后写——先写会把作者的说法直接变成全片主线
        ↓
   逐页 Markdown 文字稿  ───〔页型清单：语义名↔data-template〕  → page_types_and_layout.md
        │   每页三块：屏上 / 口述 / 备查（paper_decomposition.md §0）；统计照原文；标 🖱 交互页
        │   「屏上」块开头一行视觉规格：带走的一句｜内容形状｜形式｜推进｜对照页      → visual_thinking.md §2
        │   汇报人要 take-away 页时另带 takeaway_input（可选，§5.1）
        │
   〔样张先行〕：挑四到六页（背景 / 被试或变量 / 一页结果 / 讨论，各一页）装配出来给汇报人看   → §1.2
        │   他确认密度、句子的写法、口述的口吻之后再铺全片；无人值守时自己照着讲一遍这几页
        │
        ├──────────────────┬─────────────────────────────┐
   〔装配 HTML 成片〕      〔标🖱页→交互识别〕             〔增量点/节点表〕
   section_templates 复制   faithful（读材料 / 行为选择）    依赖 MD 的页序——
   填充 + inline_icons.py   → extract_stimuli(file→file)    页序一变，讲稿映射就要重对
   （D-⑫：无 build 脚本；   → interactive_template
    页按 pg-* 名字管理）
        ↓                   ↓
   ┌──── render-QA #1（装配后）────────────────────────────┐  → render_qa.md / render_qa.mjs --phase 1
   │  逐页零溢出/零error/零断链/零坏图 + 零真实外链请求        │
   │  + 交互各态能推进/边界翻页/结果泄漏分档 + 独立打开       │
   └──────────────────────────────────────────────────────┘
        ↓
   〔时间表〕：口述写完后填——每页层级（必讲 / 有时间再讲 / 一句带过 / 备用）+ 预算 + 熟 / 不熟   → speaker_notes_method.md §7
        │  口述形态下预算 = 口述字数 ÷ 语速 + 操作时间，再按层级调整；预算之和 ≤ 时段 × (1 − 提问余量)；元信息页 ≤ 7%
        ↓
   〔备注〕：形态与来源先问汇报人或看档案   → speaker_notes_method.md §0.1 / §6
        │  口述形态：每页口述 + 备注（问 → 答；操作写成第一条），时长留在时间表；短提词形态：⏱ 行 + ≤3 条短句 + ↓ 压缩行
        │  首选汇报人对着成片逐页口述；AI 代拟稿照档案口吻写，过去 AI 流水线（§5），并告诉他是代拟
        ↓
   〔file→note 装入〕：replace_notes_from_md（只机械替换，`**关键词**`→<strong>；修笔误是装入前人工过，不进脚本 D-⑮）
        │  notes_budget_check.py --deck --plan [--form script|cue]：预算与口述字数相称（预算读时间表）；口述形态另查必讲页有口述、
        │    口述里无统计量、预算与口述字数相称；短提词形态另查行数与行字（硬违规 exit 1；汇报人自己的原话加 --user-authored）
        │  check_notes_voice.py：硬门否定式排比 = 0
        ↓
   ┌──── render-QA #2（装入后）────────────────────────────┐  → render_qa.mjs --phase 2
   │  #1 全部 + speaker-view 分层 bullet 真渲染 + 一页一 aside │
   │  + 双屏同步双向镜像 + 焦点守卫按键断言 + 去 AI 禁忌兜底  │
   └──────────────────────────────────────────────────────┘
        ↓
   〔同行审读〕：不共享制作对话的懂行读者，拿论文 + 全部材料 + 账本 + 逐页稿审推理与准备   → peer_review_checklist.md
        ↓
   〔交付前正确性门〕                                          → paper_correctness.md
   统计斜体 lint + APA 引用 + 内容归因核实 + 图表审计 + 引用 DOI 核验(academic-ref-check) + 作者 bio 核实
   + 脚本：claim_lint（不显著写成相等）· cite_explained（屏上引用讲了内容）· apa_lint · hue_scan · token_conformance · layout_audit（含对齐、分配出来的空隙）· motion_audit（放一遍动效：动效层、叠印）
   + screen_voice_lint（屏上腔调）+ 屏上纯文字稿交零知识读者一次（作者自读查不出自己的腔调）
        ↓
   离线投影就绪成片：index.html + interactive/ + assets/ + reveal/
        ↓
   〔汇报后复盘〕：现场转写 → talk_retro.py（转写 + 页界 + 成片）→ 备注转移率 / 前后半用时比；失真页数人判   → speaker_notes_method.md §8
        如需保存个人偏好，按 assets/presenter_profile_template.md 单独留在本地，逐页数据留在项目复盘文档。
```

**为什么这条线不能乱序**：
- **内容先于形式**（B1）：逐页 MD 是第一交付物，HTML 照它逐字落。先搭 HTML 再填内容，会让设计系统反过来挤压内容（该有的概念定义/被试字段被版面"容不下"而砍掉）。
- **口述和屏上一起写**：口述是这一页能不能讲的当场检验，分两步产出就没有这道检验（案例 D：页面先定稿、讲稿后写，24 页内容页在汇报人逐页过的时候被改）。页序变了，`<aside>` 的对位要重对——SadArt 实测作者页一插，整体后移一位。
- **层级先定、预算后算**：先确定必讲页与一句带过的页，写完口述后按字数和操作时间估算各页预算。
- **render-QA 必须夹在装配后、备注装入前后各一次**：#1 验静态（设计/溢出/图/离线），#2 验动态（notes 渲染/双屏/焦点）。只在末尾跑一次，会让装配期的溢出拖到讲稿都写完才发现，返工成本翻倍。

> **图里画了 render-QA、同行审读与正确性门；验收落点上还有并列的两道——照着讲一遍（汇报人看得懂、讲得出吗）与设计评审（管"美 / 贴合"、有权打回重做），见 §3.5。** 五道职责不重叠，缺一道就漏一类问题。

**三分叉是并行的**：装配 HTML、交互识别、增量点三件事都只依赖"逐页 MD + 页型清单"，彼此不依赖，可并行推进，在 render-QA #1 汇合。

## 1.2 样张先行：先给汇报人看几页，再铺全片

这份成片好不好，最后由汇报人看着、讲着来判。所以第一笔投入只做几页：从逐页 MD 里挑四到六页，每种页型一页（背景、被试或变量、一页结果、讨论），装配成真实渲染的页面，连同这几页的口述一起给他看。请他确认三件事：一页放这么多合不合适；屏上的句子他看不看得懂；口述是不是他会说的话。他点头之后再铺全片。

**设计语言要变的时候，样张就是探针。** 案例 F 的 v2.0 把整片从静态卡片换成生成式组件（Tab、分步、滑块、图表、弹簧动效），先做 8 页探针给汇报人看了两轮（「当前这个效果确实比之前好很多」→ 指出 Tab 滥用、进度条重复、PPT 式淡入），方向定了才铺开其余三十多页；Tab 的切换方式也是先做两三版渲染出来让他选。靠眼睛判的事不用文字描述代替。

为什么不先做完再给：案例 D 的 v1、v2、v3 三版都是整片做完才第一次给他看，三版都被大改或重做；而他最后逐页过的那一晚，每一页的问题都是看一眼就指出来的。几页样张的成本是全片的五分之一，方向错了损失也只有五分之一。

汇报人不在场（无人值守）时这一步不能省成「跳过」：把这几页装配出来，自己照着口述讲一遍，并在交付说明的开头写明「方向没有经你确认，先看这几页」，点名页码。

## 1.5 外观决策点（逐页 MD 定稿后、装配前 · 全片唯一换肤入口）

默认外观是 1.8.0 的**黑白灰组件系统**（`tokens.css` + `layouts.css` + `components.css`，规范见 `design_spec.md`）：纯中性灰阶、Geist、shadcn 式卡片 / 徽章 / 提示块 / 表格卡，强调靠字重、深色边与写明含义的实心徽章，不靠颜色。**默认什么都不用选。**

只有用户明确提出时才换：
1. **机构色**：用户点名机构或给 hex → 按 `references/accent_presets.md` 校验，只改 `tokens.css` 里 `--accent / --accent-deep / --accent-tint` 三行（它们默认是指向中性色的别名）。`hue_scan.mjs` 届时会按预期报出彩色项，交付说明里写明是用户要的。
2. **整套世界观（experimental）**：用户要换整体气质时才走 `references/worldviews/_index.md` 的选择仪式。

装配后不再换肤；要换＝回到本节重走装配。

## 2. 装配映射：MD → `<section data-template>`（D-⑫，无 build 脚本）

**为什么不用 build 脚本**：pptx 类管线需要构建脚本（如 `deck_kit.py`），是因为 python-pptx 的产物**不可见**（二进制 XML，agent 改不动）。reveal 的产物**就是 HTML**——agent 直接写 `<section>` 更可见，改完真实渲染就能判（肉眼+Playwright）。引入 `build.py` 反而加一层 MD→HTML 的间接，每次微调要回去改脚本再重跑，比直接编辑 HTML 慢且不透明。所以**装配 = `section_templates.html` 复制填充 + 下面这张判定表**，不写 build 脚本。

**装配落点**：从 `assets/deck_scaffold.html` 起骨架（head 第一个脚本判定窗口身份，样式按 fonts → theme → layouts → components → gen-ui → motion → deck 的顺序链，逐页样式最后加载；body 已配 reveal init〔整页推移翻页〕+ notes 插件 + 焦点 patch + 运行时 spring / deck_ui + 提词编辑层；数字滚动、图表、GSAP 已按 `motion_runtime.md` 载入），MD 的每个 `---` = 一个 `<section>`，按下表从 `section_templates.html` 取对应页型的骨架填入（占位符〔…〕换成内容，骨架里的真实标签照抄），标 🖱 的页注入 iframe。装配完跑 `scripts/inline_icons.py <deck>/index.html` 把图标占位内联成 SVG。**判定全在这张表——它把"MD 形态 → data-template"这条唯一需要判断的映射固化下来；HTML 怎么复制填充不赘述。**

**交付打包**：`scripts/package_deck.sh <工作 deck> <交付目录> [--pdf <文件> --playwright <root>]`——rsync 时剔除 `_qa_* / *.before-* / _sync_test.html`（QA 截图与备份混进交付目录是通病），注入下面两层 overlay，按需导 PDF（`export_pdf.mjs`，绝不用 `?print-pdf`）；上一版挪进归档目录；同一路径重打包后先刷新已开的标签页再看效果。

**装配末步 · 注入「页内审阅批注层」（每篇都带）**：成片装好后，① 跑 `scripts/inject_edit_ids.py <deck>/index.html` 给可批注元素打 `data-edit-id` + deck 根打 `data-deck-id`（无损幂等）；② 把 `assets/deck_edit_overlay.js` 拷进 deck 的 `assets/`；③ body 末加 `<script src="assets/deck_edit_overlay.js"></script>`。 ④ 再把 `assets/deck_notes_editor.js` 拷进 `assets/`、在批注层之后加 `<script src="assets/deck_notes_editor.js"></script>`——**演讲者视图（S）里的 NOTES 面板由此可直接编辑**：改字 / 回车加条即写回该页 `<aside class="notes">`，按 deckId 存 localStorage、刷新自动套回，没有工具条（放映时面板要干净），保存后 NOTES 标签旁淡出「已保存」；光标在面板里按 ⌘S / Ctrl+S 导出与 `replace_notes_from_md.py --split h2` 同格式的整片讲稿 .md（用户改完交回即可回装），⌘⇧R 恢复本页、⌘⇧⌥R 恢复全部；它包一层 `window.open` 拿到演讲者弹窗（about:blank 同源）注入，不动 reveal 插件；用 `scripts/qa_notes_editor.mjs` 验。用户口头改讲稿的诉求（「我自己改不了内容」）由这一层承接，不必每次回到 Agent。它**默认完全隐身、`file://` 零依赖、Shadow DOM 隔离，放映不受影响**；审阅者按 `e` 进审阅态 → 点元素 / 选文字写批注 → 跨页攒（localStorage 按 deckId）→ `a` 总览 → 复制 markdown（三层定位：`data-edit-id` ▸ 选择器 ▸ ≤16字文本锚）交给 Claude Code / Codex 落地、**复制即自动清空**。另有 **`t` 直接编辑态**：点任一「文本叶子块」就地改字、`Enter` 保存，**localStorage 无感持久**（按 deckId、加载自动套回、刷新不丢、零 picker、不必 Agent；要烧进 .html 文件则用工具里 `commitEdit` 的可选 FS 写回）。工具自身已套同款安静奢华皮肤（见 `design_spec` / `creative_stance`）。

**判定表（MD 的页 → section_templates 里的页型）**：每个页型的用途、何时用写在骨架上方的注释里；版式规则在 `layouts.css` 同名类下。

| MD 里的页 | 页型（骨架注释名 · section 类） | 判据 |
|---|---|---|
| 封面 | cover · `pg-cover` | 全片唯一；标题组左对齐、垂直居中，期刊卷期不上封面 |
| 基本信息 | basics · `pg-basics` | 期刊卡 + 发表时间线 + 属性卡 |
| 作者与研究团队 | team · `pg-team`；lineage · `pg-lineage`（可选） | 研究脉络只在团队有前作 / 后续、且能讲清它们做了什么时才上 |
| 汇报结构 / 分割页 | agenda · `pg-agenda`；divider · `section-divider` | 不编号；分割页数 = 实际章数 |
| 研究背景 | background · `pg-background` | 一条推理链三张卡，每条短句挂研究 |
| 理论预期 | theory · `pg-theory` | 论文给了相反或并列的理论预期时 |
| 已有发现与研究空白 | prior · `pg-prior` | 研究问题之前必须有；团队前作在这里与其他研究并列比较 |
| 研究问题 | rq · `pg-rq` | 构念层问句 + 作者预期 |
| 被试 | sample · `pg-sample` | 三个数字卡 + 样本构成 |
| 变量与测量 | vars · `pg-vars` | 每个变量带原文英文 |
| 实验材料 | materials · `pg-materials` | 材料介绍 + 要点小卡 + 原图 |
| 操纵物的规格 / 开发过程（条件页） | spec · `pg-spec`；devgaps · `pg-devgaps` | 操纵物是被构建出来的系统（提示词、刺激生成规则）且有公开材料时 |
| 实验操纵 / 可信度措施 | manip · `pg-manip`；cred · `pg-cred` | 操纵需要说明「被告知什么、消息怎么走」时 |
| 实验设计 / 流程 / 完整流程 | design · `pg-design`；procedure · `pg-procedure`；interactive · `interactive-slide` | 设计页只讲实际怎么做；🖱 页注入 iframe |
| 结果总览 / 结果页 / 探索性 | overview · `pg-overview`；result · `pg-result`；explore · `pg-explore` | 结果页：研究问题 → 统计方法 → 表 + 图 → 结论 |
| 核心发现 / 研究讨论 / 结论的边界 | findings · `pg-findings`；discussion · `pg-discussion`；boundary · `pg-boundary` | 讨论区默认这三页；研究局限只在有实质内容时另加 |
| 附录 / 参考文献 / 结尾 | apx-figure、apx-table · `pg-apx-*`；refs · `refs-page`；closing | 备用页放在谢谢之后 |
| Take-away（可选，汇报人要） | 沿用 `.final-answer` + `.takeaway-grid`（theme.css） | 见下条 gotcha |

新论文需要菜单外的页型时：先用现有组件拼；确实是可复用的新页型，按 `page_types_and_layout.md` §6 补骨架 + `layouts.css` 规则，再跑 `scripts/template_check.py`。

**装配 gotcha**：
- Take-away 页给 `<section>` 加 `data-takeaway-contract="v1"`；`.final-answer` 加 `data-takeaway-layout="grouped"`，所有有内容的组放进一个无样式分叉的 `[data-takeaway-groups]` flex 容器。组分别标 `data-takeaway-group="outside_structure|inside_structure"`，组内仍只用现有 `.takeaway-grid > .takeaway`。每张卡带 `data-takeaway-id`，证据与迁移行分别带 `data-role="evidence"` / `data-role="transfer"`。`render_qa.mjs` 只对这个 opt-in 标记执行 2–4 条、空组、证据/迁移 DOM 校验；旧结论页不受影响。
- 装配前先跑 `python3 scripts/takeaway_contract_check.py --input <takeaways.json>`；装配后再加 `--html <deck>/index.html` 对账输入与页面。普通结果复述负控依赖输入中的 `result_claims_for_dedup`，不是靠页面关键词猜测。
- 标 🖱 页的 iframe `src` 是**相对 index.html** 的路径（`interactive/expN.html`）；交互 HTML 自己 `@import "../tokens.css"` + `../assets/fonts/fonts.css`（注意是 `../`，因为它在 `interactive/` 子目录）。路径写错 = render-QA #1 的断链/坏图报警。
- **每个交互引各自唯一命名的 stimuli 文件**：模板的 `<script src="_stimuli_REPLACE.js">` 是占位名，复制进 `interactive/` 后必须按交互改成唯一名（`_stimuli_exp1.js` / `_stimuli_exp2.js` …），`extract_stimuli.py --out` 也按交互产出同名文件。多交互 deck 若都沿用单数 `_stimuli.js`，会**抢同一个文件**、彼此覆盖数据（装配期实测踩到）。
- 交互页标题要**对齐内容页**（同字号、同面包屑写法），别让 iframe 页的标题比正文页矮一截（SadArt R8 返工点）。
- `data-state="iframe"` 是**焦点管理的触发属性**——少了它，进交互页方向键不会聚焦 iframe，到边界翻不动。装配时务必带上。
- 交互依赖 `assets/interactive_template/` 里的 `speaker_sync.js` + `iframe_nav.js`（交互 HTML 以 `../assets/interactive_template/*.js` 引用）——装配时这一层必须从 skill assets 拷进 deck（见 §4 布局），漏拷 = 双屏同步与边界翻页全废。
- **编码与主题两条陷阱（逮不住会整页中文乱码 / 整类页型失样）**：写真实汉字、**绝不 `\uXXXX` 转义**；项目里并存多套同名 `theme*.css` 时，**grep 确认 `<link>` 指向含本片全部页型类、token 命名同源的那套**。两条的完整检查与判据见 `render_qa.md` B.2（此处只点一句、不重复）。

## 3. render-QA 落点（两次，对应 §1 图）

详清单见 `render_qa.md`，脚本见 `render_qa.mjs`。这里只说**落点与命令**：

- **#1 装配后**：`node scripts/render_qa.mjs --deck <deck> --phase 1`。此时讲稿未装入，跳过 notes/双屏检查（否则全报 notes 为空假阳性）。盯：溢出、坏图、断链、真实外链请求、交互推进/边界/结果泄漏。
- **#2 装入后**：`node scripts/render_qa.mjs --deck <deck> --phase 2`。复跑 #1 全部 + notes 分层 + 双屏同步 + 焦点。
- 脚本**只报问题不改码**（输出 `_render_qa/render_qa_report.md`），喂下面的 audit 闭环。有 P0/P1 时脚本非 0 退出，便于判停。
- **参数化**：换论文时按 `render_qa.md`「泛化」节填 `--interaction-config`（chrome 选择器 + 结果信号词 + 双屏频道名随论文变，别用 SadArt 默认硬扛 Grisanzio）。

## 3.5 五道把关：照着讲一遍 · 同行审读 · 设计评审 · render-QA · 正确性门

§3 的 render-QA 只兜"崩 / 溢出 / 断链"。成片能不能拿去讲、够不够好，要靠另外几双眼睛。验收落点上是**五道并列、职责互不重叠**的把关：

| 把关 | 职责（管什么） | 落点 / 依据 | 产出 |
|---|---|---|---|
| **照着讲一遍** | **看得懂 / 讲得出 / 答得上**：汇报人看着每一页，知不知道它在说什么、能不能照着口述讲下来；被打断问一句时，答不答得上 | 首选汇报人本人逐页过（`speaker_notes_method.md §6` 来源 C）；他不在场时，你照他的口吻把每页的口述出声顺一遍。后半「答得上」走问答演练（`peer_review_checklist.md`），产物是一份逐题表 | 屏上要改的句子、要移进备查的内容、要删的页；每页的两问与结尾页的速查 |
| **同行审读** | **推理站得住、准备到位**：引用支撑哪一步、作者的推理本身成立吗、批评有没有打在作者没打算回答的问题上、听众必问的细节备好了没、盘上材料用上了没、哪段在给同行上课 | `peer_review_checklist.md`；默认交给 Codex（不同模型），给它论文、全部材料、论证账本与逐页稿 | 改主句 / 进备查 / 删上课段的清单 |
| **设计评审** | **美 / 贴合**：够好吗 · 雷同吗 · 焦点清楚吗 · 贴合这篇吗 | 渲染成片，用设计师的眼逐页挑刺（`creative_stance.md` §6） | 设计问题清单 + **有权打回重做** |
| **render-QA** | **崩 / 溢出 / 遮挡 / 断链 / 不同步 / 结果泄漏** | `render_qa.md` / `render_qa.mjs`（QA #1/#2）；屏上文字的制作痕迹由 `visible_text_lint.py` 查 | 渲染问题清单 |
| **正确性门** | **统计 / 引用 / 真图 / 归因** | `paper_correctness.md`（交付前） | 正确性问题清单 |

**为什么要有同行审读**（1.8.0 加）：Hu 2026 那份成片 v1.0 过了其余四道，79 处实质改动里仍有 21 处说过头、15 处听众必问的没准备、13 处盘上材料没用——都是「懂行的人拿着论文和全部材料看一遍」才看得出的。这一道最后是汇报人自己补的（带着判断和 ChatGPT 聊了三段）。AI 审读者补不了他本人的判断，它的作用是先把这类问题问一遍，让他不必从零开始。零知识读者只判连贯、不判深度：没有学科背景的读者报的「没讲清」，最顺手的修法是多解释一层，口述会被推向教科书。

**为什么第一道排在最前**：后三道的共同点是只会让成片更不出错。案例 D 的初版过了后三道（数值没有一处被纠正，渲染检查全绿），而 28 页内容页有 24 页在汇报人逐页过的时候被改——他指出的是「这句看不懂」「这页不知道怎么讲」「这里废话太多」，这些后三道都不查。

**把关意见怎么处置（三条默认）**：
1. **意见说「缺」「对不上」「没解释」时，默认去向是备查，不是屏上。** 案例 D 里零知识读者两轮提了九十多条，照单全收的方式是往屏上加限定、加口径说明、加「原文未报告」，结果屏上长出 27 处替自己辩护的话，后来被汇报人逐条删掉。只有当听众不知道这件事就跟不上主线时，才改屏上，而且是把原句改清楚，不是在后面追加。
2. **要新增一个分步、一个交互、一页，先说出它为听众改进了什么。** 说不出就不加。案例 D 里设计评审说「原图太小」，于是四页结果页各加了一个「放大原图」的分步；汇报人的反应是「这似乎重复播放了一次这个结果页面」，全部删掉。图太小的修法是给图更大的版面。
3. **零知识读者读的是口述，不读屏上。** 口述是连续的话，读者没有上下文能不能听懂，正是他擅长判的；屏上是配合口述看的，单独拿去读，读者只会报缺。全局写作规范要求交付前有不共享上下文的读者时，把整份口述按页序连起来交给他，问「听一遍能不能跟上、哪里卡住」。读者列的「值得保留」清单只作参考：读着准确和讲得出来是两个标准（`paper_decomposition.md §7.1`）。

**设计评审 SubAgent**把"设计师逐页挑错"工程化——专设一个 SubAgent，唯一职责是扮演"最挑剔的评审"，用设计师的眼（够好 / 雷同 / 焦点 / 贴合）逐页挑刺，**有权打回重做**。它与 render-QA、正确性门一样把问题清单喂进 §5.3 的 audit-then-execute 闭环，rubric 是**设计品味**。注意分工边界：A.3 那三条设计硬闸（缺 `<img>` / 自绘数据图 / tokens 外造色）**目前没有脚本实现——它们就是设计评审这双眼睛的活**（`render_qa.md` 头部覆盖度表列明了脚本实现到哪一节）。单 Agent 环境（不能派 SubAgent）下，这一道由你自己换成评审的眼光逐页过原尺寸截图。

**落点**：样张那几页装配出来就先走第一道（§1.2）；全片装配后起设计评审与 render-QA #1；备注装入后复评。**用户每给一批反馈、改完之后**，对着他的反馈原文逐条核「理解对了吗、做到了吗、形式合格吗」，查不出问题再交——「不要交半成品」（案例 C 用户裁定）。只改他点名的那一处时就只改那一处，检查范围随影响面走，不为一句文案启动整套流程（案例 D 用户两次裁定）。

**修完回灌出厂模板（两个落点：本机 skill 目录 + 公开仓库提交，见 SKILL.md「维护纪律」）**：把关跑在**成片**上，而成片的 `layouts.css` / `components.css` 只是 `assets/` 的拷贝——**设计评审挑出的通用缺陷，修完必须回灌 `assets/layouts.css` 或 `assets/components.css`（骨架问题回灌 `section_templates.html`），再跑 `scripts/template_check.py`**；只有这一篇的专属扩展（`page_types_and_layout.md` §6 授权）留在成片。判别看落点：**改在通用选择器上＝出厂缺陷，改在本篇自创的 class 上＝成片扩展。** 且**验收载体取出厂模板、不取成片**——成片自带已修副本，拿它验证永远绿，模板缺陷则永久隐形。本 skill 自己踩过：一整趟设计评审的 11 处通用修复只落进 demo、从未回灌，出厂模板的表格页因此一直缺顶线（`design_spec` §1D.4 / 翻车11 / §7 清单三处都写死的规则），而每次验证都用 demo，于是没有一次发现得了。

## 4. 最终 deck 文件布局（装配产物落这里）

```
<deck>/
├── index.html              # 单文件主成片：可见 slides + <aside class="notes"> + iframe 引用
├── tokens.css              # 设计 token 单一真源（:root 变量）
├── theme.css               # 底层：reveal 外壳与通用件（@import "tokens.css"）
├── layouts.css             # 页型版式（网格、撑满、对齐）
├── components.css          # 组件与文字角色（字号、字重、颜色只在这里）
├── deck.css                # 本篇专属版式（可空，文件要在）
├── motion.css              # 整页推移翻页
├── interactive/            # 交互组件，每个单文件 HTML + 各自唯一命名的 stimuli
│   ├── <name>.html         #   @import "../tokens.css" + "../assets/fonts/fonts.css"
│   └── _stimuli_<name>.js  #   每个交互一份、命名唯一（extract_stimuli.py --out）
├── assets/
│   ├── fonts/              # Geist + Geist Mono woff2 + fonts.css + 许可
│   ├── icons/              # lucide 子集（inline_icons.py 从这里内联；成片里图标已是 SVG）
│   ├── figs/ · authors/    # 原文图、作者照片
│   ├── reveal_focus_patch.js · deck_notes_editor.js
│   └── interactive_template/    # 交互运行时脚本，随交互一起拷入（缺则双屏/边界全废）
│       ├── speaker_sync.js
│       └── iframe_nav.js
└── reveal/                 # 本地 reveal（dist + plugin/notes）——离线放映结构保证
```

装配时从 skill 拷：`assets/{tokens,theme,layouts,components,deck,motion}.css` → deck 根；`assets/fonts/`、`assets/icons/`、`reveal_focus_patch.js`、`deck_notes_editor.js`、`interactive_template/` → deck 的 `assets/`；`assets/reveal/` → deck 的 `reveal/`。

**成片目录之外，工作目录里另放一份核验记录**（如 `核验记录.md`）：依据的论文版本、查过的来源、与原文对不上的地方、没核实到的地方、把关各轮的意见与处置。这些是制作者和汇报人事后要查的东西，写在这里，不写到屏上（`SKILL.md`「每句话只有三个去向」）。

**为什么要 `assets/interactive_template/` 这一层**：每个交互 HTML 以 `../assets/interactive_template/speaker_sync.js` + `iframe_nav.js` 引用双屏同步与边界翻页脚本。装配时若只拷 `fonts/` 不拷这一层，两个脚本断链 → 交互的双屏同步与边界翻页全废，且 render-QA 双屏测试也无从跑起。装配时从 skill 的 `assets/interactive_template/` 把这两个脚本拷进 deck（交互模板 HTML 本身在 `interactive/`，脚本在 `assets/interactive_template/`——两个目录，别混）。

**为什么 tokens.css 在根、交互 `@import "../tokens.css"`**：单一真源（D-④）。SadArt 实测交互 `:root` 硬抄 deck token、`--accent-tint` 值已漂移（F3 vs F1）。抽出 tokens.css 后，换强调色一处改全局生效（deck + 所有交互同步），否则要改 N+1 处。装配时从 skill 的 `assets/tokens.css` 拷到 deck 根，theme.css 与每个交互都 `@import` 它，**绝不另抄变量**。

**reveal/、fonts/、icons/ 直接从 skill assets 拷**（D-⑬）——它们已内置在 skill 里，装配只 copy，不跑任何 localize 脚本（脚本会跑失败；内置不会）。这让"零 CDN 离线"成为**结构保证**而非工序纪律。

## 5. 贯穿纪律（跨工序、每步都守）

### 5.1 改前备份（G1）

每次改成片**之前**，先 `cp index.html index.before-<change>.html` 备份，并把回滚命令记在手边（`cp index.before-<change>.html index.html`）。skill 是给用户对**新论文反复跑"审到精调"**的——迭代里一旦丢基线，"回滚"就退化成"凭记忆重写"，而记忆恰恰漏掉那些当初靠反馈挣来的细节。备份成本是一次原子拷贝，不备份的成本是 10 秒回滚 vs 一小时重建的差。**改动看着小也要备**——小改动备份零成本，改动比预期大时（正是需要备份时）已经来不及。案例 A 的构建期决策日志（内部记录·未随发布）里 `.before-{focusfix,notes,notes2,userscript,deslang,sync}.html` 一路备份就是这条的实践。

### 5.2 单文件 deck 三层分离编辑（G2）

`index.html` 是单文件，但承载**三个可独立编辑、互不污染的关注点**：

| 层 | 是什么 | 谁改它 |
|---|---|---|
| **可见层** | `<section>` 里的 slides 内容/版式 | 装配、设计精调 |
| **notes 层** | `<aside class="notes">` | 备注装入（replace_notes_from_md；口述与备查，或短提词） |
| **交互层** | `<iframe>` 引用的 `interactive/*.html` | 交互组件开发 |

**铁律：改一层不碰另一层。** SadArt 决策日志每条都标"只动 X 未碰 Y"——"只动 `<aside>` 未碰可见版面"、"只改可见幻灯/交互、备注后由用户脚本整篇替换"。这条是 **audit-then-execute 能在单文件 deck 上成立的前提**：能"只改设计不动内容""只换讲稿不动版面"，靠的就是三层物理隔离。修可见层溢出时手滑改了 notes 文本，会让讲稿偏离用户原文（违反"绝不润色用户原文"E5）。

### 5.3 audit-then-execute 闭环（G3，流程本身要交付给用户）

```
构建/改版 → Playwright 逐页渲染(render_qa.mjs) → 多并行审核 Agent 按 rubric 出问题清单(不改码)
  → 主 Agent 用 ground truth 校验(去伪正、校页号漂移) → 汇总成统一修复方案
  → 执行 Agent 按方案统一修复 → 再渲染再审 → 循环至 0 P0/P1
```

**为什么 audit 与 execute 必须分两阶段**：两者要的是相反的心智——audit 要对抗性找茬（"哪里错了，哪怕我还不知道怎么修"），execute 要建设性收敛（"什么最小改动能修掉，且不破坏已工作的"）。同一遍里又找又修，会让 agent 把不会修的问题合理化掉（找到=多干活）、把没诊断清的问题抢着改（决定=有进展感）。问题清单（render-QA 产物）持久化为 audit 的可检查计划，修复 diff 可逐条对账。

**ground truth 校验（G4，信成片不信规划）**：审核以**渲染后的成片**为准。报告/规划说的页数、计数与成片不符，一律以成片为准——SadArt 规划说"6 分割页"、成片实际 4 个 `data-template="section"`，信成片那个。主 Agent 这一关专门抓"两个独立审核 Agent 共享的盲点"（都信了规划页数）——各自独立的审核并不能互相兜底，共享的错误前提得靠一道专门回头核对原件的交叉验证来兜。

### 5.3.1 内容期的改动纪律（案例 F：第三到第十四轮）

成片的形式定下来以后，后面多轮改的是内容与结构。这时最容易出的错是改内容时把已经认可的形式改坏，或者让删页、加页打乱一切按页号定位的东西：
- **页按名字管理**：每页 `<section>` 有稳定的 `pg-<名>` 类；回归检查、讲稿、时间表都按名字对位，不写页号。增删页、调顺序、暂时不讲，用 `scripts/deck_pages.py`（list / move / park / unpark）。
- **「暂时不讲」是停放，不是删除**：页移出页序，原样存进 `parked.html`，讲稿块留着；汇报人当晚就可能要放回来（案例 F 第十三轮停放「作者的解释」，第十四轮放回）。
- **备用页按「能不能一眼答住一个可预见的问题」取舍**，不按「能不能撑起一段讲述」：原始分布表、完整题目、不同设计的对照、因果前提这类页，讲的时候用不上，被问时最有用。放在结尾页之后，`data-visibility="uncounted"`（不计页码，按 G 跳不到，从结尾页按 → 翻），结尾页的问答速查写明翻法。汇报人要删备用页时，先说出哪几页在承担答问，默认转隐藏备用页（案例 F：11-25 按讲述标准删掉的四页，恰好是 12-09 组会上被问到、正片答不全的四件事）。组织不好的备用页仍然删。
- **改内容不动认可过的版式**：汇报人只给了新内容时，用原来的版式装新内容；内容和版式对不上（原来两行、现在三行），先判断它们的关系压回原来的结构，不借机重新设计（案例 F 第十三轮重做了核心发现的版式，第十四轮被要求退回）。
- **新写的页先对照一张认可页**：内容期从零写的页默认会落成表格加段落（第七轮：「感觉你太专注于内容，反而在形式设计上落下了」）。动手前截图对照一张认可页，复用它的骨架；写好后两页并排看一眼再交。
- **每轮改动前给成片与讲稿各留一份快照**，改动写成可重跑的修补（每处替换断言恰好命中一次），回滚命令写进这一轮的记录。
- **约定落盘**：汇报人这一轮定下的东西（不许回退的说法、新的格式要求、认可的版式）当轮写进项目文件，不只留在对话里；长会话会被压缩，压缩后能接着干活靠的是这些文件。

### 5.4 macOS / zsh 渲染坑（G6）

`file://` 路径用绝对路径；macOS 自带无 `timeout` 命令（别在脚本里用）；空 glob 在 zsh 下会报错断链（拷文件前确认源存在）；Playwright 从 deck 目录或其父目录解析（`createRequire`），别假设全局装了 playwright。

---

## 泛化：普适 vs 每篇填充（含 Grisanzio 自检）

**普适（任何 paper-deck 不变，照搬）**：
- 工序主干顺序（读档案与样张→判结构→论证账本与材料登记→MD（含口述）→样张先行→装配→QA#1→时间表→备注装入→budget check→QA#2→五道把关→汇报后复盘）与"内容先于形式""口述和屏上一起写""QA 夹两次"三条排序理由。
- "无 build 脚本、靠 section_templates 复制填充"的判定法（判定**表的列结构**普适：MD 形态→data-template→子版式→判据）。
- 文件布局（index.html 根 + tokens.css 单一真源 + interactive/ 子目录 `../` 引用 + `assets/interactive_template/` sync/nav 脚本随交互拷入 + reveal/fonts 拷自 skill）。
- render-QA 两落点 + 命令形态 + 只报不改 + 喂 audit 闭环。
- 三条贯穿纪律：改前备份、三层分离编辑、audit-then-execute + 信成片不信规划。
- 五道把关分工（§3.5）：照着讲一遍（"看得懂 / 讲得出"）· 同行审读（"推理站得住 / 准备到位"）· 设计评审（"美 / 贴合"、**有权打回重做**）· render-QA（"崩 / 溢出 / 遮挡 / 断链"）· 正确性门（"统计 / 引用 / 真图"），职责不重叠；把关意见的三条默认处置同样普适。
- 样张先行（§1.2）与每页三块的写法（屏上 / 口述 / 备查）。

**每篇填充（参数槽，绝不写死）**：
- **判定表的"行"会增删**：~7 一级页型是 SadArt 落地的菜单**不是上限**（D-⑯）。新论文的新论证结构触发新页型（Grisanzio 要 AIC 模型比较页、机制证伪卡 3✗→1✓，SadArt 判定表里没有），装配时往判定表**加行**。
- **页数 / 分割页数 / 交互数**：照实际章节与论证结构，不照任何规划数字（D-⑨）。
- **交互文件名与个数**：SadArt=`exp1-4 + mediation`（5 个 faithful）；新论文随交互识别结果定。
- **交互模板**：只有一种模型——faithful（零结果，§0）。两个 faithful 模板按范式选：`faithful.html`（读材料→测量，SadArt）/ `faithful_choice.html`（行为选择，Grisanzio）。（旧 experiential 揭示结果模式已废弃。）
- **render-QA 参数**：chrome 选择器 / 结果信号词 / 双屏频道名（`--interaction-config`），见 render_qa.md。
- **机构色（用户要时）/ stimuli 全局名**：走 tokens.css 与 stimuli 参数槽。

**Grisanzio 自检（案例 B 端到端验证）**：① 单研究 → 判结构走"单研究降级模板"，装配判定表里**不出现"逐实验循环"**，被试段仍是 `.exp-method`（漏斗结构普适）✓。② 结果是"按因变量(效价选择/观看时长)×按分析层级(整体→年龄交互→机制证伪)"展开 → 判定表**加两行新页型**（AIC 模型比较页、机制证伪卡），证明判定表"行可增删"是真支持的，不是 SadArt 四段式硬套 ✓。③ 交互是 faithful（行为选择范式，注入 `faithful_choice.html`，零结果）→ render-QA #1 的结果泄漏检查一律拦截（任何态都不许出现年龄曲线/均值——那些归结果页，且拦截"你像 X 岁组"个体归类桥接）✓。④ 6 作者并列一作 → 作者页 schema 参数化（在 paper_decomposition）+ 引用 DOI 核验门更吃重，但**工序顺序不变**（正确性门照样在末尾）✓。⑤ 文件布局/备份/三层分离/audit 闭环完全不变——这些是工序骨架，与论文范式解耦 ✓。**SadArt→Grisanzio 两点连成的线，确认工序主干普适、判定表行随论文增删、render-QA 走参数。**
