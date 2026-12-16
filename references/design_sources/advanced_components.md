# R9：shadcn 生态的进阶组件

核对日期：2026-11-10。适用目标：1280×720 中文投影幻灯，纯黑白灰、平铺、无浮起阴影、无装饰性左竖条。

## 一页结论：最值得借的 8 件事

| 信息形态 | 优先借谁 | 最值得借的细节 |
|---|---|---|
| 数字指标卡 | ReUI Stat Trend | 主数字同时使用 `tracking-tight`＝**−0.025em** 和 `tabular-nums`；说明行中的对照值也单独强调 |
| 带外框表格 | Origin Card Table | **1px 外边框＋8px 圆角＋裁切溢出**，完整组织表头、数据体和合计行 |
| 键值列表 | Intelligo Property List | 三等分网格中，标签跨一列、值跨两列，间隙 **16px**；说明、日期、数字、缺失值分别处理 |
| 时间线／步骤条 | Origin Timeline／ReUI Stepper | 时间线为 **16px 节点＋2px 连线**；步骤条为 **24px 节点**，事件与操作阶段采用不同几何 |
| 提示块 | ReUI Alert | 图标与文字分列，标题、正文从同一列起笔；无需增加左竖条 |
| 人物信息 | Untitled AvatarLabelGroup | **32／40／48px** 头像对应成套文字尺寸，头像与文字间 **8px** |
| 比较矩阵 | Tremor Pricing 08 | **20px 勾／减号**、分组标题、行标题、文本值与无障碍说明一起处理 |
| 徽章／小节标题 | Untitled UI | 小字、内边距、图标成套配对；其 `text-xs` 实际为 **12px／18px**，标题与说明可只隔 **2px** |

以上是根据源码作出的设计选择，未经过投影实测。

投影版的实现见 [components.css](../../assets/components.css) 与 [tokens.css](../../assets/tokens.css)。下面的网页组件主要供结构与细节参考，最终字号以随包的投影规范为准。

| 迁移状态 | 本轮判断 |
|---|---|
| 保留本地设置 | 现有投影字号，以及已经明确的提示块内边距等参数 |
| 可采用的结构原则 | 数值与单位分槽、按数据性质选择对齐、数字使用等宽数字特性、标题与说明分槽 |
| 需要调整 | 彩色映射为既有黑白灰 token；去掉模糊阴影；必需信息移出 hover、截断和折叠 |
| 仍需试排 | 拟新增或替换的节点、图标、连线、圆角与内边距；不按字号比例自动等比放大 |

**数值口径：**

- 下文 `F/L` 表示字号／行高；px 换算按 `1rem = 16px`。
- 数值由组件源码、仓库主题和 Tailwind 定义展开；没有把截图目测值当作源码值。
- 表格的 `h-*` 是 CSS 声明高度，内容较多时仍可增高；按文字与内边距相加的数值另标“估算”。
- 未显式设置的字重、字距或单位样式，写“继承／未设置”，不自行补值。
- Tailwind v4 的 `rounded-full` 是 `border-radius: calc(infinity * 1px)`；Tremor 所用 v3 中为 `9999px`。[v4 定义][tw-radius] · [v3 标度][tw3]
- 原站彩色值照实记录，移植时再改成黑白灰。代码许可不自动覆盖照片、商标、字体等资产。

---

## 1. 数字指标卡

### 1.1 ReUI Stat Trend：数字排版首选

源码：[registry-reui/bases/radix/components/card/c-card-15.tsx][r-stat]，许可：[MIT][r-license]。外壳补查 [Vega 样式][r-vega]，颜色补查 [globals.css][r-theme]，变化标签补查 [badge.tsx][r-badge]。以下固定为**浅色 Vega 主题**。

| Slot | 原类名／声明 | 展开值 |
|---|---|---|
| 外壳 | `rounded-xl`、`--card-spacing: --spacing(6)` | 圆角 **14px**：基础半径 10px＋4px；上下内边距 **24px**，内容左右内边距 **24px** |
| 内容分区 | `flex flex-col gap-5` | 区块间 **20px** |
| 标签 | `text-sm font-medium text-muted-foreground` | **14/20px，500**；`oklch(0.556 0 0)` |
| 主数字 | `text-2xl font-medium tracking-tight tabular-nums` | **24/32px，500**；字距 **−0.025em＝−0.6px**；`font-variant-numeric: tabular-nums` |
| 主数字颜色 | `text-foreground` | `oklch(0.145 0 0)` |
| 数字与变化值 | `flex items-center gap-2.5` | **居中对齐**，间 **10px**；这里没有使用 baseline |
| 变化徽章 | 默认 `h-5 px-1.25 py-0.5 text-xs gap-1` | 声明高 **20px**；左右 **5px**、上下 **2px**；**12/16px，500**；间隙 **4px**；Vega 下圆角 **6px** |
| 徽章箭头 | 默认 SVG `size-3` | **12×12px**，无独立底色方块 |
| 说明行 | `text-xs text-muted-foreground` | **12/16px**，字重继承；对照值另设 **500＋tabular-nums＋主文字色** |
| 说明组间距 | `space-y-2.5` | 各子项之间 **10px**；其中包含分隔线 |
| 单位 | 值为 `$12.4k` | 整个字符串共用主数字样式，**没有独立单位 slot** |

正向徽章原色为：

- 底色：`emerald-500` 的 **10%**；
- 边框：同色的 **15%**；
- 文字：`emerald-900`；
- 两个原色分别为 `oklch(0.696 0.17 162.48)`、`oklch(0.378 0.077 168.94)`。[颜色定义][tw4]

**比基础款多做了什么：**数字字距、等宽数字、变化标签和对照数字各有明确角色。精致感来自比较关系已经排好，而非增加装饰。

