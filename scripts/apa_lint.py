#!/usr/bin/env python3
"""apa_lint.py — APA 7 屏上检查（可见层，不含备注；design_spec.md §8）：
 1 文内引用在括号里「(Author, 2020)」或叙述式「Author (2020)」；括号里作者与年份之间是「, 」；
 2 希腊字母（α β η χ ω …）不斜体——em 里任何位置出现都算，不管 em 带不带属性、里面套了什么；
 3 参考文献里只有文章号（纯数字或 e 开头）的条目，号前要写 Article；
 4 = < > ≤ ≥ 左右两侧都留空格（网址里的不算）。
 5 参考文献中刊名与卷号间的逗号用正体。
按页码编排、确实是页码的条目（如 Science 的单页号）用 --page-numbered "Science, 315" 豁免，可重复。
用法：python3 apa_lint.py <deck 目录或 index.html> [--page-numbered "<条目里的一段字>"]…
退出码：0 通过；1 有问题；2 输入不对（读不到任何 <section>）。"""
import re, sys, html as H
from deck_html import deck_index, read_source

# 作者：拉丁字母开头（含变音字母、连字符、撇号），或 1–4 个汉字
AU = r"(?:[A-ZÀ-ÖØ-Þ][^\W\d_]*(?:['’\-][^\W\d_]+)*|[一-鿿]{1,4}?)"
AUTHORS = AU + r"(?:\s*,\s*" + AU + r")*(?:\s*,?\s*(?:&|and|和|与)\s*" + AU + r")?(?:\s*,?\s+et al\.|等)?"
# 作者 + 逗号 + 年份（逗号后的空格单独判）
CITE = re.compile(r"(?<![\w一-鿿])(" + AUTHORS + r")\s*([,，])(\s*)((?:19|20)\d{2}[a-z]?)(?!\d)(?!\s*年)(?![-/.]\d)")   # 2026-11、2026/11 这类日期不是引用
NOTES = re.compile(r"<aside\b(?=[^>]*\bclass\s*=\s*[\"'][^\"']*\bnotes\b)[^>]*>.*?</aside>", re.S | re.I)
GREEK = re.compile(r'[Ͱ-Ͽἀ-῿]')
URLISH = re.compile(r'https?://|www\.|doi\.org|\w\.\w+/')


def visible_text(s):
    s = re.sub(r'<(p|li|td|th|div|dd|dt|h\d|figcaption|span class="ui-cite")\b', r'\n<\1', s)
    return H.unescape(re.sub(r'<[^>]+>', '', s))


def main(argv):
    args = argv[:]; allow = []
    while '--page-numbered' in args:
        i = args.index('--page-numbered'); allow.append(args[i + 1]); del args[i:i + 2]
    if not args:
        print(__doc__); return 2
    try:
        source = read_source(deck_index(args[0]))
    except OSError as exc:
        print(f'输入错误：{exc}', file=sys.stderr); return 2
    src = re.sub(r'<(?:script|style)\b.*?</(?:script|style)>|<!--.*?-->', '', source, flags=re.S | re.I)
    src = NOTES.sub('', src)   # 只看屏上：脚本、样式、注释、备注都不算
    secs = re.split(r'(?=<section\b)', src)[1:]
    if not secs:
        print(f'输入错误：{args[0]} 里没有 <section>，没有可检查的页'); return 2
    bad = 0
    for i, s in enumerate(secs, 1):
        head = s[:s.find('>') + 1]
        refs = 'refs-page' in head
        text = visible_text(s)
        out = []
        # 1 引用
        if not refs:
            for line in text.splitlines():
                for m in CITE.finditer(line):
                    before = line[:m.start()]
                    depth = before.count('(') + before.count('（') - before.count(')') - before.count('）')
                    if depth <= 0:
                        out.append(f'引用不在括号里：「{line.strip()[:70]}」'); break
                    if m.group(2) == ',' and not m.group(3):
                        out.append(f'引用里逗号后缺空格：「{m.group(0)}」')
        # 2 希腊字母不斜体
        for m in re.finditer(r'<em\b[^>]*>(.*?)</em>', s, re.S):
            inner = H.unescape(re.sub(r'<[^>]+>', '', m.group(1)))
            if GREEK.search(inner):
                out.append(f'希腊字母斜体：<em>{inner.strip()[:20]}</em>')
            if refs and re.search(r'[^\W\d_]\s*[,，]\s*\d+\s*$', inner):
                out.append(f'刊名与卷号之间的逗号须用正体：<em>{inner.strip()}</em>')
        # 3 文章号
        if refs:
            for m in re.finditer(r'<(p|li)\b[^>]*>(.*?)</\1>', s, re.S):
                t = ' '.join(H.unescape(re.sub(r'<[^>]+>', ' ', m.group(2))).split())
                t = re.sub(r'\s+([,.)])', r'\1', t)
                a = re.search(r'\d+(?:\s*\([^)]*\))?\s*,\s*(e?\d{2,})\.(?=\s|$)', t)
                if a and 'Article' not in t and not any(x in t for x in allow):
                    out.append(f'文章号缺 Article：{t[:60]}… {a.group(1)}')
        # 4 运算符两侧空格（参考文献页不判：条目里有网址）
        if not refs:
            for line in text.splitlines():
                for m in re.finditer(r'[=<>≤≥]+', line):
                    tok = m.group(0)
                    if tok in ('->', '<-', '=>') or '-' in tok:
                        continue
                    lo = line.rfind(' ', 0, m.start()) + 1; hi = line.find(' ', m.end()); hi = len(line) if hi < 0 else hi
                    if URLISH.search(line[lo:hi]):
                        continue
                    left_ok = m.start() == 0 or line[m.start() - 1].isspace() or line[m.start() - 1] in '(（[【'
                    right_ok = m.end() == len(line) or line[m.end()].isspace()
                    if not (left_ok and right_ok):
                        out.append(f'运算符两侧缺空格：「{line[max(0, m.start() - 8):m.end() + 8].strip()}」')
        if out:
            bad += len(out); print(f'p{i}:'); [print('   ', x) for x in out[:10]]
    print('合计', bad)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
