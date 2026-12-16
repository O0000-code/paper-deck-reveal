#!/usr/bin/env python3
"""cite_explained.py — 屏上的每个引用，同页的口述或备查里要讲清那项研究做了什么、发现了什么（SKILL.md「引用要有内容」）。
读逐页文字稿（### N · 页名或 ### pg-xxx · 页名，块为 **屏上** / **口述** / **备查**）：屏上每个引用的首作者姓，须出现在该页口述或备查里。
**首选 `--deck <index.html>`**：直接读成片，屏上 = 每个 <section> 去掉 <aside class="notes"> 后的可见文字，口述与备查 = 那个 <aside>。逐页稿的「屏上」块是摘要，换了写法或没写的引用会躲过去（案例 G：p10、p13 的「改编自 Leary, 1983」都是这样漏掉的）。
认得的引用写法：(Rubin, 2025) · （Rubin, 2025） · (Rubin & Lee, 2025; Wang et al., 2024) · Rubin (2025) ·
Rubin and Lee (2025) · Rubin et al. (2025) · (王, 2025) · （王等，2025） · 王和李 (2025) ·
（3 题，改编自 Leary, 1983） · (adapted from Davis, 1983)——括号里引用前可以有一小句说明。
  --team <姓>      作者团队自己的论文：口述里提到 作者 / 前作 / 这篇 / 本篇 / 教程 / 后续 也算交代（可重复）
  --alias 英=中    口述里用中文称呼外文作者时登记对应（如 --alias Rubin=鲁宾，可重复）
  --alias-file F   从文件读译名，一行一条「英=中」，# 开头为注释。建议每个项目存一份（如 01_working/cite_aliases.txt），
                   免得每次手敲；zsh 里把整串 --alias 放进一个变量展开不会按空格拆开，案例 G 两次踩到
  --last N         只查到第 N 页（数字标题按页码，命名标题按出现顺序）
这一项只查「提没提到」，讲没讲清由同行审读判断。
用法：python3 cite_explained.py <文字稿.md> [选项]　或　python3 cite_explained.py --deck <deck 目录或 index.html> [选项]
退出码：0 通过；1 有未交代的引用；2 输入不对（一页都没认出、页号或页 key 重复、有屏上块却没有口述块或口述写在屏上之前）。"""
import re, sys

LAT = r"[A-ZÀ-ÖØ-Þ][^\W\d_]*(?:['’\-][^\W\d_]+)*"
HAN = r"[一-鿿]{1,4}?"
AU = rf"(?:{LAT}|{HAN})"
YEAR = r"(?:19|20)\d{2}[a-z]?"
# 括号式：括号里的每一段「作者…, 年份」
PAREN = re.compile(r"[（(]([^()（）]*?" + YEAR + r"[^()（）]*)[)）]")
LEAD = r"(?:[^;；]*?[,，、:：]\s*)?"   # 引用前的一小句说明，如「3 题，」
PREFIX = r"(?:e\.g\.,?|see|cf\.|adapted from|based on|如|见|参见|改编自|采用|引自|源自|出自)?"
PART = re.compile(rf"^\s*{LEAD}{PREFIX}\s*({AU})[^,，;；]*?[,，]\s*{YEAR}(?:\s*[,，]\s*{YEAR})*\s*$")
# 叙述式：作者 (年份)
NARR = re.compile(rf"(?<![\w\u4e00-\u9fff])({AU})(?:(?:\s*,\s*{LAT})*(?:\s*,?\s*(?:&|and)\s*{LAT}|\s*,?\s+et al\.)|\s*(?:和|与)\s*{HAN}|等)?\s*[（(]{YEAR}[)）]")


def take(args, flag):
    out = []
    while flag in args:
        i = args.index(flag); out.append(args[i + 1]); del args[i:i + 2]
    return out


INLINE = re.compile(r'</?(?:em|strong|b|i|sup|sub|a|code)\b[^>]*>', re.I)