原 Card 同时带细边界环和微阴影。平铺移植时应去掉有偏移、模糊的阴影，保留边界。当前 44px 数字若采用 −0.025em，字距为 **−1.1px**，比当前 −0.02em 再紧 **0.22px**；这只是可试选项，本轮未改成片。

### 1.2 Tremor KPI 24：图标容器与次级明细

源码：[src/content/components/kpi-cards/kpi-card-24.tsx][t-kpi24]，许可：[MIT][t-license]。这里及下文 Tremor 数值均取 **tremor-blocks 仓库及其本仓库组件**，不混用其他 Tremor 仓库的许可。

| Slot | 原类名 | 展开值 |
|---|---|---|
| 标签 | `text-sm font-semibold text-gray-500` | **14/20px，600，#6b7280** |
| 标签内部 | `gap-2` | 图标容器与标签间 **8px** |
| 图标 | `size-5 shrink-0` | **20×20px**，继承标签色 |
| 图标容器 | `rounded-md p-1.5 ring-1 ring-black/5 shadow` | 圆角 **6px**；内边距 **6px**；内容加 padding 后为 **32×32px**；无独立背景；**1px、黑色 5%** 的环，另有阴影 |
| 主数字 | `mt-3 text-3xl font-semibold text-gray-900` | 上距 **12px**；**30/36px，600，#111827** |
| 数字与变化值 | `items-baseline space-x-2.5` | **基线对齐**，间 **10px** |
| 变化值 | `text-sm font-medium` | **14/20px，500**；正向 **#047857**，负向 **#b91c1c**；无底色 |
| 明细区 | `mt-5 flex flex-col gap-3` | 上距 **20px**，行间 **12px** |
| 明细标签／值 | `text-sm`；值另加 `font-medium` | 标签 **14/20px、#4b5563**；值 **14/20px、500、#111827** |
| 外 Card | `rounded-lg border p-6` | 圆角 **8px**，内边距 **24px**，边框 **1px #e5e7eb**；原有 `shadow-sm` |

该例**没有** `tabular-nums` 或 tracking 工具；货币、百分号也没有单独字号。

**比基础款多做了什么：**补齐“图标—主值—变化—明细”四层。但彩色变化值、图标阴影和外卡阴影都需要按本片约束处理。[Card 实现][t-card]

### 1.3 Tremor Pricing 08：数值与单位分槽的补例

源码：[src/content/components/pricing-sections/pricing-section-08.tsx，L286–304][t-price-value]，许可：[MIT][t-license]。

这是价格指标排版，可借其单位关系：

| Slot | 类名 | 展开值 |
|---|---|---|
| 标签 | `text-sm font-semibold` | **14/20px，600，#111827** |
| 标签到数值 | `mt-3` | **12px** |
| 主值 | `text-5xl font-semibold tabular-nums` | **48/48px，600**；等宽数字；未设 tracking |
| 单位区 | `text-xs text-gray-600` | **12/16px，#4b5563**；两行 `per user / per month`，字重继承 |
| 数值与单位 | `items-center gap-x-3` | 居中对齐，间 **12px** |
| 说明 | `mt-6 text-sm leading-6` | 上距 **24px**；**14/24px，#4b5563** |

**比基础款多做了什么：**主值与计量口径真正分成两个 slot。可用于样本数、时长等，但应保留论文原单位与统计含义。

---

## 2. 数据表，尤其是带外框的组件式表格

### 2.1 Origin Card Table：外框首选

实例：[apps/origin/registry/default/components/comp-473.tsx][o-cardtable]；基础实现：[apps/origin/registry/default/ui/table.tsx][o-table]；许可：[MIT][o-license]。

| 部位 | 类名 | 展开值 |
|---|---|---|
| 外容器 | `overflow-hidden rounded-md border bg-background` | **8px 圆角、1px 外边框、白底、裁切溢出** |
| 表头 | `h-11`＋基础 `px-3 text-sm font-medium` | 声明高 **44px**；左右 **12px**；**14/20px，500** |
| 表头颜色 | `text-muted-foreground` | `oklch(0.552 0.016 285.938)` |
| 表头底色／大小写 | 无底色覆盖，无 `uppercase` | 白色宿主底；显示原始大小写 |
| 正文单元格 | `p-3`，表格 `text-sm` | 四边 **12px**；**14/20px** |
| 正文行高 | 未设固定高度 | 单行文字＋上下 padding 为 **44px 内容估算**，分隔线与 table 布局另计 |
| 行分隔 | `border-b` | **1px**；最后一行取消底边 |
| 首个数据列 | `font-medium` | **500**；前面的复选框列不算名称数据列 |
| 数字列 | 表头和单元格均 `text-right` | 右对齐；**没有自动 tabular-nums** |
| 合计行 | `font-medium`、`bg-transparent` | **500**，透明底，顶部 **1px** 分隔 |

Origin 此快照的：

- `--radius = 0.625rem = 10px`，所以 `rounded-md = 10−2 = 8px`；
- 边色为 `oklch(0.92 0.004 286.32)`；
- 正文为 `oklch(0.141 0.005 285.823)`。[主题原文][o-theme]

**比基础款多做了什么：**明确补上了外边界、圆角裁切、表头密度、数字对齐与合计行。当前本地表格缺少统一外框，这是最直接可借的变化。

### 2.2 Origin Dense Table：灰表头与紧凑密度

源码：[apps/origin/registry/default/components/comp-471.tsx][o-dense]；许可：[MIT][o-license]。

沿用 **8px 圆角＋1px 外边框**，变化如下：

