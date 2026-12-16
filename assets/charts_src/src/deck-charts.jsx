import React, { useEffect, useMemo, useRef, useSyncExternalStore } from 'react'
import { createRoot } from 'react-dom/client'
import {
  Area, Bar, BarChart, CartesianGrid, ComposedChart, LabelList, Line,
  ReferenceLine, XAxis, YAxis, usePlotArea,
} from 'recharts'
import {
  ChartContainer, ChartLegend, ChartLegendContent, ChartTooltip, ChartTooltipContent,
} from './vendor/chart'
import stylesheet from './chart.css'

const ink = 'var(--chart-1)'
const mid = 'var(--chart-2)'
const dark = 'var(--chart-5)'
const paper = 'var(--dc-surface)'
const mutedTick = { fill: dark, fontSize: 16 }
const axes = { axisLine: false, tickLine: false, tick: mutedTick, tickMargin: 10 }
const grid = { stroke: 'var(--dc-grid)', strokeDasharray: '3 5' }
const simY = [-0.05, 0.30]
const simTicks = [-0.05, 0, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30]
/* 区间图：每条路径的 b 单位不同（情感孤立 1–4、社会联结 1–6、使用 1–6 档），刻度各自取；
   刻度、网格与零线是自绘的一层，换路径时沿 transform 平移（与点和区间同一缓动），不跳变 */
const forestDefault = { domain: [-0.55, 0.30], step: 0.1, grid: [-0.6, 0.3, 0.05] }
/* 刻度网格：预铺 [起, 止, 间隔]，切换时范围外的淡出、范围内的平移。换一篇论文只改这三个数，动效不动 */
const gridOf = ([g0, g1, gs]) => Array.from({ length: Math.round((g1 - g0) / gs) + 1 }, (_, i) => Math.round((g0 + i * gs) * 1e4) / 1e4)
const forestGridValues = gridOf(forestDefault.grid)
/* 轴标题、读数列标题里的 <i>…</i> 画成斜体（APA 统计符号） */
function rich(text) {
  return String(text).split(/(<i>.*?<\/i>)/).filter(Boolean).map((part, i) => {
    const m = part.match(/^<i>(.*)<\/i>$/)
    return m ? <tspan key={i} fontStyle="italic">{m[1]}</tspan> : <tspan key={i}>{part}</tspan>
  })
}
const simConfig = {
  clpm: { label: '普通 CLPM', color: ink },
  ri: { label: 'RI-CLPM', color: mid },
}
const waveConfig = {
  w1: { label: '第一波', color: dark },
  w2: { label: '第二波', color: mid },
  w3: { label: '第三波', color: 'var(--chart-3)' },
  w4: { label: '第四波', color: 'var(--chart-4)' },
}
const flowConfig = {
  never: { label: '下一波从未', color: 'var(--chart-4)' },
  use: { label: '下一波在用', color: dark },
}
const forestConfig = { b: { label: <i>b</i>, color: ink } }

const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)')
const getReducedMotion = () => reducedMotion.matches
function subscribeReducedMotion(callback) {
  reducedMotion.addEventListener('change', callback)
  return () => reducedMotion.removeEventListener('change', callback)
}

function decimal(value, digits = 3) {
  return value.toFixed(digits).replace('-', '−')
}

// APA：不能超过 1 的量（相关、标准化系数）不写前导零；0 写作 0
function apa(value, digits = 2) {
  if (Math.abs(value) < 1e-9) return '0'
  return decimal(value, digits).replace(/^(−?)0\./, '$1.')
}

function Frame({ config, children }) {
  return (
    <ChartContainer className="dc" config={config}>
      {children}
    </ChartContainer>
  )
}

