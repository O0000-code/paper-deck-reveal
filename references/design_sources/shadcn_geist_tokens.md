# R8：shadcn/ui v4 与 Geist 的 token 与组件 CSS

## 一页结论：对我们最关键的 10 组数值

以下均来自官方文档、官方源码或字体文件。**网页 UI 的原始字号不等于投影字号**；本报告没有替 1280×720 幻灯另行放大。

| # | 最关键的原值 | 对本项目的意义 |
|---|---|---|
| 1 | Geist `heading-40`：`40px / 48px`，字距 `-2.4px`，字重 `600` | Geist 大标题的紧凑感有明确数值 |
| 2 | Geist `heading-32`：`32px / 40px`，字距 `-1.28px`，字重 `600` | 中等标题的字距为字号的 `-4%` |
| 3 | Geist `copy-16`：`16px / 24px`，字重 `400`；其直接子级 `strong` 为 **`550`** | 正文强调并非统一使用 `600` |
| 4 | Tailwind `tracking-tight`：**`-0.025em`** | 在 `40px` 字号下为 `-1px`，与 Geist heading-40 的 `-2.4px` 不同 |
| 5 | Tailwind `font-medium = 500`；`font-semibold = 600` | shadcn 大量组件使用这两档 |
| 6 | neutral 主文字：`oklch(0.145 0 0)` → `#0a0a0a` | neutral 的主文字并非纯 `#000000` |
| 7 | neutral 弱文字：`oklch(0.556 0 0)` → `#737373` | 描述、图注、辅助信息的原始语义色 |
| 8 | neutral 边框：`oklch(0.922 0 0)` → `#e5e5e5`；muted：`oklch(0.97 0 0)` → `#f5f5f5` | 可形成平铺界面中的两级浅灰 |
| 9 | Tailwind 基础间距：`0.25rem`；默认根字号下为 **`4px`** | Card 的 `gap-6 / px-6 / py-6` 均对应 `24px` |
| 10 | Lucide 默认 `24×24`、`stroke-width: 2`；shadcn 常用图标 `16×16`，Badge/Kbd 常用 `12×12` | 图标存在明确的尺寸分层 |