| 部位 | 原类名 | 展开值 |
|---|---|---|
| 表头底色 | `bg-muted/50` | `oklch(0.967 0.001 286.375)` 的 **50%**；不是最终合成 hex |
| 表头尺寸 | `h-9 py-2`，基础 `px-3` | 声明高 **36px**；上下 **8px**，左右 **12px** |
| 表头文字 | 基础 `text-sm font-medium` | **14/20px，500**；无 uppercase |
| 正文 | `py-2`，基础左右 `12px` | 上下 **8px**；单行内容估算 **36px**，未设固定行高 |
| 首列 | `font-medium` | **500** |
| 数字字段 | 该演示没有另设对齐 | 年份、版本等仍左对齐 |

**比基础款多做了什么：**把“表头分区”与“紧凑密度”作为明确变体。八列密表适合网页；投影主要借外壳和表头底色，不照搬信息量。

### 2.3 Untitled UI TableCard：标题、表格与密度一起管理

源码：[components/application/table/table.tsx][u-table]；主题：[styles/theme.css][u-theme]；许可：[MIT][u-license]。

| 部位 | 类名／实现 | 展开值 |
|---|---|---|
| 外壳 | `overflow-hidden rounded-xl bg-primary ring-1 ring-secondary` | **12px 圆角、白底、1px neutral-200 环** |
| 原阴影 | `shadow-xs` | `0px 1px 2px rgba(0,0,0,0.05)` |
| 表头底色 | `bg-secondary` | `oklch(98.5% 0 none)` |
| 表头高度 | `sm: h-9`／`md: h-11` | **36px／44px** |
| 表头 padding | `px-6 py-2` | 左右 **24px**，上下 **8px** |
| 表头标签 | `text-xs font-semibold text-quaternary` | **12/18px，600**；`oklch(55.6% 0 none)`；无 uppercase |
| 表头图标 | 排序 `size-3`；帮助 `size-4`；`gap-1` | **12px／16px**；间隙 **4px** |
| 正文行 | `sm: h-14`／`md: h-18` | 声明高度 **56px／72px** |
| 正文 padding | sm `px-5 py-3`；md `px-6 py-4` | sm：左右 **20px**、上下 **12px**；md：左右 **24px**、上下 **16px** |
| 正文文字 | `text-sm text-tertiary` | **14/20px**；`oklch(43.9% 0 none)` |
| 分隔线 | th／td 的 `after:h-px` | **1px neutral-200**；末行隐藏 |
| 首列／数字列 | 基础组件不强制 | 按子内容设置强调和对齐 |

源码注释明确说明：用伪元素画线，是为了**不让分隔线占据布局空间**。

**比基础款多做了什么：**将标题、数量、说明、操作区与数据体组成完整容器，并同步控制行和单元格密度。

平铺移植应保留边界环、去掉模糊阴影。直接写 `box-shadow: none` 会把 ring 也抹掉；也可以改用实际的 1px border。

---

## 3. 描述列表／键值列表

### 3.1 Intelligo Property List：本轮最完整的源码补充

源码：[packages/registry/base/ui/property-list/property-list.tsx][i-property]；主题：[apps/app/app/globals.css][i-theme]；许可：[Apache-2.0][i-license]。

| Slot | 类名／实现 | 展开值 |
|---|---|---|
| 列表语义 | `dl → div → dt＋dd` | 保留真实键值关系 |
| 分隔线 | `divide-y` | **1px**；`oklch(0.15 0 0 / 8%)` |
| 行内边距 | `py-2.5` | 上下 **10px** |
| 窄屏排列 | `grid gap-1` | 标签和值纵向排列，间 **4px** |
| sm 起排列 | `sm:grid-cols-3 sm:gap-4`；值 `sm:col-span-2` | 标签跨一列、值跨两列，间隙 **16px**；不等于两个盒子的实际宽度严格为 1∶2 |
| 标签 | `text-sm text-muted-foreground` | **14/20px**，字重继承；`oklch(0.5 0 0)` |
| 值 | `text-sm` | **14/20px**，字重继承；`oklch(0.15 0 0)` |
| 说明 | `mt-0.5 text-xs text-muted-foreground` | 上距 **2px**；**12/16px** |
| 编号／代码 | 可选 `font-mono text-xs` | 等宽字体，**12/16px** |
| 数字与日期 | `tabular-nums`＋`Intl` 格式化 | 独立处理数字、日期格式 |
| 长值 | `min-w-0 break-words` | 允许列收缩和长值换行 |
| 数组 chip | `rounded-md border bg-muted/40 px-1.5 text-xs` | 圆角 **6.4px＝8px×0.8**；边 **1px**；底色 `oklch(0.97 0 0 / 40%)`；横 padding **6px**；**12/16px** |
| chip 之间 | `gap-1` | **4px** |

**比基础款多做了什么：**说明行、长值、数字日期、数组和嵌套对象都已有处理，不只排出两列。

两个边界需要保留：

- 默认 `collapseEmpty=true`，会折叠空字段。研究汇报应显式展示“未报告／未提供”等证据状态。
- [官网目前写有 “No live demo yet”][i-doc]，这里推荐的是源码结构，没有把它当成已验证的视觉成品。

当前本地键值组件已包含 **18px 标签、20px 值、16px 列间距和上距 2px 的说明行**。可进一步借的是格式处理与缺失证据规则，文字不必降到 14px。

---

## 4. 时间线／步骤条

### 4.1 Origin Timeline：事件时间线

实例：[apps/origin/registry/default/components/comp-530.tsx][o-timeline-example]；实现：[apps/origin/registry/default/ui/timeline.tsx][o-timeline]；许可：[MIT][o-license]。

