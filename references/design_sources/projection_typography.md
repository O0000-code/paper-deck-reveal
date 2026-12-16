# R10：现代 UI 风格的投影幻灯

核验日期：2026-11-10。目标画布：1280×720；纯黑白灰、平铺、无浮起阴影、无左竖条。

**建议借 Geist 的字体层级、灰阶职责和组件细节，再按投影重新确定信息密度。**公开 keynote 可以提供视觉参照，但本轮没有取得这些品牌的原始幻灯文件，不能把活动网页的 CSS 当作台上幻灯的字号。

以下区分三类结果：**原值**来自官方文档或源码；**换算值**注明画布和计算方法；**本片建议**是从这些原值中选择的适配方案，尚未经实际投影验收。

## 一页结论：建议定下的 8 个数值或做法

| # | 本片建议 | 依据与适用范围 |
|---|---|---|
| 1 | **普通页标题采用 48px / 56px、600；卡片及分组标题采用 24px / 32px、600。** | 都能在 Geist 当前官网 CSS 中找到。中文标题保留这些字号、行高与字重，字距另行处理。 |
| 2 | **标准正文采用 24px / 36px、400；20px 继续作为正文下限。** | Geist 的 Copy 24 是 24/36；20px 下限来自本项目既定要求。内容过多时优先拆页，不新增 14–18px 的正文档。 |
| 3 | **短标签采用 20px / 32px；纯来源、页码可保留 16px / 24px。** | 前者见 Geist Label 20；后者见 TDesign 的 16/24 字阶。影响理解的限定、图例和统计说明仍应达到正文下限。 |
| 4 | **少量关键数字采用 64px / 72px、600；需要纵向比较的数字启用 `tabular-nums`。** | 64/72 见 TDesign；等宽数字见 Ant Design 字体规范。大数字的单位、分母和解释不能一起缩成小字。 |
| 5 | **中文与拉丁文字先用相同名义字号配排；中文保持 `normal` 字距。** | 未找到 PingFang SC 与 Geist／Inter 的官方固定补偿比例。Geist 大标题的负字距只用于独立的拉丁文字部分，不施加到整行中文。 |
| 6 | **采用 12 栏作为对齐骨架，采用 8px 作为布局间距节奏。** | 有品牌演示规范使用 12 栏，也有明确覆盖 presentations 的 8px 网格规范；两者都不是所有幻灯的统一标准。12 栏用于组织半栏、三分栏和主次栏，不要求画出 12 个容器。 |
| 7 | **将“重点、选中、结论”分开表达。** | 重点用字重与近黑文字；选中用更强边框加勾选或明确标签；结论用独立位置、留白，必要时采用深底白字。Geist、Linear、Notion、Apple HIG 均有相应依据，详见第 2 节。 |
| 8 | **标题与页脚采用共享位置；标题区随行数确定，来源与页码留在内容安全区内。** | 没有找到可信的统一标题区高度。reveal.js 的默认 12px 页码属于播放界面细节，不能作为投影来源文字的字号依据。 |