function AxisTitles({ top, bottom }) {
  const plot = usePlotArea()
  if (!plot) return null
  return (
    <g pointerEvents="none">
      {top && <text className="dc-axis-title" x={plot.x} y={plot.y - 15}>{top}</text>}
      <text className="dc-axis-title" x={plot.x + plot.width / 2}
        y={plot.y + plot.height + 52} textAnchor="middle">{bottom}</text>
    </g>
  )
}

function SimTail({ viewBox, index, lastIndex, name, color, laneShift }) {
  if (index !== lastIndex || !viewBox) return null
  const { x, y } = viewBox
  const tailY = y + laneShift
  return (
    <g pointerEvents="none" data-tail={name}>
      <path d={`M${x + 6} ${y} L${x + 17} ${tailY}`} stroke={color} fill="none" />
      <text x={x + 23} y={tailY} dy="0.34em" className="dc-direct" fill={color}>{name}</text>
    </g>
  )
}

function TruthLabel({ viewBox, trueBeta, laneShift }) {
  if (!viewBox) return null
  const x = viewBox.x + viewBox.width
  const y = viewBox.y
  return (
    <g pointerEvents="none">
      <path d={`M${x + 5} ${y} L${x + 17} ${y + laneShift}`} stroke={mid} fill="none" strokeDasharray="3 3" />
      <text x={x + 23} y={y + laneShift} dy="0.34em" fill={dark}>
        真实值 {apa(trueBeta, 2)}
      </text>
    </g>
  )
}

/* 真实值线：自己按坐标域算像素位置，位移走弹簧（CSS linear() 采样），线和标签一起移动；ReferenceLine 只会跳变 */
function springEasing(stiffness = 200, damping = 24) {
  let x = 0, v = 0, t = 0, still = 0; const pts = [0], dt = 1 / 240
  while (t < 2.5) { const a = -stiffness * (x - 1) - damping * v; v += a * dt; x += v * dt; t += dt; pts.push(x)
    if (Math.abs(x - 1) < .0015 && Math.abs(v) < .01) { if (++still > 12) break } else still = 0 }
  const step = Math.max(1, Math.floor(pts.length / 60)), out = []
  for (let i = 0; i < pts.length; i += step) out.push(+pts[i].toFixed(4))
  if (out.at(-1) !== 1) out.push(1)
  return { easing: `linear(${out.join(', ')})`, duration: Math.round(t * 1000) }
}
const truthSpring = springEasing(200, 24)

function TruthLayer({ trueBeta, laneShift, animate }) {
  const plot = usePlotArea()
  if (!plot) return null
  const y = plot.y + plot.height * (simY[1] - trueBeta) / (simY[1] - simY[0])
  const style = { transform: `translateY(${y}px)`,
    transition: animate ? `transform ${truthSpring.duration}ms ${truthSpring.easing}` : 'none' }
  return (
    <g pointerEvents="none" style={style}>
      <line x1={plot.x} x2={plot.x + plot.width} y1={0} y2={0} stroke={dark} strokeWidth={1.5} strokeDasharray="6 5" />
      <TruthLabel viewBox={{ x: plot.x, y: 0, width: plot.width }} trueBeta={trueBeta} laneShift={laneShift} />
    </g>
  )
}

