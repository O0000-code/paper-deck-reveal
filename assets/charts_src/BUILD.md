# DeckCharts 1.1.0

随 skill 提供的 IIFE 已内嵌 React 19.2.8、Recharts 3.8.0 和 shadcn/ui Chart。放映时在脚手架启用 `assets/vendor/deck-charts-1.1.0.iife.js`，把页面的挂载脚本放在它之后。容器要有可测量的宽和高。把初次挂载放在 Reveal 的 `ready` 或 `slidechanged`，等容器显示再让 Recharts 量尺寸。

## 重建

安装依赖时需要 npm registry 或已经填好的 npm 缓存。放映时由 `file://` 读取本地 bundle。

```sh
cd assets/charts_src
npm ci
npm run build
cp deck-charts.iife.js ../vendor/deck-charts-1.1.0.iife.js
cp LICENSES.txt ../vendor/deck-charts-LICENSES.txt
```

`build.mjs` 使用锁定的 esbuild 0.21.5 构建 `DeckCharts` 全局对象，校验打进 bundle 的依赖版本，并生成随包许可与 SHA-256。已有同一 lockfile 的依赖目录时，可以用 `DECK_CHARTS_NODE_MODULES=/绝对路径/node_modules npm run build`。修改发布版本时，文件名和脚手架的引用也一起更新。

## 浏览器接口

| 方法 | 参数与效果 |
| --- | --- |
| `DeckCharts.mount(el, kind, props = {})` | `el` 是宿主 DOM 元素，`kind` 为下表四种之一。已挂载的宿主可再次调用，沿用 React root 并替换 props。未知 kind 抛出 `TypeError`。 |
| `DeckCharts.update(el, props = {})` | 对已挂载的图浅合并 props。需要更新数据时传新的 `rows` 数组，图表可从原状态过渡。 |
| `DeckCharts.unmount(el)` | 卸载图表并释放 React root。对同一宿主再次调用是空操作。 |

公共 props 都可省略。`animate` 默认 `true`，`animationDuration` 默认 700 ms，`animationEasing` 默认 `cubic-bezier(0.23,1,0.32,1)`。减少动态时内部关闭动画。预览需要静态画面时传 `animate: !DeckUI.reduced`。省略 `rows` 或传空数组会显示「暂无图表数据」。

## 四种图的输入

| kind | 画出数据所需的 props | 可选字段与预设 |
| --- | --- | --- |
| `sim` | `trueBeta: number`，`rows: { rho: number, clpm: [number, number, number], ri: [number, number, number] }[]`。两组元组均按估计值、下界、上界排列。 | 横轴为稳定水平相关，预设范围 0 到 0.8。纵轴为估出的交叉滞后 β，预设 −.05 到 .30。图例固定为普通 CLPM 与 RI-CLPM。 |
| `forest` | `rows: { method: string, b: number, lower: number, upper: number, primary?: boolean }[]`。各行的 `method` 用作标签及键，须唯一。 | `primary` 为真时用实心点与深色区间。图级 `domain: [number, number]` 默认 `[-0.55, 0.30]`，`step: number` 默认 `0.1`。零线始终绘制，刻度取预铺网格 `grid: [起, 止, 间隔]`（默认 `[-0.6, 0.3, 0.05]`），再按 `domain` 与 `step` 过滤；切换时网格里的刻度平移、范围外的淡出，所以 `grid` 要盖住所有步的 `domain`。1.1.0 起可换的文字：`axisTitle`（横轴标题，默认案例 F 的「未标准化交叉滞后系数 *b*……」）、`headers`（右侧两列标题，默认 `['<i>b</i>', '95% CI']`）、`digits`（右侧读数小数位，默认 3）、`labelWidth`（行标签宽，默认 190）、`ariaLabel`。文字里的 `<i>…</i>` 画成斜体。动效参数没有改，案例 F 的两页换包前后逐像素相同。 |
| `usage` | `rows: { category: string, w1: number, w2: number, w3: number, w4: number }[]`。四个数按 `0–100` 的百分数单位传。 | 固定四波分组柱，预设纵轴 0 到 80%。 |
| `flow` | `rows: { status: string, neverCount: number, useCount: number }[]`。后两项是非负人数。 | 按每行人数合计自动算百分比。图例固定为「下一波从未」「下一波在用」。当条宽不足 76 px 时只显示整数百分比，不足 52 px 时隐藏条内标签。 |

这四种图保留成片的语义、轴标签和范围。改变统计量、单位、波次数或数据含义时，同时检查 JSX 里的标题、图例、无障碍说明和轴范围，再生成 bundle。