| Slot | 原类名 | 展开值 |
|---|---|---|
| 节点 | `size-4 rounded-full border-2` | **16×16px、2px 描边**；圆角 `calc(infinity * 1px)` |
| 未完成节点 | `border-primary/20` | primary 的 **20%** |
| 完成节点 | `border-primary` | 原 primary：`oklch(0.21 0.006 285.885)` |
| 连线 | 横 `h-0.5`／竖 `w-0.5` | 厚 **2px**；底色 primary 的 **10%**，完成段变 primary |
| 日期 | `text-xs font-medium mb-1` | **12/16px，500**；下距 **4px**；muted 色 |
| 标题 | `text-sm font-medium` | **14/20px，500**；正文主色 |
| 说明 | `text-sm text-muted-foreground` | **14/20px**，字重继承 |
| 条目内层级 | `gap-0.5` | **2px** |
| 竖排条目 | `ms-8 not-last:pb-12` | 左侧空间 **32px**；非末项底部 padding **48px** |
| 横排条目 | `mt-8 not-last:pe-8` | 顶部空间 **32px**；非末项右侧空间 **32px** |

连接几何的原值是：

- 横排：`width: calc(100% - 20px)`、`top: -24px`、`translateX(18px)`、`translateY(-50%)`；
- 竖排：`height: calc(100% - 20px)`、`left: -24px`、`translateY(18px)`、`translateX(-50%)`；
- **长度表达式中的 100%** 相对于 `position: relative` 的 `TimelineItem` 包含块；变换中的 −50% 则相对于被变换元素自身；
- 另一定位轴依赖布局静态位置，应连同条目结构参考；最后一项隐藏连线。

实例还给标题增加了 `-mt-0.5`＝**−2px** 的光学上移。

**比基础款多做了什么：**日期、标题、正文、节点和连线分别管理。当前本地节点为 10px、连线 1px；源例分别增加 **6px、1px**，但网页 14px 标签不应直接搬进投影。

### 4.2 ReUI Stepper：有状态的阶段

实例：[registry-reui/bases/radix/components/stepper/c-stepper-1.tsx][r-stepper-example]；实现：[registry-reui/bases/radix/reui/stepper.tsx][r-stepper]；许可：[MIT][r-license]。

| Slot | 展开值 |
|---|---|
| 节点 | `size-6`＝**24×24px**；完全圆角；数字 `text-xs`＝**12/16px** |
| 未激活 | 背景 `oklch(0.97 0 0)`，文字 `oklch(0.205 0 0)` |
| 激活／完成 | 背景 `oklch(0.205 0 0)`，文字 `oklch(0.985 0 0)` |
| 节点与标签 | `gap-2.5`＝**10px** |
| 横线 | `h-0.5`＝**2px**，`m-0.5`＝外 margin **2px** |
| 竖线 | 宽 **2px**、高 **48px** |
| 标题 | `text-sm leading-none font-medium`＝**14/14px，500** |
| 说明 | `text-sm text-muted-foreground`＝**14/20px** |

最简实例只显示数字；标题和说明是另外提供的组合 slot。

**比基础款多做了什么：**补齐 active／completed／inactive、键盘焦点和面板关系。静态实验流程可借几何，实际可切换的实验演示再采用完整交互。

---

## 5. 提示块

### 5.1 ReUI Alert：图标列与文字列

源码：[registry-reui/bases/radix/reui/alert.tsx][r-alert]；许可：[MIT][r-license]；固定浅色 Vega 主题。

| Slot | 原类名／声明 | 展开值 |
|---|---|---|
| 容器 | `px-3 py-2.5 border` | 左右 **12px**、上下 **10px**；边 **1px** |
| 圆角／颜色 | Vega `rounded-lg`，默认 variant | 圆角 **10px**；白底；边 `oklch(0.922 0 0)`；无浮起阴影 |
| 有图标时的列 | `grid-cols-[calc(var(--spacing)*3)_1fr]` | **12px＋1fr** |
| 图标 | 默认 SVG `size-4` | **16×16px**；比其占用列宽大 **4px**，不能把图标列记成 16px |
| 列／行间距 | `gap-x-2.5 gap-y-0.5` | 横 **10px**，纵 **2px** |
| 标题 | `col-start-2 font-medium tracking-tight` | **14/20px，500**；字距 **−0.025em＝−0.35px**；最小高 **16px** |
| 正文 | `col-start-2 text-sm text-muted-foreground` | **14px**；内部段落 `leading-relaxed: 1.625`，即 **22.75px** 行高 |
| 图标光学校正 | 标题＋正文同时存在时 `translate-y-0.5` | 下移 **2px** |

标题与正文都从第二列起笔。原标题还有 `line-clamp-1`，长研究结论不宜照搬。

**比基础款多做了什么：**进一步拆出 Action，并细化图标列、正文列和多行对齐。投影适配仍保留现有 **20px 正文、上下 16px／左右 24px** 的提示块内边距。

### 5.2 Tremor Neutral Callout：无边框灰底

源码：[src/components/Callout.tsx][t-callout]；许可：[MIT][t-license]。

| Slot | 类名 | 展开值 |
|---|---|---|
| 容器 | `rounded-md p-4 text-sm` | 圆角 **6px**，内边距 **16px**，**14/20px** |
| neutral 颜色 | `bg-gray-100 text-gray-900` | 底 **#f3f4f6**，字 **#111827** |
| 标题 | `font-semibold` | **600** |
| 图标分支 | `mr-1.5 h-5 w-5 shrink-0` | **20×20px**，右 margin **6px** |
| 标题行 | `flex items-start` | 顶端对齐 |
| 正文 | 有 children 时 `mt-2` | 上距 **8px**；从容器左边起笔，不缩进到标题文字下 |
| 边界 | 无 border、无左竖条 | 由灰底形成提示区域 |

**比基础款多做了什么：**提供无需描边的中性提示变体。它与上例的主要差别是正文起笔位置，组件系统应选定一种。

