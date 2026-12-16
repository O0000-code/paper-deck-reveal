"""【范例，不是工具】案例 F（Folk & Dunn 2026）用过的生成器，系数是那篇论文的。读它学的是做法：一份几何、多种用法（分步构建 / 局部高亮 / 两状态切换），标记直接写成 deck_ui.js 认的属性。
RI-CLPM 的两张 plotter 画法结构图：
  paths  —— 结果页「两个模型的路径图」：一份几何画两个模型，不同的元素各留一份、标 data-model="iso|sc"，由 deck_ui.js 的 data-model-switch 切换；
  decomp —— 分析策略页「RI-CLPM 怎么拆」：四步构建（data-step 0–3，data-from 从观测格拉出，class="draw" 的线逐条描出）。
用法：python3 -I riclpm_plotter_svg.py paths|decomp > out.svg

构造关系（plotter 第 1 条，动笔前说出）
  paths：两个模型共用同一副骨架，分歧只在交叉的斜线上——孤立 / 联结 → 之后使用两个模型都成立，使用 → 之后孤立换成社会联结就断了（缺失的连接，参考 EMP-03）。
  decomp：每一格观测分数被拆成两块——上下两条「稳定水平」（四波共用一条）与中间的「偏离」（每波一个）；箭头只连在偏离之间。

按 plotter 标准（vendor/plotter/SKILL.md、vendor/plotter/references/drafting-standard.md）
  一切线 1 单位、currentColor；层级只靠透明度：主形 1 · 次形 .32（自回归、载荷、尺寸、个体间相关）· 辅助线 .14；
  虚线只表示一件事（3 5 = 不显著，不画箭头）；箭头 = 两条 6 单位、45° 的实线腿；形状不填充；不加粗、不加阴影；线不穿过标注。
为投影偏离 plotter 的两处（换回默认值时 plotter 的 check.py 通过）
  标注 16 单位（plotter 10–12；图约 1:1 显示，12 px 投到后排读不出）；画布高按卡片比例（paths 380、decomp 412；宽仍是 560）。
  数值墨色 .6（plotter .5；.5 在白底上只有 3.4:1）。"""
import math, sys

R_NODE = 6
FS = 16                                   # plotter：所有标注长得一样，只用墨色区分名称与数值
INK_NAME, INK_VAL = .72, .6
SEC, GUIDE = .32, .14

def f(v): return ('%.2f' % v).rstrip('0').rstrip('.')
def attrs(**kw): return ''.join(f' {k.replace("_", "-")}="{v}"' for k, v in kw.items() if v is not None)
def text(x, y, s, ink=INK_NAME, anchor='middle', extra=''):
    return f'<text x="{f(x)}" y="{f(y)}" font-size="{FS}" fill="currentColor" fill-opacity="{ink}" stroke="none" text-anchor="{anchor}" dominant-baseline="central"{extra}>{s}</text>'
def legs(x1, y1, x2, y2):
    a = math.atan2(y2 - y1, x2 - x1)
    return ''.join(f'M{f(x2 - 6 * math.cos(a + s))} {f(y2 - 6 * math.sin(a + s))}L{f(x2)} {f(y2)}' for s in (math.pi / 4, -math.pi / 4))
def line(x1, y1, x2, y2, op=1.0, dash=None, extra=''):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<path d="M{f(x1)} {f(y1)}L{f(x2)} {f(y2)}" stroke-opacity="{op}"{d}{extra}/>'
def arrow(x1, y1, x2, y2, op=1.0, extra=''):
    """实线箭杆 + 两条 6 单位、45° 的实线腿（plotter 的箭头），尖端落在 (x2, y2)。逐条描出时先画杆、最后落下箭头"""
    return f'<path d="M{f(x1)} {f(y1)}L{f(x2)} {f(y2)}{legs(x1, y1, x2, y2)}" stroke-opacity="{op}" data-arrow=""{extra}/>'