function SimChart({ rows, trueBeta, motion }) {
  const points = useMemo(() => rows.map(({ rho, clpm, ri }) => ({
    rho, clpm: clpm[0], ri: ri[0], clpmBand: clpm.slice(1), riBand: ri.slice(1),
  })), [rows])
  const last = points.at(-1)
  // Keep label lanes apart when an estimate lands on the true line.
  const offset = Math.abs(last.ri - trueBeta) < .03 ? 14 : 0
  const riShift = last.ri >= trueBeta ? -offset : offset
  return (
    <Frame config={simConfig}>
      <ComposedChart data={points} accessibilityLayer aria-label="模拟估计与真实交叉滞后"
        margin={{ top: 35, right: 113, bottom: 26, left: 0 }}>
        <CartesianGrid {...grid} vertical={false} />
        <XAxis {...axes} type="number" dataKey="rho" domain={[0, 0.8]}
          ticks={points.map((row) => row.rho)} tickFormatter={(v) => apa(v, 1)}
          padding={{ left: 4, right: 4 }} interval={0} />
        <YAxis {...axes} width={64} type="number" domain={simY} ticks={simTicks}
          tickFormatter={(v) => apa(v, 2)} interval={0} />
        <AxisTitles top={<>估出的交叉滞后 <tspan fontStyle="italic">β</tspan></>}
          bottom="两变量稳定水平的相关" />
        <ChartTooltip cursor={{ stroke: 'var(--chart-4)', strokeDasharray: '3 5' }}
          content={<ChartTooltipContent className="dc-tooltip" labelFormatter={(v) => `相关 ${apa(Number(v), 2)}`}
            formatter={(v, name, item) => {
              const band = item.payload[`${name}Band`]
              return <div className="dc-tooltip-row"><span>{simConfig[name].label}</span>
                <span>{decimal(v)} [{band.map((b) => decimal(b)).join(', ')}]</span></div>
            }} />} />
        <Area {...motion} type="linear" dataKey="clpmBand" stroke="none" fill={ink} fillOpacity={0.13}
          tooltipType="none" legendType="none" />
        <Area {...motion} type="linear" dataKey="riBand" stroke="none" fill={mid} fillOpacity={0.21}
          tooltipType="none" legendType="none" />
        <TruthLayer trueBeta={trueBeta} laneShift={-riShift} animate={!!motion.isAnimationActive} />
        <Line {...motion} type="linear" dataKey="clpm" stroke="var(--color-clpm)" strokeWidth={3}
          dot={{ r: 4.5, fill: ink, stroke: paper, strokeWidth: 1 }} activeDot={{ r: 6 }}>
          <LabelList dataKey="clpm" content={<SimTail lastIndex={points.length - 1}
            name="普通 CLPM" color={ink} laneShift={0} />} />
        </Line>
        <Line {...motion} type="linear" dataKey="ri" stroke="var(--color-ri)" strokeWidth={2.5}
          dot={({ cx, cy, index }) => (
            <path key={index} d={`M${cx} ${cy - 5} l5 5 -5 5 -5 -5 z`}
              fill={paper} stroke={mid} strokeWidth={2} />
          )} activeDot={{ r: 6 }}>
          <LabelList dataKey="ri" content={<SimTail lastIndex={points.length - 1}
            name="RI-CLPM" color={dark} laneShift={riShift} />} />
        </Line>
      </ComposedChart>
    </Frame>
  )
}

function Interval({ x, y, width, height, payload }) {
  const center = y + height / 2
  const end = x + width
  const stroke = payload.primary ? ink : mid
  return (
    <path data-interval={payload.method} d={`M${x} ${center}H${end}M${x} ${center - 5}v10M${end} ${center - 5}v10`}
      fill="none" stroke={stroke} strokeWidth={payload.primary ? 2.5 : 1.8} />
  )
}

function Estimate({ x, y, width, height, payload }) {
  return <circle data-estimate={payload.method} cx={x + width} cy={y + height / 2}
    r={payload.primary ? 6.5 : 5.5} stroke={ink} strokeWidth={2}
    fill={payload.primary ? ink : paper} />
}

/* 右侧读数逐位滚动。用 deck 已载入的 number-flow 网页组件，
   配置与 deck_ui.js 的 data-vals 相同：trend = 0，负号写进前缀，小数位固定。没有 number-flow（打印、独立使用）时退回 SVG 文字。 */