---

## 6. 人物卡／团队成员列表

### 6.1 Untitled AvatarLabelGroup：紧凑人物条目首选

源码：[components/base/avatar/avatar-label-group.tsx][u-avatar-group]、[components/base/avatar/avatar.tsx][u-avatar]；许可：[MIT][u-license]。

| 尺寸 | 头像 | 姓名 | 职务／次行 |
|---|---:|---|---|
| sm | **32px** | **14/20px，600** | **12/18px**，字重继承 |
| md | **40px** | **14/20px，600** | **14/20px**，字重继承 |
| lg | **48px** | **16/24px，600** | **16/24px**，字重继承 |

共同设置：

- `gap-2`：头像与文字间 **8px**，垂直居中；
- 两行文字未另外增加 margin；
- 姓名：`neutral-900`＝`oklch(20.5% 0 none)`；
- 次行：`neutral-600`＝`oklch(43.9% 0 none)`；
- 头像默认圆形：`rounded-full`；
- 文本组 `min-w-0`，次行 `truncate`。

**比基础款多做了什么：**将头像、姓名和职务／邮箱作为完整条目，基础 Avatar 本身只处理头像。

投影可借 40／48px 头像与两行分工；需要读出的职务不能因 `truncate` 而消失。

### 6.2 Tremor Grid List 01：卡片中的人物行

源码：[src/content/components/grid-lists/grid-list-01.tsx][t-team]；许可：[MIT][t-license]。

| Slot | 原类名 | 展开值 |
|---|---|---|
| 卡片 | `p-6 rounded-lg border` | 内边距 **24px**，圆角 **8px**，边 **1px #e5e7eb** |
| 首字母头像 | `size-12 rounded-full text-sm font-medium` | **48×48px**；圆角 **9999px**；**14/20px，500** |
| 头像与文字 | `space-x-4` | **16px** |
| 姓名 | `text-sm font-medium text-gray-900` | **14/20px，500，#111827** |
| 次行 | `text-sm text-gray-500` | **14/20px，#6b7280**；字重继承 |
| 角落动作 | `right-4 top-4`，图标 `size-4` | 距右／上均 **16px**；图标 **16px**；默认 **#9ca3af** |
| 卡片网格 | `gap-6` | **24px** |

原示例首个头像是 **#fae8ff 底＋#86198f 文字**，外 Card 还有 `shadow-sm`；这些不进入黑白灰平铺方案。

**比基础款多做了什么：**补齐头像、文本溢出和角落动作的位置。静态作者介绍通常不需要跳转动作。

---

## 7. 对照与比较

### 7.1 Tremor Pricing 08：勾／减号矩阵

源码：[src/content/components/pricing-sections/pricing-section-08.tsx，L438–551][t-price-matrix]；许可：[MIT][t-license]。

| 部位 | 类名／实现 | 展开值 |
|---|---|---|
| 表格 | `table-fixed border-separate border-spacing-0` | 固定列布局，单元格间距 **0** |
| 列宽 | `w-2/5`＋三个 `w-1/5` | 首列 **40%**，比较列各 **20%** |
| 列标题 | `font-semibold leading-7` | **600，行高 28px**；字号继承，组件未单设 |
| 标题下价格说明 | `text-sm font-normal` | **14/20px，400，#4b5563** |
| 分组标题 | `text-base font-semibold leading-6` | **16/24px，600，#111827** |
| 分组留白 | 首组 `pt-14`，其他 `pt-10`，`pb-4` | 上 **56px／40px**，下 **16px** |
| 特征行标题 | `text-sm font-normal leading-6 py-4` | **14/24px，400，#111827**；上下 **16px** |
| 比较单元格 | `px-6 py-4 lg:px-8` | 左右 **24px**，lg 起 **32px**；上下 **16px** |
| 文本值 | `text-sm leading-6 text-gray-600` | **14/24px，#4b5563** |
| 行分隔 | `border-b border-gray-100` | **1px #f3f4f6** |
| 勾／减号 | `h-5 w-5` | 均 **20×20px**；原勾 **#2563eb**，减号 **#9ca3af** |
| 无障碍文字 | `sr-only` | 额外说明 Included／Not included 及方案名称 |

勾和减号**没有设置居中**，不能把“feature matrix”自动理解为所有比较列居中。

**比基础款多做了什么：**分组、文本值和布尔值共用对齐关系，符号之外还有明确语义。用于论文时另定“未报告／不适用”，不要把 `Not included` 一并解释成缺失。

### 7.2 Kibo Compare：文字型比较与整列底色

源码：[apps/docs/examples/compare.tsx][k-compare]；基础表格：[packages/shadcn-ui/components/ui/table.tsx][k-table]；许可：[MIT][k-license]。

| 部位 | 原类名 | 展开值 |
|---|---|---|
| 三列结构 | Feature／primary／secondary | 左侧比较项目，右侧两个对象 |
| 单元格 | `px-6 py-4` | 左右 **24px**，上下 **16px** |
| 文字 | 表格 `text-sm` | **14/20px** |
| 表头 | `font-semibold` | **600** |
| 主比较列 | 表头、正文统一 `bg-muted` | `oklch(0.97 0 0)` |
| 其余列 | 宿主白底 | 正文 `oklch(0.145 0 0)` |
| 表格边界 | `rounded border` | 默认圆角 **4px**、边 **1px**；圆角直接放在 table 上 |
| 原阴影 | `shadow-lg` | 存在浮起阴影，不进入本片 |

源码没有与 Origin 外壳等价的 `overflow-hidden`，因此“table 写了圆角”不能当作“已完成圆角裁切”。[主题][k-theme] · [默认圆角解析][tw-utilities]