来源：[Geist Typography](https://vercel.com/geist/typography)、[官网排版 CSS](https://vercel.com/vc-ap-b3331f/_next/static/immutable/chunks/42q11m-j21x-d.css)、[Tailwind v4.3.1 theme.css](https://github.com/tailwindlabs/tailwindcss/blob/v4.3.1/packages/tailwindcss/theme.css#L347)、[neutral registry](https://ui.shadcn.com/r/colors/neutral.json)、[Lucide Icon 源码](https://github.com/lucide-icons/lucide/blob/main/packages/lucide-react/src/Icon.ts)。

**与已选方向直接有关的边界：**

- neutral 的灰阶为零色度；zinc 带少量色度，严格纯黑白灰时应区分。
- 官方 Card 原始类名包含 `shadow-sm`；Tabs 默认 variant 的选中项也包含 `shadow-sm`。下文保留原值，不能将它们称为原生“无阴影”组件。
- Typography 示例中的 blockquote 带 `2px` 左边框。它属于出处记录，不代表适用于本片已定的“不用左竖条”方向。
- 本次查询的 neutral/zinc registry 中，`chart-1…5` 已是灰阶；官网其他预览主题仍可能使用蓝色图表。

### 取值口径与版本

核查日期：**2026-11-10**。只读调研，没有修改或下载文件到工作区。

| 对象 | 本报告采用的版本或来源 | 许可证 |
|---|---|---|
| shadcn/ui 组件 | `apps/v4/registry/new-york-v4/`；仓库提交 `8ab27715521cbd4f87ae6886cd989cbb678f6de7` | [MIT](https://github.com/shadcn-ui/ui/blob/8ab27715521cbd4f87ae6886cd989cbb678f6de7/LICENSE.md) |
| Tailwind CSS | `v4.3.1`；使用本机已有同版本编译器作内存编译核对 | [MIT](https://github.com/tailwindlabs/tailwindcss/blob/v4.3.1/LICENSE) |
| Geist 设计系统 | 官网 Typography、Colors 及页面实际加载的 CSS | **未查到该站设计系统实现的开放源码许可**；仅作 reference |
| Geist 字体 | npm `geist@1.9.2` 的路径、加载声明与许可；另检查官方仓库字体二进制 | [SIL OFL 1.1](https://github.com/vercel/geist-font/blob/ef2597cfc42f4797676df105517ccc0a1cfa6569/OFL.txt) |
| Lucide | 官方源码、文档；静态包核查 `lucide-static@1.70.0` | ISC；其中列明的 Feather 衍生图标另保留 MIT 声明 |

这里的 `new-york-v4` 是所核查的 registry 样式目录，不应与所有当前 shadcn preset 混为一谈。

下文严格区分：

1. **原值**：源码中的 CSS、类名或 token。
2. **展开值**：按 `1rem = 16px`、`--spacing = 0.25rem` 计算。
3. **十六进制换算值**：将原始 OKLCH 转成 sRGB，再量化为 8 位十六进制；不是上游另行公布的 hex token。

---

## 1. 字体与字距

### 1.1 Vercel Geist Typography 完整刻度

数值来自官网当前加载的 CSS 中同名 `.text-*` 规则。字号、行高、字距单位均为 `px`。

**“未声明”表示该 typography 类没有设置 `letter-spacing`，会继承，不能擅自补成 `0px`。**

#### Headings

| 类名 | font-size | line-height | letter-spacing | font-weight |
|---|---:|---:|---:|---:|
| `text-heading-72` | 72 | 72 | -4.32 | 600 |
| `text-heading-64` | 64 | 64 | -3.84 | 600 |
| `text-heading-56` | 56 | 56 | -3.36 | 600 |
| `text-heading-48` | 48 | 56 | -2.88 | 600 |
| `text-heading-40` | 40 | 48 | -2.4 | 600 |
| `text-heading-32` | 32 | 40 | -1.28 | 600 |
| `text-heading-24` | 24 | 32 | -0.96 | 600 |
| `text-heading-20` | 20 | 26 | -0.4 | 600 |
| `text-heading-16` | 16 | 24 | -0.32 | 600 |
| `text-heading-14` | 14 | 20 | -0.28 | 600 |

因此，字号对应的字距比例并不统一：

- heading-40～72：`-0.06em`。
- heading-24、32：`-0.04em`。
- heading-14、16、20：`-0.02em`。

这是对上述原始 px 值的等价换算。

官网展示的 heading-16/20/24/32 **Subtle**，通过直接子级 `> strong` 实现：

```css
font-weight: 500;
color: var(--ds-gray-900);
```

来源：[Typography → Headings](https://vercel.com/geist/typography)、[实际 CSS：`.text-heading-*` 与其 `>strong` 规则](https://vercel.com/vc-ap-b3331f/_next/static/immutable/chunks/42q11m-j21x-d.css)。设计系统实现开放许可未查到，以上仅记录数值。

#### Buttons

| 类名 | font-size | line-height | letter-spacing | font-weight |
|---|---:|---:|---|---:|
| `text-button-16` | 16 | 20 | 未声明 | 500 |
| `text-button-14` | 14 | 20 | 未声明 | 500 |
| `text-button-12` | 12 | 16 | 未声明 | 500 |

来源：[Typography → Buttons](https://vercel.com/geist/typography)、[对应 CSS](https://vercel.com/vc-ap-b3331f/_next/static/immutable/chunks/42q11m-j21x-d.css)。

#### Labels

| 类名 | font-size | line-height | letter-spacing | font-weight |
|---|---:|---:|---|---:|
| `text-label-20` | 20 | 32 | 未声明 | 400 |
| `text-label-18` | 18 | 20 | 未声明 | 400 |
| `text-label-16` | 16 | 20 | 未声明 | 400 |
| `text-label-14` | 14 | 20 | 未声明 | 400 |
| `text-label-14-mono` | 14 | 20 | 未声明 | 400 |
| `text-label-13` | 13 | 16 | 未声明 | 400 |
| `text-label-13-mono` | 13 | 20 | 未声明 | 400 |
| `text-label-12` | 12 | 16 | 未声明 | 400 |
| `text-label-12-mono` | 12 | 16 | 未声明 | 400 |

特别注意：**label-13 与 label-13-mono 的行高分别是 `16px`、`20px`。**

Sans label-12/13/14/16 的直接子级 `> strong`：

```css
font-weight: 500;
color: var(--ds-gray-1000);
```

数字等宽使用官网另列的：

```css
.geist-tabular-nums {
  font-feature-settings: "tnum";
}
```

来源：[Typography → Label](https://vercel.com/geist/typography)、[排版 CSS](https://vercel.com/vc-ap-b3331f/_next/static/immutable/chunks/42q11m-j21x-d.css)、[含 tabular 工具类的全局 CSS](https://vercel.com/vc-ap-b3331f/_next/static/immutable/chunks/32sjzx2_xsk_o.css)。

#### Copy

| 类名 | font-size | line-height | letter-spacing | font-weight |
|---|---:|---:|---|---:|
| `text-copy-24` | 24 | 36 | 未声明 | 400 |
| `text-copy-20` | 20 | **36** | 未声明 | 400 |
| `text-copy-18` | 18 | 28 | 未声明 | 400 |
| `text-copy-16` | 16 | 24 | 未声明 | 400 |
| `text-copy-14` | 14 | 20 | 未声明 | 400 |
| `text-copy-13` | 13 | 18 | 未声明 | 400 |
| `text-copy-13-mono` | 13 | 18 | 未声明 | 400 |

Sans copy-13/14/16/18/20/24 的直接子级 `> strong`：

```css
font-weight: 550;
color: var(--ds-gray-1000);
```

当前 CSS 还存在文档刻度表未列出的 `text-copy-14-mono`：`14px / 20px / 400`，其 `>strong` 同为 `550`。

来源：[Typography → Copy](https://vercel.com/geist/typography)、[对应 CSS](https://vercel.com/vc-ap-b3331f/_next/static/immutable/chunks/42q11m-j21x-d.css)。

### 1.2 Geist Sans / Geist Mono：许可、文件与 OpenType

#### 许可

两者均为 **SIL Open Font License 1.1**，允许使用、嵌入和随软件分发；随字体分发时保留版权和许可证，字体不得单独售卖。字体许可不等于 Vercel 官网组件代码的许可。

来源：[官方 OFL.txt](https://github.com/vercel/geist-font/blob/ef2597cfc42f4797676df105517ccc0a1cfa6569/OFL.txt)、[npm 1.9.2 LICENSE.txt](https://unpkg.com/geist@1.9.2/LICENSE.txt)。

#### 已核实的 woff2 路径

| 字体 | npm 包内具体路径 | 固定版本下载来源 |
|---|---|---|
| Geist Sans variable | `geist/dist/fonts/geist-sans/Geist-Variable.woff2` | [geist@1.9.2 / Geist-Variable.woff2](https://unpkg.com/geist@1.9.2/dist/fonts/geist-sans/Geist-Variable.woff2) |
| Geist Mono variable | `geist/dist/fonts/geist-mono/GeistMono-Variable.woff2` | [geist@1.9.2 / GeistMono-Variable.woff2](https://unpkg.com/geist@1.9.2/dist/fonts/geist-mono/GeistMono-Variable.woff2) |

路径通过 [npm 包文件清单](https://unpkg.com/geist@1.9.2/?meta) 核实，不依赖官网带 hash 的临时字体 URL。

官方 GitHub 对应文件：

- [Sans：`packages/next/dist/fonts/geist-sans/Geist-Variable.woff2`](https://github.com/vercel/geist-font/blob/ef2597cfc42f4797676df105517ccc0a1cfa6569/packages/next/dist/fonts/geist-sans/Geist-Variable.woff2)
- [Mono：`packages/next/dist/fonts/geist-mono/GeistMono-Variable.woff2`](https://github.com/vercel/geist-font/blob/ef2597cfc42f4797676df105517ccc0a1cfa6569/packages/next/dist/fonts/geist-mono/GeistMono-Variable.woff2)

**npm 固定包与仓库当前文件的字节数不同，不能宣称是完全相同的二进制。** 下表 OpenType 检查对象是上述固定 GitHub 提交中的文件。

#### 字重与数字特性

| 检查项 | Geist Sans | Geist Mono |
|---|---|---|
| variable axis | `wght` | `wght` |
| 最小／默认／最大字重 | `100 / 400 / 900` | `100 / 400 / 900` |
| 内部版本字段 | `Version 1.800` | `Version 1.700` |
| GSUB `tnum` | **有** | **没有该标签** |
| GSUB `pnum` | 有 | 没有该标签 |
| 默认数字宽度 | 不等宽 | 0–9 均为 `600 / 1000 em` |
| Sans 启用 `tnum` 后 | 0–9 均为 `600 / 1000 em` | 本身等宽，无须靠 `tnum` 实现 |

这些结果来自对官方 woff2 的 `fvar`、`GSUB`、`GPOS`、`hmtx` 表进行内存解析。npm 的官方加载声明也明确写出 `weight: "100 900"`：[sans.js](https://unpkg.com/geist@1.9.2/dist/sans.js)、[mono.js](https://unpkg.com/geist@1.9.2/dist/mono.js)。

检查到的完整特性标签：

```text
Geist Sans
GSUB:
aalt case ccmp dlig dnom frac liga locl numr ordn pnum sinf
ss01 ss02 ss03 ss04 ss05 ss06 ss07 ss08 ss09 ss10 ss11
subs sups tnum
GPOS:
kern mark mkmk

Geist Mono
GSUB:
aalt case ccmp dnom frac liga locl numr ordn sinf
ss01 ss02 ss03 ss04 ss06 ss07 ss08 ss09 ss10 ss11
subs sups
GPOS:
mark mkmk
```

离线使用时，可将选定文件与 `LICENSE.txt` 一起放入交付文件夹，再以本地 `@font-face` 加载；本轮只核查来源，没有执行文件复制。

### 1.3 Tailwind v4 默认字号、行高、字距、字重

以下使用 `v4.3.1` 的原始 `theme.css`。

| 类名 | font-size 原值 | line-height 原值 | `1rem=16px` 时字号／行高 |
|---|---|---|---|
| `text-xs` | `0.75rem` | `calc(1 / 0.75)` | `12px / 16px` |
| `text-sm` | `0.875rem` | `calc(1.25 / 0.875)` | `14px / 20px` |
| `text-base` | `1rem` | `calc(1.5 / 1)` | `16px / 24px` |
| `text-lg` | `1.125rem` | `calc(1.75 / 1.125)` | `18px / 28px` |
| `text-xl` | `1.25rem` | `calc(1.75 / 1.25)` | `20px / 28px` |
| `text-2xl` | `1.5rem` | `calc(2 / 1.5)` | `24px / 32px` |
| `text-3xl` | `1.875rem` | `calc(2.25 / 1.875)` | `30px / 36px` |
| `text-4xl` | `2.25rem` | `calc(2.5 / 2.25)` | `36px / 40px` |
| `text-5xl` | `3rem` | `1` | `48px / 48px` |
| `text-6xl` | `3.75rem` | `1` | `60px / 60px` |

| 类名 | 原值 |
|---|---|
| `tracking-tighter` | `letter-spacing: -0.05em` |
| `tracking-tight` | `letter-spacing: -0.025em` |
| `tracking-normal` | `letter-spacing: 0em` |
| `tracking-wide` | `letter-spacing: 0.025em` |
| `font-medium` | `font-weight: 500` |
| `font-semibold` | `font-weight: 600` |

来源：[theme.css，字号及字重、字距定义](https://github.com/tailwindlabs/tailwindcss/blob/v4.3.1/packages/tailwindcss/theme.css#L347)。MIT。

字号类实际输出的行高形式为：

```css
font-size: var(--text-sm);
line-height: var(--tw-leading, var(--text-sm--line-height));
```

因此，叠加 `leading-none` 等类后，应使用覆盖后的行高，不能继续套 `text-sm` 默认的 `20px`。

### 1.4 shadcn Typography：完整类名与展开值

**页面状态说明：**本次请求 `/docs/components/typography` 及 radix Typography 地址，实际页面均转到 Typeset。官方仓库仍保留 Typography MDX 和 `new-york-v4/examples/typography-*`。下面明确记录 **new-york-v4 官方示例源码**，没有将当前 Typeset 的规则混入。

Typography MDX 也明确说明：默认不附带整套 typography 样式，这些是 utility class 的用法示例。[官方 MDX](https://github.com/shadcn-ui/ui/blob/8ab27715521cbd4f87ae6886cd989cbb678f6de7/apps/v4/content/docs/components/radix/typography.mdx#L8)

表中没有字号或字重类的元素标为“继承”。采用常规 `16px / 400` 文档基线时，才有括号中的展开结果。

| 元素 | 完整 className | 展开值 |
|---|---|---|
| [h1](https://github.com/shadcn-ui/ui/blob/8ab27715521cbd4f87ae6886cd989cbb678f6de7/apps/v4/registry/new-york-v4/examples/typography-h1.tsx#L3) | `scroll-m-20 text-center text-4xl font-extrabold tracking-tight text-balance` | scroll-margin `5rem=80px`；居中；`36/40px`；字重 `800`；字距 `-0.025em=-0.9px`；`text-wrap: balance` |
| [h2](https://github.com/shadcn-ui/ui/blob/8ab27715521cbd4f87ae6886cd989cbb678f6de7/apps/v4/registry/new-york-v4/examples/typography-h2.tsx#L3) | `scroll-m-20 border-b pb-2 text-3xl font-semibold tracking-tight first:mt-0` | scroll-margin `80px`；底边 `1px`；padding-bottom `8px`；`30/36px`；`600`；字距 `-0.75px`；为首子级时 margin-top `0` |
| [h3](https://github.com/shadcn-ui/ui/blob/8ab27715521cbd4f87ae6886cd989cbb678f6de7/apps/v4/registry/new-york-v4/examples/typography-h3.tsx#L3) | `scroll-m-20 text-2xl font-semibold tracking-tight` | scroll-margin `80px`；`24/32px`；`600`；字距 `-0.6px` |
| [h4](https://github.com/shadcn-ui/ui/blob/8ab27715521cbd4f87ae6886cd989cbb678f6de7/apps/v4/registry/new-york-v4/examples/typography-h4.tsx#L3) | `scroll-m-20 text-xl font-semibold tracking-tight` | scroll-margin `80px`；`20/28px`；`600`；字距 `-0.5px` |
| [p](https://github.com/shadcn-ui/ui/blob/8ab27715521cbd4f87ae6886cd989cbb678f6de7/apps/v4/registry/new-york-v4/examples/typography-p.tsx#L3) | `leading-7 [&:not(:first-child)]:mt-6` | 字号、字重继承；line-height `1.75rem=28px`；非首子级 margin-top `24px` |
| [lead](https://github.com/shadcn-ui/ui/blob/8ab27715521cbd4f87ae6886cd989cbb678f6de7/apps/v4/registry/new-york-v4/examples/typography-lead.tsx#L3) | `text-xl text-muted-foreground` | `20/28px`；颜色 `var(--muted-foreground)`；字重继承 |
| [large](https://github.com/shadcn-ui/ui/blob/8ab27715521cbd4f87ae6886cd989cbb678f6de7/apps/v4/registry/new-york-v4/examples/typography-large.tsx#L2) | `text-lg font-semibold` | `18/28px`；`600` |
| [small](https://github.com/shadcn-ui/ui/blob/8ab27715521cbd4f87ae6886cd989cbb678f6de7/apps/v4/registry/new-york-v4/examples/typography-small.tsx#L3) | `text-sm leading-none font-medium` | `14px`；line-height `1`，即 `14px`；`500` |
| [muted](https://github.com/shadcn-ui/ui/blob/8ab27715521cbd4f87ae6886cd989cbb678f6de7/apps/v4/registry/new-york-v4/examples/typography-muted.tsx#L3) | `text-sm text-muted-foreground` | `14/20px`；颜色 `var(--muted-foreground)`；字重继承 |
| [blockquote](https://github.com/shadcn-ui/ui/blob/8ab27715521cbd4f87ae6886cd989cbb678f6de7/apps/v4/registry/new-york-v4/examples/typography-blockquote.tsx#L3) | `mt-6 border-l-2 pl-6 italic` | margin-top `24px`；左边框 `2px`；padding-left `24px`；斜体；字号、行高、字重继承 |
| [list](https://github.com/shadcn-ui/ui/blob/8ab27715521cbd4f87ae6886cd989cbb678f6de7/apps/v4/registry/new-york-v4/examples/typography-list.tsx#L3) | `my-6 ml-6 list-disc [&>li]:mt-2` | 上下 margin `24px`；左 margin `24px`；disc；直接子级 li 的 margin-top `8px` |
| [inline code](https://github.com/shadcn-ui/ui/blob/8ab27715521cbd4f87ae6886cd989cbb678f6de7/apps/v4/registry/new-york-v4/examples/typography-inline-code.tsx#L3) | `relative rounded bg-muted px-[0.3rem] py-[0.2rem] font-mono text-sm font-semibold` | relative；圆角 `0.25rem=4px`；muted 背景；左右 padding `4.8px`、上下 `3.2px`；mono 字体；`14/20px`；`600` |

这一版本的 h1 **没有** `lg:text-5xl`。不能把旧教程中的响应式类名补进这份源码记录。

另外，`font-mono`、`font-sans` 是否最终为 Geist 取决于项目字体配置；shadcn 组件的类名本身不能证明使用了 Geist。

---

## 2. 颜色

### 2.1 neutral / zinc 浅色模式全部 token

取自各 registry JSON 的 **`cssVarsV4.light`**：

- [neutral.json](https://ui.shadcn.com/r/colors/neutral.json)
- [zinc.json](https://ui.shadcn.com/r/colors/zinc.json)

两者均属于 shadcn/ui MIT 许可范围。

以下 hex 是按本报告上述方法换算的近似 sRGB 表示。`destructive` 略超 sRGB 色域，该项使用通道裁剪后量化，不能将它当成无损替代值。

| Token | neutral OKLCH 原值 | neutral hex | zinc OKLCH 原值 | zinc hex |
|---|---|---|---|---|
| background | `oklch(1 0 0)` | `#ffffff` | `oklch(1 0 0)` | `#ffffff` |
| foreground | `oklch(0.145 0 0)` | `#0a0a0a` | `oklch(0.141 0.005 285.823)` | `#09090b` |
| card | `oklch(1 0 0)` | `#ffffff` | `oklch(1 0 0)` | `#ffffff` |
| card-foreground | `oklch(0.145 0 0)` | `#0a0a0a` | `oklch(0.141 0.005 285.823)` | `#09090b` |
| popover | `oklch(1 0 0)` | `#ffffff` | `oklch(1 0 0)` | `#ffffff` |
| popover-foreground | `oklch(0.145 0 0)` | `#0a0a0a` | `oklch(0.141 0.005 285.823)` | `#09090b` |
| primary | `oklch(0.205 0 0)` | `#171717` | `oklch(0.21 0.006 285.885)` | `#18181b` |
| primary-foreground | `oklch(0.985 0 0)` | `#fafafa` | `oklch(0.985 0 0)` | `#fafafa` |
| secondary | `oklch(0.97 0 0)` | `#f5f5f5` | `oklch(0.967 0.001 286.375)` | `#f4f4f5` |
| secondary-foreground | `oklch(0.205 0 0)` | `#171717` | `oklch(0.21 0.006 285.885)` | `#18181b` |
| muted | `oklch(0.97 0 0)` | `#f5f5f5` | `oklch(0.967 0.001 286.375)` | `#f4f4f5` |
| muted-foreground | `oklch(0.556 0 0)` | `#737373` | `oklch(0.552 0.016 285.938)` | `#71717b` |
| accent | `oklch(0.97 0 0)` | `#f5f5f5` | `oklch(0.967 0.001 286.375)` | `#f4f4f5` |
| accent-foreground | `oklch(0.205 0 0)` | `#171717` | `oklch(0.21 0.006 285.885)` | `#18181b` |
| destructive | `oklch(0.577 0.245 27.325)` | `#e7000b` | `oklch(0.577 0.245 27.325)` | `#e7000b` |
| border | `oklch(0.922 0 0)` | `#e5e5e5` | `oklch(0.92 0.004 286.32)` | `#e4e4e7` |
| input | `oklch(0.922 0 0)` | `#e5e5e5` | `oklch(0.92 0.004 286.32)` | `#e4e4e7` |
| ring | `oklch(0.708 0 0)` | `#a1a1a1` | `oklch(0.705 0.015 286.067)` | `#9f9fa9` |
| chart-1 | `oklch(0.87 0 0)` | `#d4d4d4` | `oklch(0.871 0.006 286.286)` | `#d4d4d8` |
| chart-2 | `oklch(0.556 0 0)` | `#737373` | `oklch(0.552 0.016 285.938)` | `#71717b` |
| chart-3 | `oklch(0.439 0 0)` | `#525252` | `oklch(0.442 0.017 285.786)` | `#52525c` |
| chart-4 | `oklch(0.371 0 0)` | `#404040` | `oklch(0.37 0.013 285.805)` | `#3f3f46` |
| chart-5 | `oklch(0.269 0 0)` | `#262626` | `oklch(0.274 0.006 286.033)` | `#27272a` |
| sidebar | `oklch(0.985 0 0)` | `#fafafa` | `oklch(0.985 0 0)` | `#fafafa` |
| sidebar-foreground | `oklch(0.145 0 0)` | `#0a0a0a` | `oklch(0.141 0.005 285.823)` | `#09090b` |
| sidebar-primary | `oklch(0.205 0 0)` | `#171717` | `oklch(0.21 0.006 285.885)` | `#18181b` |
| sidebar-primary-foreground | `oklch(0.985 0 0)` | `#fafafa` | `oklch(0.985 0 0)` | `#fafafa` |
| sidebar-accent | `oklch(0.97 0 0)` | `#f5f5f5` | `oklch(0.967 0.001 286.375)` | `#f4f4f5` |
| sidebar-accent-foreground | `oklch(0.205 0 0)` | `#171717` | `oklch(0.21 0.006 285.885)` | `#18181b` |
| sidebar-border | `oklch(0.922 0 0)` | `#e5e5e5` | `oklch(0.92 0.004 286.32)` | `#e4e4e7` |
| sidebar-ring | `oklch(0.708 0 0)` | `#a1a1a1` | `oklch(0.705 0.015 286.067)` | `#9f9fa9` |

两个主题的非颜色 token 都为：

```css
--radius: 0.625rem; /* 根字号 16px 时为 10px */
```

当前这些 registry 对象**没有单列 `destructive-foreground`**；不能从其他主题文件补入后声称它是这个对象的原始 token。

### 2.2 Geist 浅色灰阶与 gray-alpha

原始通道定义来自官网 CSS 的：

```text
:root, :host, .light-theme,
.dark .invert-theme, .dark-theme .invert-theme
```

`--ds-gray-N` 再通过 `hsla(var(--ds-gray-N-value), 1)` 生成。

| 级别 | `--ds-gray-*-value` 原值 | 不透明 hex 换算 | `--ds-gray-alpha-*` 原值 |
|---|---|---|---|
| 100 | `0, 0%, 95%` | `#f2f2f2` | `#0000000d` |
| 200 | `0, 0%, 92%` | `#ebebeb` | `#00000014` |
| 300 | `0, 0%, 90%` | `#e6e6e6` | `#0000001a` |
| 400 | `0, 0%, 92%` | `#ebebeb` | `#00000014` |
| 500 | `0, 0%, 79%` | `#c9c9c9` | `#00000036` |
| 600 | `0, 0%, 66%` | `#a8a8a8` | `#00000057` |
| 700 | `0, 0%, 56%` | `#8f8f8f` | `#00000070` |
| 800 | `0, 0%, 49%` | `#7d7d7d` | `#00000082` |
| 900 | `0, 0%, 30%` | `#4d4d4d` | `#000000b3` |
| 1000 | `0, 0%, 9%` | `#171717` | `#000000e8` |

**gray-200 与 gray-400 当前原值相同**，没有按单调递增自行修正。

背景补充：

| Token | 原始通道 | hex |
|---|---|---|
| `--ds-background-100-value` | `0, 0%, 100%` | `#ffffff` |
| `--ds-background-200-value` | `0, 0%, 98%` | `#fafafa` |

来源：[Geist Colors → Scales、Choose gray or gray-alpha](https://vercel.com/geist/colors#scales)、[官方 token CSS](https://vercel.com/vc-ap-b3331f/_next/static/immutable/chunks/32sjzx2_xsk_o.css)。开放源码许可未查到，仅作 reference。

`gray-alpha` 是一组带透明度的 token，不是单一灰色；它的最终外观取决于背景，不能直接当成左侧不透明 hex。

---

## 3. new-york-v4 组件 CSS

### 3.0 统一展开规则

本节列出每个 slot 的原始类名，以及对应的布局、尺寸、文字、颜色和状态值。调用者额外传入的 `className` 不在上游固定值范围内。

#### 数值基线

```css
/* Tailwind */
--spacing: 0.25rem;

/* 本节使用的主题基线 */
--radius: 0.625rem;
```

当前官网 `@theme inline` 的圆角映射为：

| 类名 | 当前映射原式 | 本节基线下 |
|---|---|---:|
| `rounded-sm` | `calc(var(--radius) * 0.6)` | `6px` |
| `rounded-md` | `calc(var(--radius) * 0.8)` | `8px` |
| `rounded-lg` | `var(--radius)` | `10px` |
| `rounded-xl` | `calc(var(--radius) * 1.4)` | `14px` |
| `rounded-full` | `calc(infinity * 1px)` | 完全圆角 |
| 无后缀 `rounded` | Tailwind 兼容值 `0.25rem` | `4px` |

来源：[shadcn globals.css，第 50 行起](https://github.com/shadcn-ui/ui/blob/8ab27715521cbd4f87ae6886cd989cbb678f6de7/apps/v4/app/globals.css#L50)、[Tailwind theme.css](https://github.com/tailwindlabs/tailwindcss/blob/v4.3.1/packages/tailwindcss/theme.css)。

因此，**这里的 `rounded-lg` 不是未覆盖的 Tailwind 默认 `8px`**。只复制组件类名而遗漏主题映射，会得到不同圆角。

#### 共用编译结果

| 类或语法 | 编译后的值／规则 |
|---|---|
| `border` / `border-b` / `border-t` | 对应边宽 `1px`；默认 solid |
| `bg-X` | `background-color: var(--X)` |
| `text-X` 语义颜色 | `color: var(--X)` |
| `X/50` 等透明色 | `color-mix(in oklab, var(--X) 50%, transparent)`；其他百分比同理 |
| `ring-[3px]` | 外环扩展 `3px`；用 box-shadow 实现 |
| `ring-2` | 外环扩展 `2px` |
| `transition-all` | `transition-property: all` |
| `transition-[color,box-shadow]` | `transition-property: color,box-shadow` |
| 默认 transition 时间 | `150ms` |
| 默认 transition 曲线 | `cubic-bezier(0.4, 0, 0.2, 1)` |
| `duration-100` | `100ms` |
| `leading-none` | `line-height: 1` |
| `leading-snug` | `1.375` |
| `leading-normal` | `1.5` |
| `leading-relaxed` | `1.625` |
| `line-clamp-1/2` | `overflow:hidden; display:-webkit-box; -webkit-box-orient:vertical; -webkit-line-clamp:1/2` |
| `group/...` | 命名状态标记，本身没有视觉声明 |
| `hover:*` | 当前 Tailwind 编译器加 `@media (hover: hover)` 限制 |
| `dark:*` | 按 `.dark` 祖先条件生效；本节保留类名，但浅色数值不套用该分支 |

`transition-colors` 的完整属性列表为：

```css
transition-property:
  color, background-color, border-color, outline-color,
  text-decoration-color, fill, stroke,
  --tw-gradient-from, --tw-gradient-via, --tw-gradient-to;
```

`shadow-sm` 的阴影有效值为：

```css
0 1px 3px 0 rgb(0 0 0 / 0.1),
0 1px 2px -1px rgb(0 0 0 / 0.1)
```

Tailwind 实际将它与 ring/inset-shadow 等内部变量组合成 `box-shadow`。下文说“shadow-sm”均指这组原始值，不是无模糊边环。

本轮对收集到的 **262 个可生成 utility** 做了内存编译核对；涉及圆角的值另按上述当前映射复核。

### 3.1 Card

来源：[card.tsx，第 4–80 行](https://github.com/shadcn-ui/ui/blob/8ab27715521cbd4f87ae6886cd989cbb678f6de7/apps/v4/registry/new-york-v4/ui/card.tsx#L4)。MIT。

| Slot | 完整 className |
|---|---|
| Card | `flex flex-col gap-6 rounded-xl border bg-card py-6 text-card-foreground shadow-sm` |
| CardHeader | `@container/card-header grid auto-rows-min grid-rows-[auto_auto] items-start gap-2 px-6 has-data-[slot=card-action]:grid-cols-[1fr_auto] [.border-b]:pb-6` |
| CardTitle | `leading-none font-semibold` |
| CardDescription | `text-sm text-muted-foreground` |
| CardAction | `col-start-2 row-span-2 row-start-1 self-start justify-self-end` |
| CardContent | `px-6` |
| CardFooter | `flex items-center px-6 [.border-t]:pt-6` |

| Slot | 编译／展开值 |
|---|---|
| Card | `display:flex; flex-direction:column; gap:24px; border-radius:14px; border-width:1px; padding-block:24px`；背景 card；文字 card-foreground；上述 shadow-sm |
| CardHeader | `container-type:inline-size; container-name:card-header; display:grid; grid-auto-rows:min-content; grid-template-rows:auto auto; align-items:flex-start; gap:8px; padding-inline:24px` |
| CardHeader 条件 | 含 `[data-slot="card-action"]` 后代时，`grid-template-columns:1fr auto`；自身同时有 `.border-b` 时，padding-bottom `24px` |
| CardTitle | `line-height:1; font-weight:600`；**没有固定字号类** |
| CardDescription | `14/20px`；颜色 muted-foreground |
| CardAction | `grid-column-start:2; grid-row:span 2 / span 2; grid-row-start:1; align-self:flex-start; justify-self:flex-end` |
| CardContent | `padding-inline:24px` |
| CardFooter | `display:flex; align-items:center; padding-inline:24px`；自身有 `.border-t` 时 padding-top `24px` |

### 3.2 Table

来源：[table.tsx，第 6–104 行](https://github.com/shadcn-ui/ui/blob/8ab27715521cbd4f87ae6886cd989cbb678f6de7/apps/v4/registry/new-york-v4/ui/table.tsx#L6)。MIT。

| Slot | 完整 className |
|---|---|
| table-container | `relative w-full overflow-x-auto` |
| Table | `w-full caption-bottom text-sm` |
| TableHeader | `[&_tr]:border-b` |
| TableBody | `[&_tr:last-child]:border-0` |
| TableFooter | `border-t bg-muted/50 font-medium [&>tr]:last:border-b-0` |
| TableRow | `border-b transition-colors hover:bg-muted/50 has-aria-expanded:bg-muted/50 data-[state=selected]:bg-muted` |
| TableHead | `h-10 px-2 text-left align-middle font-medium whitespace-nowrap text-foreground [&:has([role=checkbox])]:pr-0 [&>[role=checkbox]]:translate-y-[2px]` |
| TableCell | `p-2 align-middle whitespace-nowrap [&:has([role=checkbox])]:pr-0 [&>[role=checkbox]]:translate-y-[2px]` |
| TableCaption | `mt-4 text-sm text-muted-foreground` |

| Slot | 编译／展开值 |
|---|---|
| container | `position:relative; width:100%; overflow-x:auto` |
| Table | `width:100%; caption-side:bottom; font-size:14px; line-height:20px` |
| Header | 后代 `tr` 底边 `1px` |
| Body | 后代中匹配 `tr:last-child` 的行，border-width `0` |
| Footer | 顶边 `1px`；muted `50%` 透明背景；字重 `500`；直接子级最后一行底边 `0` |
| Row | 底边 `1px`；颜色过渡 `150ms`；hover 或含 `aria-expanded="true"` 后代时为 muted `50%`；`data-state="selected"` 时为不透明 muted |
| Head | height `40px`；左右 padding `8px`；左对齐、垂直居中；`500`；不换行；foreground 文字 |
| Cell | 四边 padding `8px`；垂直居中；不换行 |
| Head/Cell checkbox 条件 | 含 `[role=checkbox]` 后代时 padding-right `0`；直接子级 checkbox 下移 `2px` |
| Caption | margin-top `16px`；`14/20px`；muted-foreground |

TableHead 的文字色是 `text-foreground`，不是某些旧版组件使用的 `text-muted-foreground`。

### 3.3 Badge

来源：[badge.tsx，第 6–27 行](https://github.com/shadcn-ui/ui/blob/8ab27715521cbd4f87ae6886cd989cbb678f6de7/apps/v4/registry/new-york-v4/ui/badge.tsx#L6)。MIT。

完整类名由 **公共基类 + 一个 variant 类串** 组成；默认 variant 为 `default`。

公共基类：

```text
inline-flex w-fit shrink-0 items-center justify-center gap-1 overflow-hidden rounded-full border border-transparent px-2 py-0.5 text-xs font-medium whitespace-nowrap transition-[color,box-shadow] focus-visible:border-ring focus-visible:ring-[3px] focus-visible:ring-ring/50 aria-invalid:border-destructive aria-invalid:ring-destructive/20 dark:aria-invalid:ring-destructive/40 [&>svg]:pointer-events-none [&>svg]:size-3
```

| Variant | 完整附加类串 |
|---|---|
| default | `bg-primary text-primary-foreground [a&]:hover:bg-primary/90` |
| secondary | `bg-secondary text-secondary-foreground [a&]:hover:bg-secondary/90` |
| destructive | `bg-destructive text-white focus-visible:ring-destructive/20 dark:bg-destructive/60 dark:focus-visible:ring-destructive/40 [a&]:hover:bg-destructive/90` |
| outline | `border-border text-foreground [a&]:hover:bg-accent [a&]:hover:text-accent-foreground` |
| ghost | `[a&]:hover:bg-accent [a&]:hover:text-accent-foreground` |
| link | `text-primary underline-offset-4 [a&]:hover:underline` |

公共展开值：

```text
display:inline-flex
width:fit-content
flex-shrink:0
align-items:center
justify-content:center
gap:4px
overflow:hidden
border-radius:calc(infinity * 1px)
border:1px solid transparent
padding-inline:8px
padding-block:2px
font-size:12px
line-height:16px
font-weight:500
white-space:nowrap
transition-property:color,box-shadow
transition-duration:150ms
```

状态与子元素：

- focus-visible：border-color 为 ring；外环 `3px`，ring 色 `50%`。
- `aria-invalid="true"`：destructive 边色，ring 色 `20%`；dark 分支为 `40%`。
- 直接子级 SVG：`pointer-events:none; width:12px; height:12px`。
- `[a&]` 只在组件最终元素为 `a` 时匹配。
- default/secondary 的 anchor hover：相应背景色 `90%`。
- destructive：背景 destructive，文字 `#fff`；focus ring 色 `20%`；dark 背景色 `60%`、focus ring `40%`；anchor hover 背景 `90%`。
- outline：边色 border、文字 foreground；anchor hover 背景 accent、文字 accent-foreground。
- ghost：只添加上述 anchor hover 颜色；无额外固定底色。
- link：primary 文字，下划线偏移 `4px`；anchor hover 才出现下划线。

### 3.4 Alert

来源：[alert.tsx，第 5–61 行](https://github.com/shadcn-ui/ui/blob/8ab27715521cbd4f87ae6886cd989cbb678f6de7/apps/v4/registry/new-york-v4/ui/alert.tsx#L5)。MIT。

Alert 公共基类：

```text
relative grid w-full grid-cols-[0_1fr] items-start gap-y-0.5 rounded-lg border px-4 py-3 text-sm has-[>svg]:grid-cols-[calc(var(--spacing)*4)_1fr] has-[>svg]:gap-x-3 [&>svg]:size-4 [&>svg]:translate-y-0.5 [&>svg]:text-current
```

| Variant / Slot | 完整附加类名 |
|---|---|
| default | `bg-card text-card-foreground` |
| destructive | `bg-card text-destructive *:data-[slot=alert-description]:text-destructive/90 [&>svg]:text-current` |
| AlertTitle | `col-start-2 line-clamp-1 min-h-4 font-medium tracking-tight` |
| AlertDescription | `col-start-2 grid justify-items-start gap-1 text-sm text-muted-foreground [&_p]:leading-relaxed` |

展开值：

| 对象 | 值 |
|---|---|
| Alert | relative；grid；width `100%`；默认列 `0 1fr`；align-items `flex-start`；row-gap `2px`；圆角 `10px`；边框 `1px`；左右 padding `16px`、上下 `12px`；`14/20px` |
| **有直接子级 SVG 时** | 列变为 **`16px 1fr`**；column-gap **`12px`** |
| 直接子级 SVG | `16×16px`；下移 `2px`；颜色 currentColor |
| Title | grid-column-start `2`；最多一行；min-height `16px`；字重 `500`；字距 `-0.025em`，继承 `14px` 时为 `-0.35px` |
| Description | grid-column-start `2`；display grid；justify-items start；gap `4px`；`14/20px`；muted-foreground |
| Description 中 p | line-height `1.625`；`14px` 时为 `22.75px` |
| destructive Description | 直接子级、且 slot 为 alert-description 时，文字使用 destructive `90%` |

Alert 通过零宽第一列与条件 `:has(>svg)` 处理无图标／有图标布局，不是统一写死左 padding。

### 3.5 Separator

来源：[separator.tsx，第 6–23 行](https://github.com/shadcn-ui/ui/blob/8ab27715521cbd4f87ae6886cd989cbb678f6de7/apps/v4/registry/new-york-v4/ui/separator.tsx#L6)。MIT。

```text
shrink-0 bg-border data-[orientation=horizontal]:h-px data-[orientation=horizontal]:w-full data-[orientation=vertical]:h-full data-[orientation=vertical]:w-px
```

展开：

- `flex-shrink:0; background-color:var(--border)`。
- horizontal：`height:1px; width:100%`。
- vertical：`height:100%; width:1px`。
- 默认 `orientation="horizontal"`、`decorative=true`。

### 3.6 Avatar

来源：[avatar.tsx，第 6–100 行](https://github.com/shadcn-ui/ui/blob/8ab27715521cbd4f87ae6886cd989cbb678f6de7/apps/v4/registry/new-york-v4/ui/avatar.tsx#L6)。MIT。

| Slot | 完整 className |
|---|---|
| Avatar | `group/avatar relative flex size-8 shrink-0 overflow-hidden rounded-full select-none data-[size=lg]:size-10 data-[size=sm]:size-6` |
| AvatarImage | `aspect-square size-full` |
| AvatarFallback | `flex size-full items-center justify-center rounded-full bg-muted text-sm text-muted-foreground group-data-[size=sm]/avatar:text-xs` |
| AvatarBadge | `absolute right-0 bottom-0 z-10 inline-flex items-center justify-center rounded-full bg-primary text-primary-foreground ring-2 ring-background select-none group-data-[size=sm]/avatar:size-2 group-data-[size=sm]/avatar:[&>svg]:hidden group-data-[size=default]/avatar:size-2.5 group-data-[size=default]/avatar:[&>svg]:size-2 group-data-[size=lg]/avatar:size-3 group-data-[size=lg]/avatar:[&>svg]:size-2` |
| AvatarGroup | `group/avatar-group flex -space-x-2 *:data-[slot=avatar]:ring-2 *:data-[slot=avatar]:ring-background` |
| AvatarGroupCount | `relative flex size-8 shrink-0 items-center justify-center rounded-full bg-muted text-sm text-muted-foreground ring-2 ring-background group-has-data-[size=lg]/avatar-group:size-10 group-has-data-[size=sm]/avatar-group:size-6 [&>svg]:size-4 group-has-data-[size=lg]/avatar-group:[&>svg]:size-5 group-has-data-[size=sm]/avatar-group:[&>svg]:size-3` |

展开值：

| Slot | 值 |
|---|---|
| Avatar | relative、flex、不可收缩、裁切、完全圆角、`user-select:none`；默认 `32×32px`，sm `24×24px`，lg `40×40px` |
| Image | `aspect-ratio:1; width:100%; height:100%` |
| Fallback | flex，宽高 `100%`，双轴居中，完全圆角，muted 背景／muted-foreground 文字；默认 `14/20px`，sm `12/16px` |
| Badge | absolute；right/bottom `0`；z-index `10`；inline-flex 双轴居中；完全圆角；primary 背景／primary-foreground 文字；background 色 `2px` 外环；不可选文字 |
| Badge 尺寸 | sm：`8px` 且 SVG 隐藏；default：`10px`、SVG `8px`；lg：`12px`、SVG `8px` |
| Group | flex；非最后一个直接子元素的 inline-end margin 为 `-8px`，形成重叠；直接 Avatar 子级有 background 色 `2px` 外环 |
| GroupCount | relative、flex、不可收缩、居中、完全圆角；muted 背景、muted-foreground 文字；`14/20px`；background 色 `2px` 外环 |
| GroupCount 尺寸 | 默认 `32px`、SVG `16px`；所在组含 lg 时 `40px`、SVG `20px`；含 sm 时 `24px`、SVG `12px` |

### 3.7 Progress

来源：[progress.tsx，第 7–25 行](https://github.com/shadcn-ui/ui/blob/8ab27715521cbd4f87ae6886cd989cbb678f6de7/apps/v4/registry/new-york-v4/ui/progress.tsx#L7)。MIT。

| Slot | 完整 className |
|---|---|
| progress | `relative h-2 w-full overflow-hidden rounded-full bg-primary/20` |
| progress-indicator | `h-full w-full flex-1 bg-primary transition-all` |

展开：

- Root：`position:relative; height:8px; width:100%; overflow:hidden`；完全圆角；primary `20%` 背景。
- Indicator：宽高 `100%`；`flex:1`；primary 背景；all 过渡 `150ms`。
- Indicator 内联位移原式：

```tsx
transform: `translateX(-${100 - (value || 0)}%)`
```

例如 value 为 `60` 时是 `translateX(-40%)`。源码不是按 value 直接设置 indicator 的 width。

### 3.8 Tabs

来源：[tabs.tsx，第 8–87 行](https://github.com/shadcn-ui/ui/blob/8ab27715521cbd4f87ae6886cd989cbb678f6de7/apps/v4/registry/new-york-v4/ui/tabs.tsx#L8)。MIT。

#### Tabs

```text
group/tabs flex gap-2 data-[orientation=horizontal]:flex-col
```

- `display:flex; gap:8px`。
- 默认 orientation 为 horizontal，此时 `flex-direction:column`。
- vertical 时不触发该 flex-col 类，采用 flex 的默认横向排列。

#### TabsList

公共基类：

```text
group/tabs-list inline-flex w-fit items-center justify-center rounded-lg p-[3px] text-muted-foreground group-data-[orientation=horizontal]/tabs:h-9 group-data-[orientation=vertical]/tabs:h-fit group-data-[orientation=vertical]/tabs:flex-col data-[variant=line]:rounded-none
```

| Variant | 完整附加类串 |
|---|---|
| default | `bg-muted` |
| line | `gap-1 bg-transparent` |

展开：

- inline-flex、width fit-content、双轴居中。
- 默认圆角 `10px`；padding **`3px`**；muted-foreground 文字。
- horizontal：height **`36px`**。
- vertical：height fit-content，flex-direction column。
- default：muted 背景。
- line：gap `4px`、透明背景、圆角 `0`。

#### TabsTrigger

以下四行是同一个 slot 的完整类串，按顺序拼接：

```text
relative inline-flex h-[calc(100%-1px)] flex-1 items-center justify-center gap-1.5 rounded-md border border-transparent px-2 py-1 text-sm font-medium whitespace-nowrap text-foreground/60 transition-all group-data-[orientation=vertical]/tabs:w-full group-data-[orientation=vertical]/tabs:justify-start hover:text-foreground focus-visible:border-ring focus-visible:ring-[3px] focus-visible:ring-ring/50 focus-visible:outline-1 focus-visible:outline-ring disabled:pointer-events-none disabled:opacity-50 group-data-[variant=default]/tabs-list:data-[state=active]:shadow-sm group-data-[variant=line]/tabs-list:data-[state=active]:shadow-none dark:text-muted-foreground dark:hover:text-foreground [&_svg]:pointer-events-none [&_svg]:shrink-0 [&_svg:not([class*='size-'])]:size-4

group-data-[variant=line]/tabs-list:bg-transparent group-data-[variant=line]/tabs-list:data-[state=active]:bg-transparent dark:group-data-[variant=line]/tabs-list:data-[state=active]:border-transparent dark:group-data-[variant=line]/tabs-list:data-[state=active]:bg-transparent

data-[state=active]:bg-background data-[state=active]:text-foreground dark:data-[state=active]:border-input dark:data-[state=active]:bg-input/30 dark:data-[state=active]:text-foreground

after:absolute after:bg-foreground after:opacity-0 after:transition-opacity group-data-[orientation=horizontal]/tabs:after:inset-x-0 group-data-[orientation=horizontal]/tabs:after:bottom-[-5px] group-data-[orientation=horizontal]/tabs:after:h-0.5 group-data-[orientation=vertical]/tabs:after:inset-y-0 group-data-[orientation=vertical]/tabs:after:-right-1 group-data-[orientation=vertical]/tabs:after:w-0.5 group-data-[variant=line]/tabs-list:data-[state=active]:after:opacity-100
```

编译／展开：

| 范围 | 值 |
|---|---|
| 基础 | relative、inline-flex、`height:calc(100% - 1px)`、`flex:1`、双轴居中、gap `6px`、圆角 `8px`、`1px` 透明边框 |
| padding / typography | 左右 `8px`、上下 `4px`；`14/20px`；`500`；nowrap；foreground `60%`；all 过渡 `150ms` |
| vertical | width `100%`；justify-content flex-start |
| hover | 文字 foreground |
| focus-visible | ring 边色；`3px`、ring `50%` 外环；另有 `1px` ring 色 outline |
| disabled | `pointer-events:none; opacity:0.5` |
| active/default | background 背景、foreground 文字、shadow-sm |
| active/line | 透明背景；shadow-none |
| SVG | pointer-events none、flex-shrink `0`；未带 `size-` 类的后代 SVG 为 `16×16px` |
| `::after` 基础 | content 空串；absolute；foreground 背景；opacity `0`；opacity 过渡 `150ms` |
| horizontal `::after` | inset-inline `0`；bottom `-5px`；height `2px` |
| vertical `::after` | inset-block `0`；right `-4px`；width `2px` |
| line active `::after` | opacity `1` |
| dark 分支 | 默认文字 muted-foreground，hover foreground；active 为 input 边色、input `30%` 背景、foreground 文字；line active 再改回透明边框／背景 |

#### TabsContent

```text
flex-1 outline-none
```

编译为：

```css
flex: 1;
outline-style: none;
```

### 3.9 Item

**new-york-v4 有 Item。**

来源：[item.tsx，第 8–180 行](https://github.com/shadcn-ui/ui/blob/8ab27715521cbd4f87ae6886cd989cbb678f6de7/apps/v4/registry/new-york-v4/ui/item.tsx#L8)。MIT。

#### Item 根组件

公共基类：

```text
group/item flex flex-wrap items-center rounded-md border border-transparent text-sm transition-colors duration-100 outline-none focus-visible:border-ring focus-visible:ring-[3px] focus-visible:ring-ring/50 [a]:transition-colors [a]:hover:bg-accent/50
```

| 维度 | 取值 | 完整附加类串 |
|---|---|---|
| variant | default | `bg-transparent` |
| variant | outline | `border-border` |
| variant | muted | `bg-muted/50` |
| size | default | `gap-4 p-4` |
| size | sm | `gap-2.5 px-4 py-3` |

完整类名为：公共基类 + variant 类串 + size 类串。两项默认均为 `default`。

展开：

- flex、可换行、align-items center。
- 圆角 `8px`、`1px` 透明边框、`14/20px`。
- transition-colors，**`100ms`**；outline-style none。
- focus-visible：ring 边色、`3px` ring `50%` 外环。
- 最终元素为 `a` 时，hover 为 accent `50%` 背景。
- default size：gap `16px`，四边 padding `16px`。
- sm size：gap `10px`，左右 padding `16px`、上下 `12px`。
- outline variant 将边色改为 border；muted variant 将背景改为 muted `50%`。

#### ItemMedia

公共基类：

```text
flex shrink-0 items-center justify-center gap-2 group-has-[[data-slot=item-description]]/item:translate-y-0.5 group-has-[[data-slot=item-description]]/item:self-start [&_svg]:pointer-events-none
```

| Variant | 完整附加类串 |
|---|---|
| default | `bg-transparent` |
| icon | `size-8 rounded-sm border bg-muted [&_svg:not([class*='size-'])]:size-4` |
| image | `size-10 overflow-hidden rounded-sm [&_img]:size-full [&_img]:object-cover` |

展开：

- flex、shrink `0`、双轴居中、gap `8px`；后代 SVG pointer-events none。
- 同一 Item 含 item-description 时：下移 `2px`，align-self flex-start。
- icon：`32×32px`、圆角 `6px`、边框 `1px`、muted 背景；未显式带 size 类的 SVG 为 `16px`。
- image：`40×40px`、裁切、圆角 `6px`；后代 img 宽高 `100%`、object-fit cover。

#### 其他 slots

| Slot | 完整 className | 编译／展开 |
|---|---|---|
| ItemGroup | `group/item-group flex flex-col` | flex column；role 为 list |
| ItemSeparator | `my-0` | margin-block `0`；其余继承 horizontal Separator 的 `1px` 高、border 背景等类 |
| ItemContent | `flex flex-1 flex-col gap-1 [&+[data-slot=item-content]]:flex-none` | flex、`flex:1`、column、gap `4px`；紧邻其后的 item-content 兄弟为 `flex:none` |
| ItemTitle | `flex w-fit items-center gap-2 text-sm leading-snug font-medium` | flex、width fit-content、align center、gap `8px`；`14px`、line-height `1.375=19.25px`；`500` |
| ItemDescription | `line-clamp-2 text-sm leading-normal font-normal text-balance text-muted-foreground [&>a]:underline [&>a]:underline-offset-4 [&>a:hover]:text-primary` | 最多两行；`14px / 21px`；`400`；balance；muted-foreground；直接 a 下划线、偏移 `4px`，hover primary |
| ItemActions | `flex items-center gap-2` | flex、align center、gap `8px` |
| ItemHeader | `flex basis-full items-center justify-between gap-2` | flex；flex-basis `100%`；align center；space-between；gap `8px` |
| ItemFooter | `flex basis-full items-center justify-between gap-2` | 与 Header 相同 |

### 3.10 Empty

来源：[empty.tsx，第 4–94 行](https://github.com/shadcn-ui/ui/blob/8ab27715521cbd4f87ae6886cd989cbb678f6de7/apps/v4/registry/new-york-v4/ui/empty.tsx#L4)。MIT。

| Slot / 导出组件 | 完整 className |
|---|---|
| Empty | `flex min-w-0 flex-1 flex-col items-center justify-center gap-6 rounded-lg border-dashed p-6 text-center text-balance md:p-12` |
| EmptyHeader | `flex max-w-sm flex-col items-center gap-2 text-center` |
| EmptyTitle | `text-lg font-medium tracking-tight` |
| EmptyDescription | `text-sm/relaxed text-muted-foreground [&>a]:underline [&>a]:underline-offset-4 [&>a:hover]:text-primary` |
| EmptyContent | `flex w-full max-w-sm min-w-0 flex-col items-center gap-4 text-sm text-balance` |

EmptyMedia 公共基类：

```text
mb-2 flex shrink-0 items-center justify-center [&_svg]:pointer-events-none [&_svg]:shrink-0
```

| Media variant | 完整附加类串 |
|---|---|
| default | `bg-transparent` |
| icon | `flex size-10 shrink-0 items-center justify-center rounded-lg bg-muted text-foreground [&_svg:not([class*='size-'])]:size-6` |

展开：

| Slot | 值 |
|---|---|
| Empty | flex；min-width `0`；`flex:1`；column；双轴居中；gap `24px`；圆角 `10px`；border-style dashed；padding `24px`；居中、balance |
| Empty 响应式 | `md` 为 `48rem`；默认根字号下 viewport 达 `768px` 时 padding `48px` |
| EmptyHeader | flex column、align center、gap `8px`、text-align center；max-width **`24rem=384px`** |
| EmptyMedia | margin-bottom `8px`；flex、shrink `0`、双轴居中；SVG pointer-events none、shrink `0` |
| Media icon | `40×40px`；圆角 `10px`；muted 背景、foreground 文字；未带 size 类的 SVG `24×24px` |
| EmptyTitle | `18/28px`；字重 `500`；字距 `-0.025em=-0.45px` |
| EmptyDescription | `14px`；line-height `1.625=22.75px`；muted-foreground；直接 a 下划线、偏移 `4px`，hover primary |
| EmptyContent | flex、width `100%`、max-width `384px`、min-width `0`、column、align center、gap `16px`、`14/20px`、balance |

两个源码细节：

- Empty 根类只有 `border-dashed`，**没有 `border`**；它声明边框样式，不自动增加 `1px` 边框宽度。
- 导出名是 `EmptyMedia`，实际 `data-slot` 是 **`empty-icon`**。
- EmptyDescription 在这份实现中实际渲染为 `div`。

### 3.11 Kbd

来源：[kbd.tsx，第 3–25 行](https://github.com/shadcn-ui/ui/blob/8ab27715521cbd4f87ae6886cd989cbb678f6de7/apps/v4/registry/new-york-v4/ui/kbd.tsx#L3)。MIT。

Kbd 的完整类串：

```text
pointer-events-none inline-flex h-5 w-fit min-w-5 items-center justify-center gap-1 rounded-sm bg-muted px-1 font-sans text-xs font-medium text-muted-foreground select-none [&_svg:not([class*='size-'])]:size-3 [[data-slot=tooltip-content]_&]:bg-background/20 [[data-slot=tooltip-content]_&]:text-background dark:[[data-slot=tooltip-content]_&]:bg-background/10
```

展开：

```text
pointer-events:none
display:inline-flex
height:20px
width:fit-content
min-width:20px
align-items:center
justify-content:center
gap:4px
border-radius:6px
background-color:var(--muted)
padding-inline:4px
font-family:var(--font-sans)
font-size:12px
line-height:16px
font-weight:500
color:var(--muted-foreground)
user-select:none
```

条件：

- 未带 `size-` 类的后代 SVG：`12×12px`。
- 位于 `[data-slot=tooltip-content]` 内：background 色 `20%` 背景、background 文字。
- dark tooltip 分支：background 色 `10%` 背景。

KbdGroup：

```text
inline-flex items-center gap-1
```

对应 `display:inline-flex; align-items:center; gap:4px`；这份实现实际渲染的元素也是 `kbd`。

---

## 4. 图标：Lucide

### 4.1 shadcn 默认依赖与许可

本次 `new-york-v4/style.json` 的依赖明确包含：

```text
class-variance-authority
cn
lucide-react
radix-ui
```

来源：[new-york-v4 style registry](https://ui.shadcn.com/r/styles/new-york-v4/style.json)。

Lucide 主体使用 **ISC**；官方 LICENSE 还列出来自 Feather 的图标及其 **MIT** 声明。离线分发时保留完整 LICENSE，比只写一句“ISC”更准确。

来源：[官方许可证页面](https://lucide.dev/license)、[仓库 LICENSE](https://github.com/lucide-icons/lucide/blob/main/LICENSE)。

### 4.2 默认 size 与 stroke-width

未覆盖 context 或 props 时：

| 属性 | 默认值 |
|---|---|
| size | `24` |
| width / height | 默认均由 size 得到，即 `24×24` |
| strokeWidth | `2` |
| color | `currentColor` |
| absoluteStrokeWidth | `false` |
| nonScalingStroke | `false` |

来源：[lucide-react Icon.ts 中的 context 默认值](https://github.com/lucide-icons/lucide/blob/main/packages/lucide-react/src/Icon.ts)。

官方 `icons/check.svg` 的原始属性也包括：

```text
width="24"
height="24"
viewBox="0 0 24 24"
fill="none"
stroke="currentColor"
stroke-width="2"
stroke-linecap="round"
stroke-linejoin="round"
```

来源：[check.svg](https://github.com/lucide-icons/lucide/blob/main/icons/check.svg)。

`stroke-width="2"` 是 SVG 坐标系内的值；当整个 `24×24` SVG 缩到 `16×16` 显示时，默认笔画也随之缩放，不能直接称为显示屏上的固定 `2px`。

### 4.3 shadcn 中实际的尺寸约定

| 组件／位置 | 原始类／选择器 | 展开尺寸 |
|---|---|---:|
| Button 默认图标 | `[&_svg:not([class*='size-'])]:size-4` | `16×16px` |
| Button xs / icon-xs | `[&_svg:not([class*='size-'])]:size-3` | `12×12px` |
| Badge | `[&>svg]:size-3` | `12×12px` |
| Alert | `[&>svg]:size-4` | `16×16px` |
| TabsTrigger | `[&_svg:not([class*='size-'])]:size-4` | `16×16px` |
| ItemMedia icon | `[&_svg:not([class*='size-'])]:size-4` | `16×16px` |
| EmptyMedia icon | `[&_svg:not([class*='size-'])]:size-6` | `24×24px` |
| Kbd | `[&_svg:not([class*='size-'])]:size-3` | `12×12px` |
| AvatarGroupCount | 默认 `size-4`；lg `size-5`；sm `size-3` | `16 / 20 / 12px` |

来源：[Button 源码](https://github.com/shadcn-ui/ui/blob/8ab27715521cbd4f87ae6886cd989cbb678f6de7/apps/v4/registry/new-york-v4/ui/button.tsx#L6)，其余见第 3 节各文件。

选择器含义也应保留：

- `[&>svg]`：只针对直接子级 SVG。
- `[&_svg]`：针对所有后代 SVG。
- `:not([class*='size-'])`：允许图标已有显式 size 类时保留其尺寸。

没有查到一条要求“全部 shadcn 图标统一 16px”的规范；源码实际存在上述多个尺寸层级。

### 4.4 离线静态 SVG 的来源与路径

**不需要 React 才能使用 Lucide。** 官方 `lucide-static` 提供独立 SVG、sprite、图标字体和 SVG 字符串模块。

已核实：

```text
node_modules/lucide-static/icons/check.svg
node_modules/lucide-static/icons/smile.svg
node_modules/lucide-static/sprite.svg
node_modules/lucide-static/LICENSE
```

固定包中的实际下载来源：

- [lucide-static@1.70.0/icons/check.svg](https://unpkg.com/lucide-static@1.70.0/icons/check.svg)
- [lucide-static@1.70.0/icons/smile.svg](https://unpkg.com/lucide-static@1.70.0/icons/smile.svg)
- [lucide-static@1.70.0/sprite.svg](https://unpkg.com/lucide-static@1.70.0/sprite.svg)
- [完整包文件清单](https://unpkg.com/lucide-static@1.70.0/?meta)

官方文档给出的本地图片用法是：

```html
<img
  src="node_modules/lucide-static/icons/smile.svg"
  alt="Smile Icon"
>
```

来源：[Lucide Static Assets](https://lucide.dev/guide/static/)、[Link as Image → In HTML](https://lucide.dev/guide/static/link-as-image#in-html)。ISC，并保留包内的 Feather MIT 声明。

用于单文件夹离线幻灯时，可将实际用到的 SVG 与 LICENSE 放进本地 assets 目录；需要通过父元素 `color` 控制 `currentColor` 时，内联 SVG 更直接。外部 `<img>` 内的 SVG 不会自动继承宿主页面的文字色。

---

## 5. 没查到的／仍需明确保留的限制

1. **Geist 官网设计系统实现的开放源码许可证未查到。** Typography 与灰阶数值可作为 reference；不能因 CSS 可公开访问，就按 Geist 字体的 OFL 许可复制官网组件代码。

2. **Geist label/copy/button 类没有单独声明的 letter-spacing，不能补造数值。** 本报告已经逐档标“未声明”；其最终计算值取决于继承环境。

3. **旧 Typography 页面未取得独立的当前 live 页面。** 本轮相关入口转到 Typeset；完整类名采用固定提交中保留的 `new-york-v4` 官方示例，并明确标注来源，未冒充当前 Typeset 规则。

4. **未证明 npm `geist@1.9.2` 与官方仓库当前字体二进制完全一致。** 包路径、许可和 `100–900` 加载声明已核实；完整 OpenType 结果对应本报告链接的固定 GitHub 文件。

5. **没有为继承属性制造统一值。** 例如 CardTitle 没有自己的字号类；p、blockquote、list 的若干字体属性由外层决定。它们不能都被标成组件固定的 `16px / 400`。

6. **未做当前 reveal.js 成片的字体替换、断网放映或投影验收。** 本报告完成的是原始 token、源码类名与编译值核对；没有将这些网页尺寸直接升级为本片的最终视觉规范。