const hasFlow = () => typeof window !== 'undefined' && window.customElements && window.customElements.get('number-flow')
function Roll({ value, digits, animate }) {
  const ref = useRef(null)
  useEffect(() => {
    const el = ref.current
    if (!el || typeof el.update !== 'function') return
    if (!el._init) { el.format = { minimumFractionDigits: digits, maximumFractionDigits: digits, useGrouping: false }; el.trend = 0; el._init = true; el.animated = false }
    else el.animated = animate
    el.numberPrefix = value.toFixed(digits).startsWith('-') ? '−' : ''
    el.update(Math.abs(value))
  }, [value, digits, animate])
  return <number-flow ref={ref} />
}
function RollCell({ x, y, w = 240, bold, children }) {
  return (
    <foreignObject x={x - w} y={y - 14} width={w} height={28} style={{ overflow: 'visible' }}>
      <div xmlns="http://www.w3.org/1999/xhtml" style={{ display: 'flex', justifyContent: 'flex-end', alignItems: 'center', height: 28,
        whiteSpace: 'nowrap', fontSize: 16, lineHeight: 1, color: dark, fontWeight: bold ? 600 : 400, fontVariantNumeric: 'tabular-nums' }}>
        {children}
      </div>
    </foreignObject>
  )
}

function ForestReadout({ rows, headers, digits, motion }) {
  const plot = usePlotArea()
  if (!plot) return null
  const step = plot.height / rows.length
  const positions = [plot.x + plot.width + 88, plot.x + plot.width + 294]
  return (
    <g textAnchor="end" fill={dark} pointerEvents="none">
      <text x={positions[0]} y={plot.y - 12} className="dc-direct">{rich(headers[0])}</text>
      <text x={positions[1]} y={plot.y - 12} className="dc-direct">{rich(headers[1])}</text>
      {hasFlow() ? rows.map((row, i) => {
        const y = plot.y + step * (i + .5), on = motion.isAnimationActive
        return (
          <g key={row.method}>
            <RollCell x={positions[0]} y={y} w={140} bold={row.primary}><Roll value={row.b} digits={digits} animate={on} /></RollCell>
            <RollCell x={positions[1]} y={y} w={240} bold={row.primary}>
              [<Roll value={row.lower} digits={digits} animate={on} />,&nbsp;<Roll value={row.upper} digits={digits} animate={on} />]
            </RollCell>
          </g>
        )
      }) : rows.map((row, i) => (
        <g key={row.method} className={row.primary ? 'dc-direct' : undefined}>
          <text x={positions[0]} y={plot.y + step * (i + .5)} dy=".34em">{decimal(row.b, digits)}</text>
          <text x={positions[1]} y={plot.y + step * (i + .5)} dy=".34em">
            [{decimal(row.lower, digits)}, {decimal(row.upper, digits)}]
          </text>
        </g>
      ))}
    </g>
  )
}

function ForestAxis({ domain, step, motion, gridValues = forestGridValues }) {
  const plot = usePlotArea()
  if (!plot) return null
  const [d0, d1] = domain
  const x = (v) => plot.x + plot.width * (v - d0) / (d1 - d0)
  const on = (v) => v >= d0 - 1e-9 && v <= d1 + 1e-9 && Math.abs(v / step - Math.round(v / step)) < 1e-6
  const t = motion.isAnimationActive ? `${motion.animationDuration}ms ${motion.animationEasing}` : '0ms'
  const move = (v, extra) => ({ transform: `translateX(${x(v)}px)`, opacity: on(v) ? 1 : 0,
    transition: `transform ${t}, opacity ${t}`, ...extra })
  const bottom = plot.y + plot.height
  return (
    <g pointerEvents="none" data-forest-axis>
      {gridValues.map((v) => (
        <g key={v} style={move(v)}>
          {v !== 0 && <line x1={0} x2={0} y1={plot.y} y2={bottom} stroke="var(--dc-grid)" strokeDasharray="3 5" />}
          <text x={0} y={bottom + 26} textAnchor="middle" fill={dark}>{v === 0 ? '0' : decimal(v, step >= .1 && Math.abs(v * 10 - Math.round(v * 10)) < 1e-6 ? 1 : 2)}</text>
        </g>
      ))}
      <g style={move(0, { opacity: 1 })}>
        <line x1={0} x2={0} y1={plot.y - 6} y2={bottom} stroke={dark} strokeDasharray="6 5" strokeWidth={1.5} />
      </g>
    </g>
  )
}