**比基础款多做了什么：**整列连续底色让对象选择关系更明确，还为个别差异项准备了解释。用于投影时把关键解释写进格内，不依赖 hover tooltip。

---

## 8. 标签／徽章、分段标题、小节标题

### 8.1 Untitled Gray Badge：成套尺寸与光学内边距

源码：[components/base/badges/badges.tsx][u-badges]、[components/foundations/dot-icon.tsx][u-dot]；许可：[MIT][u-license]。

普通 `pill-color`：

| 尺寸 | F/L | 字重 | 上下 padding | 左右 padding |
|---|---|---:|---:|---:|
| sm | **12/18px** | **500** | **2px** | **8px** |
| md | **14/20px** | **500** | **2px** | **10px** |
| lg | **14/20px** | **500** | **4px** | **12px** |

共同设置为完全圆角、**1px inset ring**，该变体没有模糊阴影：

- 灰底：`neutral-50`＝`oklch(98.5% 0 none)`；
- 文字：`neutral-700`＝`oklch(37.1% 0 none)`；
- 环：`neutral-200`＝`oklch(92.2% 0 none)`。

带圆点时另调光学内边距：

| 尺寸 | 左 padding | 右 padding | 圆点与文字 gap |
|---|---:|---:|---:|
| sm | **6px** | **8px** | **4px** |
| md | **8px** | **10px** | **6px** |

Dot 的 SVG 盒为 **8×8px**，圆半径 **2.5px**；盒宽不是圆本体直径。

**比基础款多做了什么：**字号、内边距和附加图形成套配对，圆点版采用非对称留白。当前 18px 投影标签不必缩成 12px，借的是配对关系。

### 8.2 Tremor Grid List：“标题＋数量”

源码：[src/content/components/grid-lists/grid-list-01.tsx，L74–85][t-section]；许可：[MIT][t-license]。

| Slot | 原类名 | 展开值 |
|---|---|---|
| 小节标题 | `text-sm font-medium text-gray-900` | **14/20px，500，#111827** |
| 数量圆 | `size-6 rounded-full bg-gray-100 text-xs font-medium` | **24×24px**；圆角 **9999px**；底 **#f3f4f6**；**12/16px，500** |
| 标题与数量 | `space-x-2` | **8px** |
| 下方 Divider | `!my-4` | 上下 margin 各 **16px** |

**比基础款多做了什么：**给集合标题和条目数建立稳定关系。可用于“实验／测量／模型”分组，数量有助于理解内容规模时再显示。

### 8.3 Untitled TableCard.Header：“小节标题＋说明”

源码：[components/application/table/table.tsx，TableCardHeader][u-section]；许可：[MIT][u-license]。

| Slot | 原类名 | 展开值 |
|---|---|---|
| 标题 | `text-md font-semibold text-primary` | **16/24px，600**；`neutral-900` |
| 说明 | `text-sm text-tertiary` | **14/20px**，字重继承；`neutral-600` |
| 标题与说明 | `flex flex-col gap-0.5` | **2px** |
| 标题与数量 badge | `gap-2` | **8px** |
| 文字区与动作区 | `gap-4` | **16px** |
| 默认 md 内边距 | `px-4 py-5 md:px-6` | 窄屏左右 **16px**、上下 **20px**；md 宽度起左右 **24px** |
| 底边 | `border-b border-secondary` | **1px neutral-200** |

默认数量徽章采用 `type="modern"`，另带 `shadow-xs`；平铺版本需要处理这一层阴影。

**比基础款多做了什么：**标题、数量、说明和动作各有 slot。静态幻灯可只借“标题＋说明”，保留当前 **20px／18px** 投影字号。

---

## 看了但不适合投影幻灯的

以下排除的是具体实现，不给整个库下结论。

| 实现、许可与路径 | 核对到的细节 | 本片取舍 |
|---|---|---|
| **Magic UI BentoCard**；[MIT][m-license]；[apps/www/registry/magicui/bento-grid.tsx][m-bento] | 自动行高 **22rem＝352px**；图标 **48px**；标题 **20px**；hover 上移 **40px**、图标缩至 **75%**；桌面 CTA 悬停才出现；多层阴影 | 静止画面不足以交代全部关系，不作为数字卡或数据展示主来源 |
| **Kibo Status**；[MIT][k-license]；[packages/status/index.tsx][k-status] | **8px** 状态点加 `animate-ping`，以彩色区分状态 | 静态研究结论不需要持续闪动的在线状态 |
| **HeroUI v3**；[Apache-2.0][h-license]；[packages/styles/components/table.css][h-table]、[alert.css][h-alert] | Table primary 灰底包白色数据体，外圆角 `min(32px,8px×2.5)`＝**20px**；Alert 原带 `shadow-surface`，文字 **14px**、标题行高 **24px**、图标 **16px**＋padding **4px**、组间 **16px** | 结构可参考；外框表格已有更接近的来源，不引入其整套主题 |
| **shadcnblocks Team1 免费块**；[MIT＋Commons Clause][s-license]；[src/block/team1.tsx][s-team] | 头像 **80px／lg 96px**；姓名与职务均 **16/24px**，姓名 500；成员纵 gap **64px**；整节上下 padding **128px** | 适合滚动营销页，投影留白过大。许可限制组件自身的销售、再许可和再分发；按共用约束仅作布局参考 |
| **Tailark Mist Comparator**；[MIT][tail-license]；[registry/bases/radix/mist/blocks/comparator/one.tsx][tail-compare] | 勾 **12px**、`strokeWidth={3.5}`；false 分支直接渲染值，布尔 false 可能成为空白 | 投影比较表需要显式区分“不包含／未报告” |
| **coss Frame＋Table card**；[MIT][c-license]；[frame.tsx][c-frame]、[table.tsx][c-table] | **4px** 灰框衬底包白色数据体；`before` 伪元素另画边缘微阴影 | 分层值得参考，但去阴影不能只检查一个 `shadow-*` 类 |