def trim(x1, y1, x2, y2, a, b):
    d = math.hypot(x2 - x1, y2 - y1); ux, uy = (x2 - x1) / d, (y2 - y1) / d
    return x1 + ux * a, y1 + uy * a, x2 - ux * b, y2 - uy * b
def pill(x0, x1, yc, h, op):
    r = h / 2
    return f'<rect x="{f(x0)}" y="{f(yc - r)}" width="{f(x1 - x0)}" height="{f(h)}" rx="{f(r)}" stroke-opacity="{op}"/>'
def bracket(x_conn, x_end, yt, yb, gap, op, dash=None, extra=''):
    """个体间相关：从两条稳定水平的左端（停在 8 单位外）连到左侧竖线，竖线在中点断开 ±gap 给标注"""
    rr, mid = 12, (yt + yb) / 2
    d = f' stroke-dasharray="{dash}"' if dash else ''
    return (f'<path d="M{f(x_end)} {f(yt)}H{f(x_conn + rr)}Q{f(x_conn)} {f(yt)} {f(x_conn)} {f(yt + rr)}V{f(mid - gap)}'
            f'M{f(x_conn)} {f(mid + gap)}V{f(yb - rr)}Q{f(x_conn)} {f(yb)} {f(x_conn + rr)} {f(yb)}H{f(x_end)}" stroke-opacity="{op}"{d}{extra}/>')
def svg_open(cls, w, h, label, extra=''):
    return (f'<svg class="pl {cls}"{extra} viewBox="0 0 {w} {h}" role="img" aria-label="{label}" fill="none" stroke="currentColor" '
            f'stroke-width="1" stroke-linecap="round" stroke-linejoin="round">')

# ======================================================================== paths：两个模型的路径图
P_W, P_H = 560, 380
P_XS = [150, 266, 382, 498]               # 四波（间距 116）
P_YU, P_YL = 128, 244                     # 上行：使用 · 偏离；下行：孤立 / 联结 · 偏离（行距 116，交叉线 45°）
P_RI_U, P_RI_L, PILL_H = 54, 318, 30
P_PX0, P_PX1 = P_XS[0] - 28, P_XS[-1] + 28
P_COL, P_DIM, P_CONN = 16, 360, 44
# 交叉路径的系数（线从节点开始，系数就放在斜线上、左半段，线从系数底下穿过、被系数盖住）：
# 系数中心在离起点节点 LAB_S 单位处（约全长 30%，交叉点在 50%），线在系数处断开 ±LAB_GAP——两头都能看到线，读成「线从下面穿过」。
# 断开而不是垫一块白底：plotter 要求形状透明，白底在灰卡片上、在两个模型交叉淡入的半透明帧里会露出一块白斑。
# LAB_GAP 由字框定：16 单位字框实测高 22，45° 线要让开 (22/2 + 3)·√2 ≈ 19.8，取 21（先按 20 高算成 19，检查查出差 1 个单位）。两根线的系数一上一下都在左半段，互不挤。
LAB_S, LAB_GAP = 49, 21
AR_AT = .5                                # 自回归系数在这一段正中（用户：指代横线的数值应该居中）

MODELS = {
    'iso': dict(low='孤立', ri_low='孤立 · 稳定水平', ar_u=['.15', '.15', '.15'], ar_l=['.06', '.06', '.06'],
                ul=['.07', '.07', '.08'], lu=['.06', '.06', '.06'], ri='.13', ns_ul=False, ns_lu=False, ns_ri=False),
    'sc':  dict(low='联结', ri_low='联结 · 稳定水平', ar_u=['.15', '.15', '.14'], ar_l=['.12', '.12', '.12'],
                ul=['−.02', '−.03', '−.03'], lu=['−.09', '−.08', '−.07'], ri='−.04', ns_ul=True, ns_lu=False, ns_ri=True),
}