function ForestChart({ rows, domain = forestDefault.domain, step = forestDefault.step, motion,
  grid = forestDefault.grid, labelWidth = 190, digits = 3, headers = ['<i>b</i>', '95% CI'],
  axisTitle = '未标准化交叉滞后系数 <i>b</i>（各路径单位不同，刻度各自取）', ariaLabel = '七种分析做法的估计与置信区间' }) {
  const points = useMemo(() => rows.map((row) => ({ ...row, interval: [row.lower, row.upper] })), [rows])
  const gridValues = useMemo(() => gridOf(grid), [grid[0], grid[1], grid[2]])
  return (
    <Frame config={forestConfig}>
      <BarChart data={points} layout="vertical" barGap={-22} barSize={22} accessibilityLayer
        aria-label={ariaLabel}
        margin={{ top: 29, right: 310, bottom: 66, left: 0 }}>
        <XAxis type="number" domain={domain} allowDataOverflow hide />
        <YAxis {...axes} type="category" dataKey="method" width={labelWidth} interval={0} tickMargin={14} />
        <ForestAxis domain={domain} step={step} motion={motion} gridValues={gridValues} />
        <AxisTitles bottom={<>{rich(axisTitle)}</>} />
        <ForestReadout rows={rows} headers={headers} digits={digits} motion={motion} />
        <Bar {...motion} dataKey="interval" shape={Interval} tooltipType="none" />
        <Bar {...motion} dataKey="b" shape={Estimate} fill={ink} />
      </BarChart>
    </Frame>
  )
}

function UsageChart({ rows, motion }) {
  return (
    <Frame config={waveConfig}>
      <BarChart data={rows} barGap={5} barSize={27} accessibilityLayer aria-label="四波社交使用频率分布"
        margin={{ top: 35, left: 8, right: 12, bottom: 0 }}>
        <CartesianGrid {...grid} vertical={false} />
        <XAxis {...axes} dataKey="category" interval={0} />
        <YAxis {...axes} width={64} domain={[0, 80]} ticks={[0, 20, 40, 60, 80]}
          tickFormatter={(v) => `${v}%`} />
        <ChartLegend content={<ChartLegendContent className="dc-legend" />} />
        <ChartTooltip cursor={{ fill: 'var(--muted, #f5f5f5)', opacity: .5 }}
          content={<ChartTooltipContent className="dc-tooltip"
            formatter={(v, name) => <div className="dc-tooltip-row">
              <span>{waveConfig[name].label}</span><span>{v}%</span>
            </div>} />} />
        {Object.keys(waveConfig).map((wave) => (
          <Bar key={wave} {...motion} dataKey={wave} fill={`var(--color-${wave})`}
            radius={[4, 4, 0, 0]}>
            <LabelList dataKey={wave} position="top" fill={dark} offset={7} />
          </Bar>
        ))}
      </BarChart>
    </Frame>
  )
}

function FlowLabel({ x, y, width, height, payload, keyName }) {
  if (width < 52) return null
  const center = x + width / 2
  const foreground = keyName === 'use' ? paper : ink
  const narrow = width < 76
  return (
    <g textAnchor="middle" fill={foreground} pointerEvents="none" data-cell={`${payload.status}-${keyName}`}>
      <text x={center} y={y + height / 2 + (narrow ? 6 : -1)} className="dc-value">{payload[keyName].toFixed(narrow ? 0 : 1)}%</text>
      {!narrow && <text x={center} y={y + height / 2 + 23}>{payload[`${keyName}Count`].toLocaleString('zh-CN')} 人</text>}
    </g>
  )
}