## 没查到的

1. **Vercel Geist 官方组件当前可复制的公开实现及许可，未核实完整。**[Table][geist-table]、[Description][geist-description] 页面有使用示例，但本轮没有取得内部 slot 源码与可复核样式值；没有借社区 Geist UI 冒充官方实现。
2. **查看的 v0 模板没有同时取得固定源码路径和明确许可。**例如 [Analytics Dashboard Shell][v0-template] 标为社区作品；“在 v0 上免费展示”不足以证明 MIT。
3. **Untitled 完整 Metrics、Section Headers 等页面的所有进阶实例，未逐一定位到 MIT 公开源码。**本文只采用已定位的免费 Table、Avatar、Badge。
4. **没有找到可直接照搬的“样本数／效应量／置信区间”学术 KPI。**上述来源提供通用数值排版，统计量、单位与缺失状态仍需按论文定义。
5. **未进行 1280×720 重排、后排可读性、真实断网及外部运行时验证。**本文交付源码数值和适配判断，未修改成片。

[r-stat]: https://github.com/keenthemes/reui/blob/067aa0dc7f8bbfec1cd76fc5ad31f842be5f569a/registry-reui/bases/radix/components/card/c-card-15.tsx#L24-L143
[r-license]: https://github.com/keenthemes/reui/blob/067aa0dc7f8bbfec1cd76fc5ad31f842be5f569a/LICENSE.md
[r-vega]: https://github.com/keenthemes/reui/blob/067aa0dc7f8bbfec1cd76fc5ad31f842be5f569a/registry/styles/style-vega.css#L240-L265
[r-theme]: https://github.com/keenthemes/reui/blob/067aa0dc7f8bbfec1cd76fc5ad31f842be5f569a/styles/globals.css#L176-L225
[r-badge]: https://github.com/keenthemes/reui/blob/067aa0dc7f8bbfec1cd76fc5ad31f842be5f569a/registry-reui/bases/radix/reui/badge.tsx#L6-L70
[r-stepper-example]: https://github.com/keenthemes/reui/blob/067aa0dc7f8bbfec1cd76fc5ad31f842be5f569a/registry-reui/bases/radix/components/stepper/c-stepper-1.tsx
[r-stepper]: https://github.com/keenthemes/reui/blob/067aa0dc7f8bbfec1cd76fc5ad31f842be5f569a/registry-reui/bases/radix/reui/stepper.tsx#L319-L408
[r-alert]: https://github.com/keenthemes/reui/blob/067aa0dc7f8bbfec1cd76fc5ad31f842be5f569a/registry-reui/bases/radix/reui/alert.tsx#L5-L85
[t-license]: https://github.com/tremorlabs/tremor-blocks/blob/b319e8d3d3678a4f60f4802f7e85bc1abc52d598/LICENSE.md
[t-kpi24]: https://github.com/tremorlabs/tremor-blocks/blob/b319e8d3d3678a4f60f4802f7e85bc1abc52d598/src/content/components/kpi-cards/kpi-card-24.tsx#L50-L89
[t-card]: https://github.com/tremorlabs/tremor-blocks/blob/b319e8d3d3678a4f60f4802f7e85bc1abc52d598/src/components/Card.tsx#L17-L27
[t-price-value]: https://github.com/tremorlabs/tremor-blocks/blob/b319e8d3d3678a4f60f4802f7e85bc1abc52d598/src/content/components/pricing-sections/pricing-section-08.tsx#L286-L304
[t-price-matrix]: https://github.com/tremorlabs/tremor-blocks/blob/b319e8d3d3678a4f60f4802f7e85bc1abc52d598/src/content/components/pricing-sections/pricing-section-08.tsx#L438-L551
[t-callout]: https://github.com/tremorlabs/tremor-blocks/blob/b319e8d3d3678a4f60f4802f7e85bc1abc52d598/src/components/Callout.tsx#L8-L81
[t-team]: https://github.com/tremorlabs/tremor-blocks/blob/b319e8d3d3678a4f60f4802f7e85bc1abc52d598/src/content/components/grid-lists/grid-list-01.tsx#L87-L121
[t-section]: https://github.com/tremorlabs/tremor-blocks/blob/b319e8d3d3678a4f60f4802f7e85bc1abc52d598/src/content/components/grid-lists/grid-list-01.tsx#L74-L85
[o-license]: https://github.com/cosscom/ui/blob/fe6ffa81f434a4afe1c01564c13bb237564c42e2/apps/origin/LICENSE.md
[o-theme]: https://github.com/cosscom/ui/blob/fe6ffa81f434a4afe1c01564c13bb237564c42e2/apps/origin/app/globals.css#L43-L74
[o-cardtable]: https://github.com/cosscom/ui/blob/fe6ffa81f434a4afe1c01564c13bb237564c42e2/apps/origin/registry/default/components/comp-473.tsx#L56-L98
[o-dense]: https://github.com/cosscom/ui/blob/fe6ffa81f434a4afe1c01564c13bb237564c42e2/apps/origin/registry/default/components/comp-471.tsx#L68-L105
[o-table]: https://github.com/cosscom/ui/blob/fe6ffa81f434a4afe1c01564c13bb237564c42e2/apps/origin/registry/default/ui/table.tsx#L45-L77
[o-timeline-example]: https://github.com/cosscom/ui/blob/fe6ffa81f434a4afe1c01564c13bb237564c42e2/apps/origin/registry/default/components/comp-530.tsx
[o-timeline]: https://github.com/cosscom/ui/blob/fe6ffa81f434a4afe1c01564c13bb237564c42e2/apps/origin/registry/default/ui/timeline.tsx#L74-L195
[u-license]: https://github.com/untitleduico/react/blob/1d410cb8facde8d50869e7bbb5f3d048e2267466/LICENSE
[u-table]: https://github.com/untitleduico/react/blob/1d410cb8facde8d50869e7bbb5f3d048e2267466/components/application/table/table.tsx#L50-L301
[u-theme]: https://github.com/untitleduico/react/blob/1d410cb8facde8d50869e7bbb5f3d048e2267466/styles/theme.css#L1-L48
[u-avatar-group]: https://github.com/untitleduico/react/blob/1d410cb8facde8d50869e7bbb5f3d048e2267466/components/base/avatar/avatar-label-group.tsx#L7-L35
[u-avatar]: https://github.com/untitleduico/react/blob/1d410cb8facde8d50869e7bbb5f3d048e2267466/components/base/avatar/avatar.tsx#L83-L108
[u-badges]: https://github.com/untitleduico/react/blob/1d410cb8facde8d50869e7bbb5f3d048e2267466/components/base/badges/badges.tsx#L129-L194
[u-dot]: https://github.com/untitleduico/react/blob/1d410cb8facde8d50869e7bbb5f3d048e2267466/components/foundations/dot-icon.tsx#L5-L23
[u-section]: https://github.com/untitleduico/react/blob/1d410cb8facde8d50869e7bbb5f3d048e2267466/components/application/table/table.tsx#L83-L110
[i-property]: https://github.com/intelligo-dev/intelligo/blob/e55d9e42eac6e141601b04daa4d0c5f860ac9545/packages/registry/base/ui/property-list/property-list.tsx#L72-L203
[i-theme]: https://github.com/intelligo-dev/intelligo/blob/e55d9e42eac6e141601b04daa4d0c5f860ac9545/apps/app/app/globals.css#L58-L92
[i-license]: https://github.com/intelligo-dev/intelligo/blob/e55d9e42eac6e141601b04daa4d0c5f860ac9545/LICENSE
[i-doc]: https://intelligo.dev/components/property-list
[k-compare]: https://github.com/shadcnblocks/kibo/blob/3d63cdb15b79d972e3dc38a10997987672f9b263/apps/docs/examples/compare.tsx#L105-L151
[k-table]: https://github.com/shadcnblocks/kibo/blob/3d63cdb15b79d972e3dc38a10997987672f9b263/packages/shadcn-ui/components/ui/table.tsx
[k-license]: https://github.com/shadcnblocks/kibo/blob/3d63cdb15b79d972e3dc38a10997987672f9b263/license.md
[k-theme]: https://github.com/shadcnblocks/kibo/blob/3d63cdb15b79d972e3dc38a10997987672f9b263/apps/docs/app/global.css#L72-L105
[k-status]: https://github.com/shadcnblocks/kibo/blob/3d63cdb15b79d972e3dc38a10997987672f9b263/packages/status/index.tsx
[m-license]: https://github.com/magicuidesign/magicui/blob/1ac985adca3cdfab9b1739253fd14209687c4e9c/LICENSE.md
[m-bento]: https://github.com/magicuidesign/magicui/blob/1ac985adca3cdfab9b1739253fd14209687c4e9c/apps/www/registry/magicui/bento-grid.tsx#L24-L108
[h-license]: https://github.com/heroui-inc/heroui/blob/8037a0198427faf1c1d09c6eb9e7bd09290ea3e2/LICENSE
[h-table]: https://github.com/heroui-inc/heroui/blob/8037a0198427faf1c1d09c6eb9e7bd09290ea3e2/packages/styles/components/table.css#L25-L27
[h-alert]: https://github.com/heroui-inc/heroui/blob/8037a0198427faf1c1d09c6eb9e7bd09290ea3e2/packages/styles/components/alert.css
[s-license]: https://github.com/shadcnblocks/shadcn-ui-blocks/blob/30a7540bf9fd9dd55a8b55fd53a4df1d2c098697/LICENSE.md
[s-team]: https://github.com/shadcnblocks/shadcn-ui-blocks/blob/30a7540bf9fd9dd55a8b55fd53a4df1d2c098697/src/block/team1.tsx#L64-L89
[tail-license]: https://github.com/tailark/blocks/blob/8139698115c1341bfd2e3e286c04bb4d8146f472/LICENCE.md
[tail-compare]: https://github.com/tailark/blocks/blob/8139698115c1341bfd2e3e286c04bb4d8146f472/registry/bases/radix/mist/blocks/comparator/one.tsx#L96-L130
[c-license]: https://github.com/cosscom/ui/blob/fe6ffa81f434a4afe1c01564c13bb237564c42e2/LICENSE
[c-frame]: https://github.com/cosscom/ui/blob/fe6ffa81f434a4afe1c01564c13bb237564c42e2/apps/ui/registry/default/ui/frame.tsx#L4-L33
[c-table]: https://github.com/cosscom/ui/blob/fe6ffa81f434a4afe1c01564c13bb237564c42e2/apps/ui/registry/default/ui/table.tsx#L58-L65
[tw3]: https://github.com/tailwindlabs/tailwindcss/blob/v3.4.17/stubs/config.full.js
[tw4]: https://github.com/tailwindlabs/tailwindcss/blob/v4.3.3/packages/tailwindcss/theme.css
[tw-radius]: https://tailwindcss.com/docs/border-radius
[tw-utilities]: https://github.com/tailwindlabs/tailwindcss/blob/v4.3.3/packages/tailwindcss/src/utilities.ts
[geist-table]: https://vercel.com/geist/table
[geist-description]: https://vercel.com/geist/description
[v0-template]: https://v0.app/templates/pdPAGsPclft