def paths_model(M):
    o = {}
    # 行名写「偏离」：这两行是减掉稳定水平之后的偏离，不是观测分数；与上下的「稳定水平」成对
    o['low_name'] = text(P_XS[0] - 20, P_YL, M['low'] + ' · 偏离', anchor='end')
    o['ri_low'] = text((P_PX0 + P_PX1) / 2, P_RI_L, M['ri_low'])
    for i in range(3):
        # 自回归系数放在这一段的 66% 处（靠箭头）：放正中时，交叉系数正好落在它正下方，两个数上下对齐，像同一条横线的两个标注
        mx = P_XS[i] + (P_XS[i + 1] - P_XS[i]) * AR_AT
        o[f'ar_u{i}'] = text(mx, P_YU - 16, M['ar_u'][i], INK_VAL)
        o[f'ar_l{i}'] = text(mx, P_YL + 17, M['ar_l'][i], INK_VAL)
        for key, (ya, yb) in (('ul', (P_YU, P_YL)), ('lu', (P_YL, P_YU))):
            x0 = P_XS[i]; x1, y1, x2, y2 = trim(x0, ya, P_XS[i + 1], yb, R_NODE + 4, R_NODE + 3)
            d = math.hypot(P_XS[i + 1] - x0, yb - ya); ux, uy = (P_XS[i + 1] - x0) / d, (yb - ya) / d
            at = lambda s: (x0 + ux * s, ya + uy * s)
            (ax, ay), (bx, by), (cx, cy) = at(LAB_S - LAB_GAP), at(LAB_S + LAB_GAP), at(LAB_S)
            dpath = f'M{f(x1)} {f(y1)}L{f(ax)} {f(ay)}M{f(bx)} {f(by)}L{f(x2)} {f(y2)}'
            if M['ns_' + key]:
                o[f'{key}_path{i}'] = f'<path d="{dpath}" stroke-opacity="{SEC}" stroke-dasharray="3 5"/>'
            else:
                o[f'{key}_path{i}'] = f'<path d="{dpath}{legs(x1, y1, x2, y2)}" stroke-opacity="1"/>'
            o[f'{key}_val{i}'] = text(cx, cy, M[key][i], INK_VAL)
    o['ri_conn'] = bracket(P_CONN, P_PX0 - 8, P_RI_U, P_RI_L, 18, SEC, '3 5' if M['ns_ri'] else None)
    o['ri_val'] = text(P_CONN, (P_RI_U + P_RI_L) / 2, 'r = ' + M['ri'], INK_VAL)
    return o

def paths():
    o = [svg_open('pl-paths is-models', P_W, P_H, '两个模型的随机截距交叉滞后路径：交叉路径的显著性在两个模型间不同', ' data-model-switch="iso sc"')]
    for x in P_XS:                                         # 辅助线（.14）：四波竖向对齐，不接触轮廓时停在 8 单位外
        o.append(line(x, P_RI_U + PILL_H / 2 + 8, x, P_YU - R_NODE - 8, GUIDE))
        o.append(line(x, P_YU + R_NODE + 8, x, P_YL - R_NODE - 8, GUIDE))
        o.append(line(x, P_YL + R_NODE + 8, x, P_RI_L - PILL_H / 2 - 8, GUIDE))
    o.append(pill(P_PX0, P_PX1, P_RI_U, PILL_H, SEC)); o.append(pill(P_PX0, P_PX1, P_RI_L, PILL_H, SEC))
    o.append(text((P_PX0 + P_PX1) / 2, P_RI_U, '使用 · 稳定水平'))
    for i in range(3):                                      # 自回归（.32）
        for y in (P_YU, P_YL):
            o.append(arrow(*trim(P_XS[i], y, P_XS[i + 1], y, R_NODE + 4, R_NODE + 3), SEC))
    for x in P_XS:
        for y in (P_YU, P_YL): o.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{R_NODE}"/>')
    for i, x in enumerate(P_XS): o.append(text(x, P_COL, f'W{i + 1}'))
    o.append(text(P_XS[0] - 20, P_YU, '使用 · 偏离', anchor='end'))
    # 尺寸（.32）：W1–W2 ≈ 4 个月（三段间隔 122 / 121 / 121 天）
    xa, xb, lab_w = P_XS[0], P_XS[1], 74
    mx = (xa + xb) / 2
    sl = lambda x: f'M{f(x - 2.83)} {f(P_DIM + 2.83)}L{f(x + 2.83)} {f(P_DIM - 2.83)}'
    o.append(f'<path d="M{f(xa)} {f(P_DIM)}H{f(mx - lab_w / 2)}M{f(mx + lab_w / 2)} {f(P_DIM)}H{f(xb)}{sl(xa)}{sl(xb)}" stroke-opacity="{SEC}"/>')
    o.append(line(xa, P_RI_L + PILL_H / 2 + 8, xa, P_DIM + 7, GUIDE)); o.append(line(xb, P_RI_L + PILL_H / 2 + 8, xb, P_DIM + 7, GUIDE))
    o.append(text(mx, P_DIM, '≈ 4 个月', INK_VAL))
    A, B = paths_model(MODELS['iso']), paths_model(MODELS['sc'])
    same = diff = 0
    for k in A:
        if A[k] == B[k]: o.append(A[k]); same += 1
        else: o.append('<g data-model="iso">' + A[k] + '</g>'); o.append('<g data-model="sc">' + B[k] + '</g>'); diff += 1
    o.append('</svg>')
    print(f'paths: same {same} · differ {diff}', file=sys.stderr)
    return '\n'.join(o)