上述字号的原始数值见 [Geist Typography](https://vercel.com/geist/typography)、[本轮官网编译 CSS](https://vercel.com/vc-ap-b3331f/_next/static/immutable/chunks/42q11m-j21x-d.css)、[TDesign 字体 token](https://github.com/Tencent/tdesign-common/blob/develop/style/web/theme/_font.less)；数字排版见 [Ant Design「字体家族」](https://ant.design/docs/spec/font-cn/#字体家族)。字号档是整套系统的候选集合，单页应按内容选择，避免同时展示过多档位。

## 1. 现代 UI 美学的演示与发布实例

### 1.1 品牌实例：可看见什么、哪些数值仍然缺失

下面的“未查到”表示没有取得可复核的幻灯字体声明或原始文件，**不根据视频中可见字面的高度反推 CSS `font-size`**。

| 实例与可见入口 | 对齐、网格、图标与强调 | 字号及标题字距 |
|---|---|---|
| **Vercel Ship 2024 Opening Keynote**：[官方回放页](https://vercel.com/ship/2024/session/opening-keynote)、[设计方项目页](https://basement.studio/showcase/vercel-ship-a-home-for-innovation) | 官方发布封面采用黑白、高对比标题、人物半调图像及分区排列。设计方确认工作包括投影、舞台和现场发布。封面可研究图文分区，但不能据此证明台内文页使用 12 栏。人物与品牌图形承担视觉识别，不是逐条装饰图标。 | 标题／正文／数字／标签的幻灯字号，以及标题字距：**均未查到**。 |
| **Next.js Conf 2024 keynote**：[官方会议页](https://nextjs.org/conf/2024)、[官方录像](https://www.youtube.com/watch?v=19g66ezsKAg)、[设计方项目页](https://basement.studio/showcase/nextjs-conf-raising-the-bar-again) | 可见材料包含代码与产品界面的并排展示。会议发布视觉也使用蓝色，因此不能把整套材料归为纯黑白主题。可借主标题、代码、演示界面的角色分离；未查到固定栏数。 | 四类字号及标题字距：**均未查到**。网页主标题字号不能替代幻灯字号。 |
| **Linear 新 UI 发布与 changelog**：[发布页](https://linear.app/changelog/2024-03-20-new-linear-ui)、[设计团队说明](https://linear.app/now/how-we-redesigned-the-linear-ui) | 文章标题与正文左对齐，产品截图另成完整展示区域。设计团队明确讨论标签、图标和按钮的横纵对齐，以及黑白透明度形成的层级。不是固定尺寸的演示稿，未见公开的 12 栏声明。 | 当前发布页 HTML 可核到标题下间距 **24px**、分享图标 **16×16px**；字号和字距引用变量，本轮未完整解析为数值。**不报告猜测值。** |
| **Apple keynote**：[WWDC25 官方回放](https://developer.apple.com/videos/play/wwdc2025/101/)、[WWDC24 官方发布材料](https://www.apple.com/newsroom/2024/06/wwdc24-highlights/) | 可作为大标题、产品图像、功能总览及图文组合的参照。但这些材料包含彩色图像和界面，不能据此推出 Apple 的纯灰阶幻灯规范。固定网格、图标尺寸及单色强调规则未取得原始规范。 | 四类幻灯字号及标题字距：**均未查到**；没有把 Apple 网站或 HIG 的字号写成 keynote 字号。 |
| **Stripe Sessions 2025 Opening keynote**：[官方页面](https://stripe.com/sessions/2025/opening-keynote) | 官方预览图可见图表和大屏数据展示；发布视觉包含彩色舞台及品牌图形。适合参考数字与图表承担主视觉的方式，不宜整套套入黑白主题。完整视频当前页面要求填写表单，本轮未提交。 | 四类幻灯字号、标题字距及固定栏数：**均未查到**。 |
| **v0 团队公开演讲：Jared Palmer，Ship 2024 的 v0 & AI SDK 部分**：[官方 keynote 页及章节](https://vercel.com/ship/2024/session/opening-keynote)、[独立视频](https://www.youtube.com/watch?v=EG6ByVGvyXA) | 找到了公开演讲入口；官方页面列出 Jared Palmer 及 v0 & AI SDK 章节。未取得独立幻灯源码，不能将演示中的 v0 产品界面当作幻灯版式规范。 | 四类字号及标题字距：**均未查到**。另未找到可确认属于 shadcn 作者本人的公开幻灯源文件。 |

**许可：**以上品牌录像、封面、照片、发布页面及设计案例，均未取得允许复制其代码或素材的开源授权，按专有材料作视觉研究。字体及另列的开源框架遵循各自许可证。

这些实例能支持“如何组织注意力”的研究；目前能直接支持字号、行高、字距复用的证据，主要来自下面的官方设计系统与开源主题。

### 1.2 Geist：当前官网可核到的真实排版数值

Geist 文档说明，其文字类同时设定字号、行高、字距和字重。下表数值来自本轮抓取到的官网编译 CSS，**属于 UI／营销页面字阶，不是 Vercel keynote 的字阶**。[文档 Usage 小节](https://vercel.com/geist/typography) · [编译 CSS：对应 `.text-heading-*`、`.text-copy-*`、`.text-label-*` 选择器](https://vercel.com/vc-ap-b3331f/_next/static/immutable/chunks/42q11m-j21x-d.css)

| 角色 | 字号 | 行高 | 字重 | 明确声明的字距 |
|---|---:|---:|---:|---:|
| Heading 72 | 72px | 72px | 600 | −4.32px，等于 −0.06em |
| Heading 64 | 64px | 64px | 600 | −3.84px，等于 −0.06em |
| Heading 56 | 56px | 56px | 600 | −3.36px，等于 −0.06em |
| Heading 48 | 48px | 56px | 600 | −2.88px，等于 −0.06em |
| Heading 32 | 32px | 40px | 600 | −1.28px，等于 −0.04em |
| Heading 24 | 24px | 32px | 600 | −0.96px，等于 −0.04em |
| Copy 24 | 24px | 36px | 400 | 该规则未单独声明 |
| Copy 20 | 20px | 36px | 400 | 该规则未单独声明 |
| Label 20 | 20px | 32px | 400 | 该规则未单独声明 |
| Label 18 | 18px | 20px | 400 | 该规则未单独声明 |

这里有两个容易误用的细节：

- **`strong` 并非在所有角色里都表示“更粗”。**Copy 中的 `strong` 为 **550**；Heading 24／32 中的 `strong` 则变为 **500**，同时采用次级灰。这对应 Geist 的 Strong 与 Subtle 两种处理，不能只按 HTML 标签名理解。
- **Label 与 Copy 的区别包括行盒用途。**官方将 Label 用于单行及与图标组合，将 Copy 用于多行文字。把网页中的小 Label 放大，并不自动得到适合中文段落的排版。[Geist Typography：Label、Copy](https://vercel.com/geist/typography)

许可方面，Geist 官网设计系统的这些实现没有在本轮取得可复制的开源许可，**这里只引用数值，不复制官网组件代码**。Geist 字体另有 OFL 许可，见第 4 节。

### 1.3 最接近目标的开源主题：Slidev Theme Geist

这是本轮最直接的开源参照：作者明确称它为基于 Vercel 设计系统的 Slidev 主题。源码固定到提交 `80ddb8e8a88ef53d53d074dec7f1ec62c03970a3`，版本为 0.8.1；最后发布记录在 2022 年。它适合作为局部参考，不能当作当前 Vercel 官方主题。[仓库及截图](https://github.com/nico-bachner/slidev-theme-geist) · [在线 demo](https://slidev-theme-geist-demo.vercel.app/1) · [MIT 许可证](https://github.com/nico-bachner/slidev-theme-geist/blob/main/LICENSE)

**换算方法：**

- 本轮 demo HTML 中，画布为 **980×551px**。
- 以下以浏览器根字号 **16px** 为计算条件；这是换算条件，不是本轮成功取得的 computed style 测量。
- `原始 px = rem × 16`；`1280 宽等效值 = 原始 px × 1280 ÷ 980`。
- 在线 demo 的实际屏幕缩放另有 transform，不重复计入上述归一化。

| 项目 | 源码／编译 CSS 原值 | 条件换算为原始 px | 1280 宽等效值 |
|---|---|---:|---:|
| 封面标题 | `3.75rem`，行高 `1` | 60 / 60 | 78.37 / 78.37 |
| 内容页 h1 | `2.25rem`，行高 `2.5rem` | 36 / 40 | 47.02 / 52.24 |
| h2 | `1.875rem`，行高 `2.25rem` | 30 / 36 | 39.18 / 47.02 |
| 封面副标题 | `1.5rem`，行高 `2rem` | 24 / 32 | 31.35 / 41.80 |
| 普通段落 | 继承根字号；行高 `1.625` | 条件值 16 / 26 | 20.90 / 33.96 |
| 表头 | `0.75rem` | 12 | 15.67 |
| 画布内边距 | 上下 `2rem`、左右 `3rem` | 32 / 48 | 41.80 / 62.69 |

来源：[固定提交 `styles/theme.css`，尤其第 59、63–87、123 行](https://github.com/nico-bachner/slidev-theme-geist/blob/80ddb8e8a88ef53d53d074dec7f1ec62c03970a3/styles/theme.css#L59)、[封面布局源码](https://github.com/nico-bachner/slidev-theme-geist/blob/80ddb8e8a88ef53d53d074dec7f1ec62c03970a3/layouts/cover.vue)、[在线 demo 编译 CSS](https://slidev-theme-geist-demo.vercel.app/assets/vendor.7427458a.css)。

其他可复核细节：

| 项目 | 原值或做法 |
|---|---|
| 标题字重 | h1／h2／h3／h4 分别为 **800／700／600／500** |
| 标题字距 | 主题未单独声明负字距 |
| 双栏布局 | 两个等宽栏；源码 `gap-8`，对应 **2rem** |
| 间距 token | **6、12、24、48px** |
| 圆角与边框 | 圆角 **5px**；表头及分隔边 **1px** |
| 浅色模式 | 白底 `#fff`，标题 `#000`，正文 `#444`，强调文字 `#333`，表头底 `#fafafa`，边 `#eaeaea` |
| 图标 | 示例列表使用 emoji；另有键盘按键组件。不是统一的单色线性图标系统 |
| 数字与标签 | 未定义独立的“统计大数字”字阶；表头小字不能直接充当投影标签 |

来源：[主题 CSS](https://github.com/nico-bachner/slidev-theme-geist/blob/80ddb8e8a88ef53d53d074dec7f1ec62c03970a3/styles/theme.css)、[split 布局](https://github.com/nico-bachner/slidev-theme-geist/blob/80ddb8e8a88ef53d53d074dec7f1ec62c03970a3/layouts/split.vue)、[示例内容](https://github.com/nico-bachner/slidev-theme-geist/blob/main/example.md)。

**对本片最有用的是约 47px 的内容页标题、约 21px 的基础正文及明确的灰阶职责。**表头归一后只有约 15.7px，需要重设。主题还保留蓝色链接和其他彩色 token，整包套入不能满足纯黑白灰要求。

另外，这个主题虽然名叫 Geist，在线 demo 的字体栈实际是 `ui-sans-serif, system-ui, -apple-system…`，**没有因此自动使用今天的 Geist 字体**。[demo CSS 的 `html` 声明](https://slidev-theme-geist-demo.vercel.app/assets/vendor.7427458a.css)

### 1.4 reveal.js White／Black 与 Spectacle

#### reveal.js White／Black

这两套主题是简洁、易研究的基础，但没有现成的现代组件层。以下固定到 **5.2.1**。[White 源码](https://github.com/hakimel/reveal.js/blob/5.2.1/css/theme/source/white.scss) · [Black 源码](https://github.com/hakimel/reveal.js/blob/5.2.1/css/theme/source/black.scss) · [MIT 许可证](https://github.com/hakimel/reveal.js/blob/master/LICENSE)

| 项目 | 原值 |
|---|---|
| 基础正文 | **42px**；段落行高 **1.3** |
| h1 | **2.5em = 105px** |
| h2 | **1.6em = 67.2px** |
| h3 | **1.3em = 54.6px** |
| 标题 | 字重 **600**；行高 **1.2**；字距 `normal`；默认转为大写 |
| `small` | **0.6em = 25.2px** |
| White | 白底 `#fff`、文字 `#222` |
| Black | 底 `#191919`、文字 `#fff` |

行高、`small`、表格和强调规则见 [5.2.1 theme template](https://github.com/hakimel/reveal.js/blob/5.2.1/css/theme/template/theme.scss)；标题行高默认值见 [settings.scss](https://github.com/hakimel/reveal.js/blob/5.2.1/css/theme/template/settings.scss)。

默认配置画布是 **960×700**。若只按宽度归一到 1280，正文是 **56px**、h2 是 **89.6px**、h1 是 **140px**；这只是宽度比例计算，原画布纵横比与 1280×720 不同，不能据此整页移植。[Presentation Size](https://revealjs.com/presentation-size/)

对齐与细节方面，列表和表格内容支持左对齐，未强制 12 栏，也没有统一装饰图标系统。White／Black 仍含蓝色链接；模板还给代码块、引用及部分图片框设置阴影。因此可保留放映宿主，另建本片字阶和组件样式。

#### Spectacle

Spectacle 可研究 React 幻灯的布局与主题结构，但本轮核验的默认配色包含粉、黄、蓝，不能作为纯灰阶主题直接使用。[仓库与示例入口](https://github.com/FormidableLabs/spectacle) · [MIT 许可证](https://github.com/FormidableLabs/spectacle/blob/main/LICENSE)

以下数据固定到提交 `494c8b7f3a89f09946ed4130bab394dff356e5ce`：

| 项目 | 原值 | 按宽度归一至 1280 |
|---|---:|---:|
| 画布 | 1366×768 | — |
| h1 token | 72px | 67.47px |
| h2 token | 64px | 59.97px |
| h3 token | 56px | 52.47px |
| 正文 token | 44px | 41.23px |
| 等宽代码 token | 20px | 18.74px |
| 间距数组 | 16、24、32px | — |

换算为 `原值 × 1280 ÷ 1366`。来源：[default-theme.ts 第 4–28 行](https://github.com/FormidableLabs/spectacle/blob/494c8b7f3a89f09946ed4130bab394dff356e5ce/packages/spectacle/src/theme/default-theme.ts#L4)。

Slide 容器采用纵向 flex、内容从顶部开始；默认 padding 使用间距数组索引 `2`，解析后为 **32px**。没有固定 12 栏，也没有独立的数字／标签字阶；默认主题未给出可直接报告的标题字距。[Slide 源码](https://github.com/FormidableLabs/spectacle/blob/494c8b7f3a89f09946ed4130bab394dff356e5ce/packages/spectacle/src/components/slide/slide.tsx)

该项目已有文档字号与源码不一致的公开 issue，因此这里采用固定提交的源码值。[Issue #1332](https://github.com/FormidableLabs/spectacle/issues/1332)

## 2. 只用黑白灰时的强调手段

### 2.1 四套成熟系统的依据

| 系统 | 官方依据或实例 | 对本片的适配 |
|---|---|---|
| **Geist** | 灰阶职责分为：1–3 级组件底、4–6 级边框、7–8 级高对比底、9–10 级文字和图标。边框另分默认、悬停、激活强度。[Colors 对应小节](https://vercel.com/geist/colors) | 重点、当前状态、次级说明各用明确角色；不要把所有强调都做成同一种灰底卡。 |
| **Linear** | 设计团队说明，探索时主要通过黑与白的透明度建立元素层级，并反复调整标签、图标、按钮的横纵对齐。[Appearance、Hierarchy 小节](https://linear.app/now/how-we-redesigned-the-linear-ui) | 借文字与区域的相对亮度、对齐及留白。投影主信息保持充分对比，不照搬近距离界面里的低透明度文字。 |
| **Notion** | 官方明确说明 callout 用来突出特定文字；选择 Default 时为白底浅灰轮廓；图标可以删除。[Callouts → Style your callout](https://www.notion.com/help/customize-and-style-your-content#callouts) | 定义、提示或结论可使用无图标的平面框。图标不是 callout 成立的必要条件。 |
| **Apple HIG** | 原文：“Convey information with more than color alone.” 建议同时使用形状或图标区分功能与状态；也指出小字号采用较粗字重更易读。[Accessibility → Vision](https://developer.apple.com/design/human-interface-guidelines/accessibility#Vision) | 选中加入勾选或明确标签；图表系列同时用线型、标记形状或直接文字区分。 |

**许可：**上述官方设计文档、产品画面与网站实现按专有参考处理；没有因此取得复制其组件实现或品牌素材的授权。

Geist 当前官网还给出了可核对的纯灰原值：浅色模式的主文字为 **HSL(0, 0%, 9%)**，次级文字为 **HSL(0, 0%, 30%)**；默认、悬停、激活边框分别对应灰阶亮度 **92%、79%、66%**。这些是 UI 原值，适合作为职责参照，不构成投影环境的通过标准。[官网基础 CSS：`--ds-gray-*-value`](https://vercel.com/vc-ap-b3331f/_next/static/immutable/chunks/32sjzx2_xsk_o.css)

### 2.2 建议固定的强调词汇

| 要表达的含义 | 主要手段 | 辅助手段 |
|---|---|---|
| **一句话里的重点** | 从常规字重提高到强调字重；采用主文字色 | 保留上下文，不把整段一起加粗 |
| **同组里的当前／选中项** | 更强的完整边框 | 勾选、当前标签或明确文字 |
| **这一页的结论** | 独立位置与足够留白 | 深底白字，或更大的结论文字 |
| **主次关系** | 字号、字重、灰阶与间距形成稳定组合 | 次级内容不同时变得更小、更细、更淡 |
| **数据系列或条件差异** | 实线／虚线、不同标记形状、直接标签 | 灰度作为补充编码 |

其中“用深底白字承载结论”是本片的适配建议：Geist 提供高对比背景这一成熟手段，但没有规定它天然表示“研究结论”。结论语义需要由位置、文字和全片一致的使用方式建立。

精致图标宜承担状态或信息类型识别。Linear 强调图标与标签的精确对齐；Geist 为文字与图标组合提供专门的 Label 行盒。两者都支持先保证对齐与角色，再决定是否加图标。

## 3. 幻灯版式网格、边距、基线与页脚

### 3.1 有原文出处的做法

| 来源 | 原文数值／做法 | 能支持什么 |
|---|---|---|
| **Sonance Slide Decks 品牌页** | **12 栏**；最小边距 **80px**；左对齐或居中；标题 **72–96pt**、正文 **24–32pt**、标签 **14–18pt**。[Design Guidelines](https://brand.sonance.com/templates/slide-decks) | 确有品牌演示规范采用 12 栏。但页面没有明确这些 px 对应的原生幻灯宽度，不能直接把 80px 缩放到本片。 |
| **confirm IT 品牌手册** | 明确覆盖 documents、presentations、websites；采用 **2x 分割**和 **8px mini-unit**。[Layout & grid](https://handbook.confirm.ch/corporate-identity/design/layout.html) | 幻灯可以与其他发布物共享间距节奏；不意味着每行文字基线都必须落在 8px 倍数上。 |
| **Slidev Theme Geist** | 内边距上下 **2rem**、左右 **3rem**；双栏布局；主题间距 **6／12／24／48px**。[theme.css](https://github.com/nico-bachner/slidev-theme-geist/blob/80ddb8e8a88ef53d53d074dec7f1ec62c03970a3/styles/theme.css#L12) | 提供可复核的近 Vercel 风格实例。归一化结果见第 1.3 节。 |
| **reveal.js** | 默认画布 **960×700**、`margin: 0.04`，默认垂直居中可关闭。[Presentation Size](https://revealjs.com/presentation-size/) | `margin` 是放映缩放配置，不能直接解释成“内容区四边各留 4% CSS padding”。 |
| **Slidev 官方定位示例** | 固定尺寸画布；左下页脚示例使用 **left 30px、bottom 30px**。[FAQ → Positioning](https://docs-legacy.sli.dev/guide/faq#positioning) | 页脚可以在逻辑画布内统一定位，但示例值不是通用品牌规范。 |

许可：Slidev 主题及 reveal.js 为 MIT；Sonance、confirm IT 页面未在本轮确认可复制的开放许可，按专有参考处理。

confirm IT 另有专门的 Slides 字阶：章节标题 **128/128**、主标题 **80/120**、正文 **40/60**、边注 **20/32**。但其 Slides 列没有明确标注单位或画布尺寸，故这里只保留原表数值，**不擅自称为 px，也不换算成 1280 宽**。[Typography → Font sizes and spacing](https://handbook.confirm.ch/corporate-identity/design/typography.html#font-sizes-and-spacing)

### 3.2 12 栏与基线在本片中的用途

12 栏适合统一以下关系：

- **6＋6**：两个条件、两个解释或两组结果。
- **8＋4**：主要证据与辅助说明。
- **4＋4＋4**：三个并列对象。
- **整栏贯通**：标题、图表、结论与来源共享左右边缘。

这些是布局选择。12 栏本身不决定字号、卡片数量或内容密度。

**布局网格与文字基线应分别管理。**8px 可以约束区块间距；文字行盒仍按选定字阶执行。例如 Geist Copy 24 的行高是 36px，不能为了使每行都成为 8 的整数倍而声称其官方行高是 32px 或 40px。

普通 section 的基础内边距为上下 **64px**、左右 **104px**，见 [theme.css](../../assets/theme.css)。这是比较的起点，实际版面还要通过浏览器测量。

### 3.3 标题区与页脚

**没有查到成熟系统共同采用的固定标题区高度。**可复用的做法是固定标题起点、明确允许的标题行数，并让正文从一致的位置开始。标题区应容纳真实行盒；一行与两行标题不能在不说明的情况下共用同一个硬高度。

页脚则有两个不同层次：

| 类型 | 已核到的实例 | 本片处理建议 |
|---|---|---|
| **播放界面页码** | reveal.js 默认右 **8px**、底 **8px**、字号 **12px**、行高 **1**、padding **5px**。[`reveal.scss` 的 SLIDE NUMBER](https://github.com/hakimel/reveal.js/blob/5.2.1/css/reveal.scss) | 这是播放界面的默认样式，不能作为研究来源文字的阅读字号。 |
| **画布内来源／章节／页码** | Slidev 官方有左下定位示例，但没有统一内容规范 | 来源或章节放左侧、页码放右侧，均与内容安全区对齐；16/24 只用于辅助信息。 |

如果来源文字同时包含“仅适用于某条件”“探索性分析”等影响结论的限定，这部分应进入正文或图注的主要阅读层，达到本片正文下限。

## 4. 中文与英文混排

### 4.1 成熟中文 UI 系统的原始字号与行高

| 系统 | 字号／行高原值 | 字体、字重及其他规定 |
|---|---|---|
| **Ant Design** | 主字号 **14px**，对应行高 **22px** | 官方依据明确是约 **50cm** 的电脑显示器阅读。通常使用 **400／500**，英文加粗采用 **600**；一般系统字阶建议控制在 **3–5 种**，展示型页面除外。[字体规范](https://ant.design/docs/spec/font-cn/) |
| **TDesign** | **12/20、14/22、16/24、18/26、20/28、24/32、28/36、36/44、48/56、64/72px** | 字体 token 为 PingFang SC、Microsoft YaHei、Arial Regular；标题及展示类组合 token 使用 **600**。[`_font.less`：字体大小、行高与组合 token](https://github.com/Tencent/tdesign-common/blob/develop/style/web/theme/_font.less) |
| **Arco：设计文档** | 主字号 **14px**；默认行高 **1.4** | 中文 Mac 字体为 PingFang SC；文档中的英文字体为 Nunito。相邻字阶建议差 **2–4px**，系统通常选 **3–5 种**；常规字重 **400／500**，英文或数字强调 **600**。[样式指南 → 文字](https://arco.design/docs/spec/style-guideline) |
| **Arco：当前源码** | 主字号 **14px**；基础行高 **1.5715**，乘积约为 **22px** | 当前字体栈以 **Inter** 开始，包含 PingFang SC。与上述设计文档存在差异，应分别记录。[`default.less`](https://github.com/arco-design/arco-design/blob/main/components/style/theme/default.less) |
| **Semi Design** | **12/16、14/20、16/22、18/24、20/28、24/32、28/40、32/44px** | 字体栈以 **Inter** 开始，包含 PingFang SC。字号与行高在源码中绑定。[字号变量](https://github.com/DouyinFE/semi-design/blob/main/packages/semi-theme-default/scss/variables.scss) · [行高 mixin](https://github.com/DouyinFE/semi-design/blob/main/packages/semi-theme-default/scss/_font.scss) |

代码许可分别为：[Ant Design MIT](https://github.com/ant-design/ant-design/blob/master/LICENSE)、[TDesign MIT](https://github.com/Tencent/tdesign-common/blob/develop/LICENSE)、[Arco MIT](https://github.com/arco-design/arco-design/blob/master/LICENSE)、[Semi MIT](https://github.com/DouyinFE/semi-design/blob/main/LICENSE)。品牌图形和另行引入的字体不自动继承组件代码许可证。

这里能直接借用的是**稳定的字阶、行高配对和少量字重**。14px 等 UI 主字号的使用场景是近距离屏幕，不提供投影可读性的保证。

### 4.2 PingFang SC 与 Geist／Inter 的字号配平

**未找到官方规定的固定比例。**现有一手材料没有支持以下通则：

- PingFang SC 必须比 Inter 小某个百分比；
- Geist 必须比中文大固定若干 px；
- 所有中英混排都要固定上移或下移。

Arco 当前源码、Semi 默认字体栈都提供了 **Inter＋系统字体＋PingFang SC** 的实际组合，但这些声明没有配套给出一套固定的中英字号补偿。

因此本片建议：

1. 先采用同一名义字号、同一行高配排。
2. 正文保持共同基线，不先增加整体偏移。
3. 用实际内容检查汉字、英文小写、百分号、括号及统计符号。
4. 只对已确认的局部问题修正，并记录到对应文字角色。

### 4.3 中文是否使用负字距

**本轮没有找到上述中文系统要求通用中文正文或标题采用负字距的官方数值。**Geist 的负字距则有明确的拉丁文字实例：48px 标题为 −2.88px，32px 标题为 −1.28px。

本片应将两种处理分开：

- 中文段落与中文标题保持 `normal`。
- 独立英文大标题采用所选字体的适用字距。
- 中英混排标题若采用 Geist 的紧字距，应在拉丁文字部分单独设置，避免继承到汉字。

Inter 作者也提供过 Dynamic Metrics，公式系数为 **a = −0.0223、b = 0.185、c = −0.1745**，按字号计算 tracking。该资料位于 **Inter v3 历史站点**，可以证明拉丁字体存在字号相关的字距设计，但不能直接当作当前 Inter、Geist 或中文的统一规则。[Inter v3 Dynamic Metrics](https://d.rsms.me/inter-website/v3/dynmetrics/)

### 4.4 行高、标点与数字

Arco 官方指出，中文字符较密实且高度接近，通常需要比西文更大的行间空间；其文字说明提及中文行高可能达到字号的 **1.5–2 倍**。这属于指导范围，不能替代各角色的具体值。[Arco 样式指南 → 行高](https://arco.design/docs/spec/style-guideline)

对本片建议采用：

| 内容 | 建议配对 | 选择依据 |
|---|---|---|
| 多行正文 | **24/36px** | Geist Copy 24 原值，比例 1.5 |
| 短小标题 | **24/32px** | Geist 与 TDesign 均有对应字阶 |
| 页面标题 | **48/56px** | Geist Heading 48 原值；中文取消其拉丁负字距 |
| 关键数字 | **64/72px** | TDesign display-large 原值 |
| 辅助来源 | **16/24px** | TDesign body-large 原值；限辅助信息 |

Arco 的中英文排版规则还明确要求：中英文之间加空格、中文与数量数字之间加空格、全角标点与英文或数字之间不加空格。数字与百分号等符号的组合应按相应规则处理，不用 `letter-spacing` 模拟语义空格。[Arco「中英文排版规则」「数字」](https://arco.design/docs/spec/style-guideline)

### 4.5 字体许可与离线使用

- **Geist：SIL Open Font License 1.1。**可按许可证随离线成片分发字体文件，并保留许可文本。[官方 OFL](https://github.com/vercel/geist-font/blob/main/OFL.txt)
- **Inter：SIL Open Font License 1.1。**同样可按许可证随包使用。[官方 LICENSE](https://github.com/rsms/inter/blob/master/LICENSE.txt)
- **PingFang SC：系统专有字体。**本轮未取得可随成片分发字体文件的授权；继续通过系统调用，不能把“Mac 上已经安装”视为取得分发授权。

Semi 官方特别说明，默认英文字体 Inter **需要业务自行引入**。字体栈中写了 `Inter`，不代表字体文件已经加载；Arco 或本片的字体声明也应作同样检查。[Semi Tokens → 字体](https://semi.design/zh-CN/basic/tokens)

## 没查到的

1. **Vercel Ship、Next.js Conf、Apple keynote、Stripe Sessions 原始幻灯的完整字号表。**标题、正文、数字、标签字号与标题字距均未取得可复核的源文件证据。公开视频、封面与网页存在，但不能替代这些数据。
2. **可确认属于 shadcn 作者本人的公开幻灯源码。**已找到 v0 团队的公开演讲入口，未取得其独立幻灯源文件。
3. **Linear 发布幻灯的数值化设计规范。**其 changelog 与设计文章可读；本轮核到部分页面间距和图标尺寸，未完整解析其字号变量，也没有将网页值冒充幻灯值。
4. **统一的幻灯标题区高度、页脚字号或“所有现代演示都用 12 栏”的依据。**现有来源展示了多种做法，无法据此建立统一行业数值。
5. **PingFang SC 与 Geist／Inter 的官方固定配平比例、中文负字距与基线偏移值。**本片应从同名义字号、共同基线和中文正常字距开始验证。
6. **这些选值在实际会场的可读性结论。**本轮浏览器宿主不可用，动态样式测量未成功完成，也未进行真人投影验收。报告中的精确值来自文档、源码及明确条件下的比例计算，没有使用字面像素高度冒充字号。