def deck_pages(path):
    """成片 → [(页号, 标签, 屏上可见文字, 口述与备查文字)]；只取顶层 <section>。"""
    import html, os
    if os.path.isdir(path):
        path = os.path.join(path, 'index.html')
    src = open(path, encoding='utf-8').read()
    src = re.sub(r'<(script|style)\b.*?</\1>', ' ', src, flags=re.S | re.I)
    tag = re.compile(r'<(/?)section\b([^>]*)>', re.I)
    pages, depth, start, attrs = [], 0, None, ''
    for m in tag.finditer(src):
        if not m.group(1):
            if depth == 0:
                start, attrs = m.end(), m.group(2)
            depth += 1
        else:
            depth -= 1
            if depth == 0 and start is not None:
                body = src[start:m.start()]
                notes = ' '.join(re.findall(r'<aside\b[^>]*class="[^"]*notes[^"]*"[^>]*>(.*?)</aside>', body, flags=re.S | re.I))
                vis = re.sub(r'<aside\b[^>]*class="[^"]*notes[^"]*"[^>]*>.*?</aside>', ' ', body, flags=re.S | re.I)
                text = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', INLINE.sub('', s))))
                cls = re.search(r'class="([^"]*)"', attrs)
                key = next((c for c in (cls.group(1).split() if cls else []) if c.startswith('pg-')), '')
                n = len(pages) + 1
                pages.append((n, f'p{n}' + (f' {key}' if key else ''), text(vis), text(notes)))
    return pages


def main(argv):
    args = argv[:]
    team = take(args, '--team'); alias = dict(a.split('=', 1) for a in take(args, '--alias')); last = take(args, '--last')
    for path in take(args, '--alias-file'):
        for line in open(path, encoding='utf-8'):
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                k, v = line.split('=', 1); alias[k.strip()] = v.strip()
    deck = take(args, '--deck')
    last = int(last[0]) if last else 10**6
    if deck:
        pages = deck_pages(deck[0])
        if not pages:
            print(f'输入错误：{deck[0]} 里没有 <section>'); return 2
        return check([(n, label, vis, talk) for n, label, vis, talk in pages], team, alias, last)
    if not args:
        print(__doc__); return 2
    src = open(args[0], encoding='utf-8').read()
    heading = re.compile(r'^###[ \t]+(\d+|pg-[\w:-]+)[ \t]+·', re.M)
    headings = list(heading.finditer(src))
    if not headings:
        print(f'输入错误：{args[0]} 里没有「### N · 页名」或「### pg-xxx · 页名」格式的页'); return 2
    parts, errors = {}, []
    for i, head in enumerate(headings, 1):
        ident = head.group(1)
        number = int(ident) if ident.isdecimal() else i
        label = f'p{number}' + (f' {ident}' if ident.startswith('pg-') else '')
        key = int(ident) if ident.isdecimal() else ident
        if key in parts:
            errors.append(f'页号或页 key {ident} 出现了两次')
        end = headings[i].start() if i < len(headings) else len(src)
        parts[key] = (number, label, src[head.start():end])
    for _, label, p in parts.values():
        if '**屏上**' in p and '**口述**' not in p:
            errors.append(f'{label} 有屏上块，没有口述块')
        elif '**屏上**' in p and p.index('**口述**') < p.index('**屏上**'):
            errors.append(f'{label} 口述块写在屏上块前面')
    if errors:
        print('输入错误：'); [print('  ·', e) for e in errors]; return 2
    pages = [(number, label, p[p.index('**屏上**'):p.index('**口述**')], p[p.index('**口述**'):])
             for number, label, p in sorted(parts.values()) if '**屏上**' in p]
    return check(pages, team, alias, last)


def check(pages, team, alias, last):
    bad = 0
    for number, label, vis, talk in pages:
        if number > last:
            continue
        cites = {}
        for m in PAREN.finditer(vis):
            for seg in re.split(r'[;；]', m.group(1)):
                a = PART.match(seg)
                if a:
                    cites[seg.strip()] = a.group(1)
        for m in NARR.finditer(vis):
            cites[m.group(0).strip()] = m.group(1)

        def told(sur):
            if sur in talk or (sur in alias and alias[sur] in talk):
                return True
            if re.fullmatch(r'[\u4e00-\u9fff]+', sur):   # 中文没有空格，「根据王等（2025）」认出的是「根据王」：任一尾段（王、据王）出现即可
                if any(sur[i:] in talk for i in range(len(sur))):
                    return True
            return sur in team and re.search('作者|前作|这篇|本篇|教程|后续', talk) is not None
        miss = sorted(c for c, sur in cites.items() if not told(sur))
        if miss:
            bad += 1; print(f'{label} 未交代：', '; '.join(miss))
    print(f'未交代引用的页：{bad}')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