# ======================================================================== decomp：RI-CLPM 怎么拆（四步）
D_W, D_H = 560, 412                       # 卡片里的图区约 574 × 422
D_XS = [162, 278, 394, 510]               # 四波（间距 116）
D_RI_U, D_OBS_U, D_DEV_U, D_DEV_L, D_OBS_L, D_RI_L = 54, 116, 176, 272, 328, 390
D_PX0, D_PX1 = D_XS[0] - 28, D_XS[-1] + 28
BOX_W, BOX_H = 48, 26
D_COL, D_CONN = 16, 30
D_LAB_END = D_XS[0] - BOX_W / 2 - 12      # 四个行名右端对齐
# 连回观测格的线等部件落位后再描（data-order × 90 ms = 270 ms；部件的临界阻尼弹簧约 300 ms 到位）。
# 只晚 90 ms 时，线的一截画在还在移动的胶囊 / 圆里（plotter：部件先落位，相连的线后出现）
SEAT = 3

BUILD = True                              # decomp：带分步属性；spec（模型设定）：同一副几何，只留 data-part 给 Tab 联动高亮
def step(k, order=None, frm=None, part=None):
    return attrs(data_step=k, data_order=order, data_from=frm, data_part=part) if BUILD else attrs(data_part=part)
def drawcls(): return ' class="draw"' if BUILD else ''

