#!/usr/bin/env python3
"""model_to_vals.py — 把 data-model-switch 画法的图改写成 data-vals 画法：同一个对象只留一份，按步列值。

为什么：data-model-switch 给每一步各画一份差异元素，切换时整组交叉淡化。同一个位置的数、字、线型其实是同一个
对象在变，交叉淡化会使标注在同一位置叠印。
改写之后：数逐位滚动、字轨道推移、虚线的空隙合拢成实线（deck_ui.js 的
data-vals），只在某几步才有的元素仍留在 data-model 里。

规则（逐个 <svg data-model-switch="a b c">）：
  · 各步 <g data-model> 里的子元素按「槽位」对齐：<text> 按 (x, y)，其它元素按 d / x,y,width,height 等几何属性。
  · 每一步都有的槽位合成一个元素：文字内容不同 → data-vals="甲|乙|丙"（含 <tspan> 的上标星号写进值里，如 0.40***）；
    属性不同 → data-vals-<属性>（fill-opacity、stroke-opacity、stroke-dasharray）。虚线与实线：实线写成与虚线同周期的
    "8 0"（3 + 5），过渡时空隙合拢。元素保留第 0 步的写法，打印与无脚本时显示它。
  · 一条线在各步只差箭头腿（显著画箭头、不显著只画虚线）：杆合成一条（虚实、深浅过渡），箭头腿单独一条按步淡入淡出。
  · 只在部分步出现的槽位，原样留在 <g data-model> 里。全部合并后不再有 data-model 时，去掉 data-model-switch。
用法：python3 model_to_vals.py <输入.html> [-o 输出.html]   （不给 -o 时写到标准输出）
"""
import argparse, re, sys
import xml.etree.ElementTree as ET

GEOM = {"text": ("x", "y"), "path": ("d",), "line": ("x1", "y1", "x2", "y2"), "rect": ("x", "y", "width", "height"),
        "circle": ("cx", "cy", "r"), "ellipse": ("cx", "cy", "rx", "ry"), "polyline": ("points",), "polygon": ("points",)}
STYLE = ("fill-opacity", "stroke-opacity", "stroke-dasharray", "opacity")

def text_of(el):
    return "".join(el.itertext())

def slot(el):
    tag = el.tag.split("}")[-1]
    return (tag,) + tuple(el.get(a) for a in GEOM.get(tag, ()))

def dash_solid(vals):
    """虚线 "a b" 与实线（无 dasharray）同在：实线写成同周期的 "(a+b) 0"。"""
    dashed = [v for v in vals if v]
    if not dashed or all(vals):
        return vals
    try:
        period = sum(float(x) for x in re.split(r"[ ,]+", dashed[0].strip()) if x)
    except ValueError:
        return vals
    solid = f"{period:g} 0"
    return [v if v else solid for v in vals]

def subpaths(d):
    return [x for x in re.split(r"(?=M)", (d or "").strip()) if x.strip()]

def merge_paths(order, by_slot, models):
    """同一条线在各步只差箭头腿（显著时画箭头、不显著时只画虚线杆）：几何属性 d 不同，按槽位对不上。
    把它们按「第一段（杆）相同」再配一次：杆合成一条（线型、深浅按步过渡），箭头腿单独一条、按步淡入淡出。"""
    shafts = {}
    for key, g in order:
        per = by_slot[key]
        if key[0] != "path" or set(per) == set(models):
            continue
        for m, el in per.items():
            sp = subpaths(el.get("d"))
            if sp:
                shafts.setdefault(sp[0].strip(), {})[m] = (el, key, g)
    out = []
    for shaft, per in shafts.items():
        if set(per) != set(models):
            continue
        els = [per[m][0] for m in models]
        legs = ["".join(subpaths(e.get("d"))[1:]) for e in els]
        out.append((shaft, els, legs, per[models[0]][2], [per[m][1] for m in models]))
    return out