function FlowBar({ keyName, ...rect }) {
  const { x, y, width, height } = rect
  return (
    <g>
      <rect x={x} y={y} width={Math.max(0, width)} height={height} fill={rect.fill} stroke={paper} strokeWidth={2} />
      <FlowLabel {...rect} keyName={keyName} />
    </g>
  )
}

function FlowChart({ rows, motion }) {
  const points = useMemo(() => rows.map((row) => {
    const total = row.neverCount + row.useCount
    return { ...row, never: total ? row.neverCount / total * 100 : 0,
      use: total ? row.useCount / total * 100 : 0, total }
  }), [rows])
  return (
    <Frame config={flowConfig}>
      <BarChart data={points} layout="vertical" barSize={73} accessibilityLayer aria-label="相邻波次的社交使用转移"
        margin={{ top: 29, right: 26, bottom: 12, left: 0 }}>
        <CartesianGrid {...grid} horizontal={false} />
        <XAxis {...axes} type="number" domain={[0, 100]} ticks={[0, 25, 50, 75, 100]}
          tickFormatter={(v) => `${v}%`} interval={0} />
        <YAxis {...axes} type="category" dataKey="status" width={171} interval={0}
          tick={({ x, y, payload }) => (
            <g textAnchor="end" fill={dark}>
              <text x={x} y={y - 2} className="dc-direct">{payload.value}</text>
              <text x={x} y={y + 22}>
                <tspan fontStyle="italic">n</tspan> = {points[payload.index]?.total.toLocaleString('zh-CN')}
              </text>
            </g>
          )} />
        <ChartLegend content={<ChartLegendContent className="dc-legend" />} />
        <ChartTooltip cursor={false} content={<ChartTooltipContent className="dc-tooltip"
          formatter={(v, name, item) => <div className="dc-tooltip-row"><span>{flowConfig[name].label}</span>
            <span>{item.payload[`${name}Count`]} 人 · {v.toFixed(1)}%</span></div>} />} />
        {Object.keys(flowConfig).map((key) => (
          <Bar key={key} {...motion} dataKey={key} stackId="destination" fill={`var(--color-${key})`}
            shape={(rect) => <FlowBar {...rect} keyName={key} />} />
        ))}
      </BarChart>
    </Frame>
  )
}

const kinds = { sim: SimChart, forest: ForestChart, usage: UsageChart, flow: FlowChart }
const roots = new WeakMap()

function Chart({ component: Component, props }) {
  const reduce = useSyncExternalStore(subscribeReducedMotion, getReducedMotion)
  const {
    animationDuration = 700, animationEasing = 'cubic-bezier(0.23, 1, 0.32, 1)',
    animate = true, rows, ...data
  } = props
  const motion = {
    isAnimationActive: animate && !reduce && animationDuration > 0,
    animationDuration,
    animationEasing,
  }
  return (
    <>
      <style>{stylesheet}</style>
      {rows?.length
        ? <Component {...data} rows={rows} motion={motion} />
        : <div className="dc" role="status"><div className="dc-empty">暂无图表数据</div></div>}
    </>
  )
}

function render(entry) {
  entry.root.render(<Chart key={entry.kind} component={kinds[entry.kind]} props={entry.props} />)
}

export function mount(el, kind, props = {}) {
  if (!Object.hasOwn(kinds, kind)) throw new TypeError(`Unknown chart kind: ${kind}`)
  const entry = roots.get(el) ?? { root: createRoot(el) }
  entry.kind = kind
  entry.props = props
  roots.set(el, entry)
  render(entry)
}

export function update(el, props = {}) {
  const entry = roots.get(el)
  if (!entry) return
  entry.props = { ...entry.props, ...props }
  render(entry)
}

export function unmount(el) {
  const entry = roots.get(el)
  if (!entry) return
  roots.delete(el)
  entry.root.unmount()
}