def decomp():
    o = [svg_open('pl-decomp', D_W, D_H, '随机截距交叉滞后模型的拆法：每格观测分数拆成稳定水平与偏离，箭头只连在偏离之间') if BUILD else
         svg_open('pl-spec', D_W, D_H, '随机截距交叉滞后模型的结构：观测分数、稳定水平、偏离与滞后路径')]
    # —— 第 0 步：观测分数（主形）
    for i, x in enumerate(D_XS): o.append(text(x, D_COL, f'W{i + 1}', extra=step(0)))
    for y, nm in ((D_OBS_U, '使用 · 观测'), (D_OBS_L, '孤独 · 观测')):
        o.append(text(D_LAB_END, y, nm, anchor='end', extra=step(0, part="obs")))
        for x in D_XS:
            o.append(f'<rect x="{f(x - BOX_W / 2)}" y="{f(y - BOX_H / 2)}" width="{BOX_W}" height="{BOX_H}" rx="6"{step(0, part="obs")}/>')
    # —— 第 1 步：两条稳定水平从各自那一行观测里拉出来，再向四格各落一条载荷（.32，逐条描出）
    for y, oy, nm in ((D_RI_U, D_OBS_U, '使用 · 稳定水平'), (D_RI_L, D_OBS_L, '孤独 · 稳定水平')):
        o.append(f'<g{step(1, frm=f"0,{oy - y}", part="ri")}>{pill(D_PX0, D_PX1, y, PILL_H, 1)}{text((D_PX0 + D_PX1) / 2, y, nm)}</g>')
    for x in D_XS:
        o.append(arrow(x, D_RI_U + PILL_H / 2 + 4, x, D_OBS_U - BOX_H / 2 - 3, SEC, drawcls() + step(1, SEAT, part="ri")))
        o.append(arrow(x, D_RI_L - PILL_H / 2 - 4, x, D_OBS_L + BOX_H / 2 + 3, SEC, drawcls() + step(1, SEAT, part="ri")))
    # —— 第 2 步：每格里的偏离从观测格里滑出来，再连回观测格（.32，逐条描出）；两行偏离之间的竖向对齐线（.14）
    o.append(text(D_LAB_END, D_DEV_U, '使用 · 偏离', anchor='end', extra=step(2, part="wp")))
    o.append(text(D_LAB_END, D_DEV_L, '孤独 · 偏离', anchor='end', extra=step(2, part="wp")))
    for x in D_XS:
        o.append(line(x, D_DEV_U + R_NODE + 8, x, D_DEV_L - R_NODE - 8, GUIDE, extra=step(2, part="wp")))
        o.append(f'<g{step(2, frm=f"0,{D_OBS_U - D_DEV_U}", part="wp")}><circle cx="{f(x)}" cy="{D_DEV_U}" r="{R_NODE}"/></g>')
        o.append(f'<g{step(2, frm=f"0,{D_OBS_L - D_DEV_L}", part="wp")}><circle cx="{f(x)}" cy="{D_DEV_L}" r="{R_NODE}"/></g>')
        o.append(arrow(x, D_DEV_U - R_NODE - 4, x, D_OBS_U + BOX_H / 2 + 3, SEC, drawcls() + step(2, SEAT, part="wp")))
        o.append(arrow(x, D_DEV_L + R_NODE + 4, x, D_OBS_L - BOX_H / 2 - 3, SEC, drawcls() + step(2, SEAT, part="wp")))
    # —— 第 3 步：只在偏离之间连箭头——横向自回归（.32）先，斜向交叉滞后（主形）后；最后是两条稳定水平之间的个体间相关（.32）
    for i in range(3):
        for y in (D_DEV_U, D_DEV_L):
            o.append(arrow(*trim(D_XS[i], y, D_XS[i + 1], y, R_NODE + 4, R_NODE + 3), SEC, drawcls() + step(3, 0, part="ar con")))
    for i in range(3):
        o.append(arrow(*trim(D_XS[i], D_DEV_U, D_XS[i + 1], D_DEV_L, R_NODE + 4, R_NODE + 3), 1.0, drawcls() + step(3, 1, part="cl con ul")))
        o.append(arrow(*trim(D_XS[i], D_DEV_L, D_XS[i + 1], D_DEV_U, R_NODE + 4, R_NODE + 3), 1.0, drawcls() + step(3, 1, part="cl con lu")))
    o.append(bracket(D_CONN, D_PX0 - 8, D_RI_U, D_RI_L, 26, SEC, extra=drawcls() + step(3, 2, part="ri bp")))
    mid = (D_RI_U + D_RI_L) / 2
    o.append(f'<g{step(3, 2, part="ri bp")}>{text(D_CONN, mid - 10, "个体间", INK_VAL)}{text(D_CONN, mid + 10, "相关", INK_VAL)}</g>')
    o.append('</svg>')
    return '\n'.join(o)

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'paths'
    if mode == 'spec':
        BUILD = False
        FS = 17          # 模型设定页的图区窄一些（534 宽，缩放 .95）：17 单位 ≈ 16 px，与全片最小字号一致
    print(paths() if mode == 'paths' else decomp())
