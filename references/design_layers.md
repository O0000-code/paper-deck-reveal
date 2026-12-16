# design_layers — 设计分层与首尾页排版

> 何时读我：要换外观的某一部分（字体、配色、组件库、封面风格）时；做封面与结尾页时。
> 一句话：**现在的外观是一个阶段的选择，不是定式。** 内页用 shadcn / ReUI 的语言，是因为它「严谨客观、干净极简」，适合学术内容；汇报人也明说它有上限（「会稍微空白和简陋和基础款了一点」），以后可能换到更高阶的组件库。为了换得动，各层必须彼此独立。

## 1. 五层，各管一件事

| 层 | 文件 | 现在的选择 | 换它时不该牵动 |
|---|---|---|---|
| **值**（颜色、字号与行高、间距、圆角） | `assets/tokens.css`、`assets/fonts/` | shadcn neutral 灰阶 + Geist；投影尺寸（`design_spec.md` §2） | 组件结构、运行时、示意图 |
| **组件**（卡片、徽章、表格卡、Tab、字段条、步骤……） | `assets/components.css`、`assets/gen-ui.css`、`assets/section_templates.html` | shadcn / ReUI 式：平铺 1 px 边、圆角 14、强调不靠颜色 | 运行时的标记约定 |
| **运行时**（状态、动效、图表、双屏） | `assets/deck_ui.js`、`spring.js`、`motion.css`、`vendor/` | fragment 驱动、弹簧、可打断；shadcn 系图表（`motion_runtime.md`） | 外观：它只读 token，不写死颜色字号 |
| **结构示意图** | `vendor/plotter/` 的画法 + 每篇的生成器 | plotter 制图语言，`currentColor` | 外观：墨色跟着 token 走 |
| **封面与结尾** | `assets/section_templates.html`、`assets/layouts.css`、`assets/components.css` | 纯白底，见 §3 | 正文、分割页与交互 |

**为什么要分**：值和组件分开，换一套组件库的 design token 时只动 `tokens.css` 与字体，组件结构照旧；运行时不写死外观，换了外观动效照样成立；封面与结尾沿用全片的字体和颜色，排版限定在这两种页型内。实测发生过的反面：每页专属的样式全堆在一份 `deck.css` 里（案例 F 结束时 100 KB），里面混着本该是组件的东西，下一份成片一样也拿不走。

**判据**：改一处之前先说它属于哪一层；一次改动跨了两层，先拆开。逐页专属的网格与位置写进这篇的 `deck.css`；会被别的论文用到的，沉淀进组件层（`page_types_and_layout.md` §5）。

## 2. 换一层怎么换

- **换组件库的语言（例如从 shadcn 换到另一套）**：先在 `design_sources/` 里登记新库的原值（字阶、间距、圆角、边、阴影的有无），改 `tokens.css` 与字体；组件层只在结构确实不同的地方改。先拿 4–8 张代表页做探针给汇报人看（`visual_thinking.md` §3）。整体气质大换（不只是换库）时走世界观子系统 `worldviews/_index.md`。
- **换机构色**：只改 `tokens.css` 的三行 `--accent*`（`accent_presets.md`）。
- **新组件**：先找成熟组件的原值，按投影尺寸放大，再加进组件层；不从零试数值。

## 3. 封面与结尾

两页沿用 `tokens.css` 的纯白底色。直接使用 `deck_scaffold.html` 里的两页，或从 `section_templates.html` 取相同骨架。

- 封面 `.cover.pg-cover` 的标题组左对齐，在署名上方的可用区域内垂直居中。场合徽章下放完整英文原题和一句中文题目，底部放汇报人和日期。期刊卷期放基本信息页。
- 结尾 `.closing` 只显示 `h1.th-big` 的 Thank you，沿用封面的左边距，垂直居中。问答速查留在演讲者备注里。

标题跟随翻页的动效由 `page_gsap.js` 处理。演讲者预览、打印及减少动态时直接显示静止版。