def convert_svg(src):
    root = ET.fromstring(src)
    models = (root.get("data-model-switch") or "").split()
    if len(models) < 2:
        return src, 0
    kids = list(root)
    groups = [g for g in kids if g.get("data-model") in models]
    by_slot, order = {}, []
    for g in groups:
        for el in list(g):
            key = slot(el)
            if key not in by_slot:
                by_slot[key] = {}
                order.append((key, g))
            by_slot[key][g.get("data-model")] = el
    merged, placed = 0, {}
    for key, first_g in order:
        per = by_slot[key]
        if set(per) != set(models):
            continue
        els = [per[m] for m in models]
        base = els[0]
        out = ET.Element(base.tag, dict(base.attrib))
        out.text, out.tail = base.text, None
        for ch in base:
            out.append(ch)
        texts = [text_of(e) for e in els]
        if base.tag.split("}")[-1] == "text" and len(set(texts)) > 1:
            out.set("data-vals", "|".join(texts))
        for a in STYLE:
            vals = [e.get(a) for e in els]
            if len(set(vals)) == 1:
                continue
            if a == "stroke-dasharray":
                vals = dash_solid(vals)
            if all(v is not None for v in vals):
                out.set("data-vals-" + a, "|".join(vals))
        placed.setdefault(id(first_g), []).append(out)
        for m in models:
            per[m].set("data-merged", "1")
        merged += 1
    for shaft, els, legs, first_g, keys in merge_paths(order, by_slot, models):
        base = els[0]
        sh = ET.Element(base.tag, {k: v for k, v in base.attrib.items() if k != "d"})
        sh.set("d", shaft)
        for a in STYLE:
            vals = [e.get(a) for e in els]
            if len(set(vals)) == 1:
                continue
            if a == "stroke-dasharray":
                vals = dash_solid(vals)
            if all(v is not None for v in vals):
                sh.set("data-vals-" + a, "|".join(vals))
        placed.setdefault(id(first_g), []).append(sh)
        leg_d = next((l for l in legs if l), "")
        if leg_d:
            src_el = els[[bool(l) for l in legs].index(True)]
            lg = ET.Element(base.tag, {k: v for k, v in src_el.attrib.items() if k not in ("d", "stroke-dasharray")})
            lg.set("d", leg_d)
            ops = ["1" if l else "0" for l in legs]
            lg.set("opacity", ops[0]); lg.set("data-vals-opacity", "|".join(ops))
            placed[id(first_g)].append(lg)
        for e in els:
            e.set("data-merged", "1")
        merged += 1
    new_kids = []
    for el in kids:
        if el in groups:
            for out in placed.get(id(el), []):
                new_kids.append(out)
            rest = [c for c in el if c.get("data-merged") != "1"]
            if rest:
                g = ET.Element("g", dict(el.attrib))
                for c in rest:
                    g.append(c)
                new_kids.append(g)
        else:
            new_kids.append(el)
    for el in kids:
        root.remove(el)
    for el in new_kids:
        el.tail = "\n"
        root.append(el)
    if not any(e.get("data-model") for e in root.iter()):
        del root.attrib["data-model-switch"]
    root.text = "\n"
    return ET.tostring(root, encoding="unicode", short_empty_elements=True), merged

def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("src"); ap.add_argument("-o", "--out")
    a = ap.parse_args()
    html = open(a.src, encoding="utf-8").read()
    total = [0, 0]

    def repl(m):
        out, n = convert_svg(m.group(0))
        total[0] += 1; total[1] += n
        return out
    html = re.sub(r"<svg\b[^>]*\bdata-model-switch=[^>]*>.*?</svg>", repl, html, flags=re.S)
    (open(a.out, "w", encoding="utf-8") if a.out else sys.stdout).write(html)
    print(f"改写了 {total[0]} 张图，合并了 {total[1]} 个槽位", file=sys.stderr)

if __name__ == "__main__":
    main()
