#!/usr/bin/env python3
"""把图标占位符 <i class="ic" data-i="名字"></i> 换成内联的 lucide SVG（离线、无运行时请求）。
占位符的属性顺序不限（HTML 注释里的示例不动），可以带别的 class 与属性（id、style、aria-*……），这些都原样搬到生成的 <svg> 上。
幂等：已内联的 <svg … data-i="名字"> 按当前 SVG 文件重新生成，它身上非生成的属性（id、style、额外 class）保留。
用法：python3 inline_icons.py <deck/index.html> [<icons 目录>]
退出码：0 全部处理；1 有占位符没处理成（缺图标文件、写法认不出），文件不写回；2 用法错误。"""
import html as H, os, re, sys

GEN = {'class', 'data-i', 'viewbox', 'fill', 'stroke', 'stroke-width', 'stroke-linecap', 'stroke-linejoin', 'aria-hidden', 'xmlns'}
ATTR = re.compile(r'([^\s=/>]+)(?:\s*=\s*("[^"]*"|\'[^\']*\'|[^\s>]+))?')


def attrs(tag_inner):
    out = []
    for m in ATTR.finditer(tag_inner):
        k, v = m.group(1), m.group(2)
        if v is not None and v[:1] in '"\'':
            v = v[1:-1]
        out.append((k, H.unescape(v) if v is not None else None))
    return out


def main(argv):
    if not argv:
        print(__doc__); return 2
    html = argv[0]
    icons = argv[1] if len(argv) > 1 else os.path.join(os.path.dirname(html), 'assets', 'icons')
    src = open(html, encoding='utf-8').read()
    cache, problems = {}, []

    def inner(name):
        if name not in cache:
            f = os.path.join(icons, name + '.svg')
            if not os.path.exists(f):
                return None
            t = re.sub(r'<!--.*?-->', '', open(f, encoding='utf-8').read(), flags=re.S)
            cache[name] = re.sub(r'\s+', ' ', re.search(r'<svg[^>]*>(.*)</svg>', t, re.S).group(1)).strip()
        return cache[name]

    def build(m, kind):
        a = attrs(m.group(1)); d = dict((k.lower(), v) for k, v in a)
        cls = (d.get('class') or '').split()
        if 'ic' not in cls or 'data-i' not in d:
            return m.group(0)
        name = (d['data-i'] or '').strip()
        if not name or not re.fullmatch(r'[a-z0-9-]+', name):
            problems.append(f'图标名不对：data-i="{name}"（lucide 名，小写字母、数字、连字符）'); return m.group(0)
        body = inner(name)
        if body is None:
            problems.append(f'缺图标文件 {name}.svg（{icons}）'); return m.group(0)
        extra = ''.join(f' {k.lower()}' if v is None else f' {k.lower()}="{H.escape(v, quote=True)}"' for k, v in a if k.lower() not in GEN)
        cls_s = H.escape(' '.join(['ic'] + [c for c in cls if c != 'ic']), quote=True)
        return (f'<svg class="{cls_s}" data-i="{name}"{extra} viewBox="0 0 24 24" fill="none" stroke="currentColor" '
                f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{body}</svg>')

    n0 = 0
    def rep_i(m):
        nonlocal n0; r = build(m, 'i'); n0 += r is not m.group(0) and r != m.group(0); return r
    def on_code(f, text):   # HTML 注释里的示例占位符不动
        return ''.join(seg if seg.startswith('<!--') else f(seg) for seg in re.split(r'(<!--.*?-->)', text, flags=re.S))
    src = on_code(lambda t: re.sub(r'<i\b([^>]*)>\s*</i>', rep_i, t, flags=re.I), src)
    src = on_code(lambda t: re.sub(r'<svg\b([^>]*\bdata-i\b[^>]*)>.*?</svg>', lambda m: build(m, 'svg'), t, flags=re.S | re.I), src)
    left = [m.group(0) for m in re.finditer(r'<i\b[^>]*\bdata-i\b[^>]*>', re.sub(r'<!--.*?-->', '', src, flags=re.S), re.I)]
    if left:
        problems.append(f'{len(left)} 个占位符没处理成，例：{left[0][:80]}')
    if problems:
        print('未写回：'); [print('  ·', p) for p in dict.fromkeys(problems)]; return 1
    open(html, 'w', encoding='utf-8').write(src)
    print(f'inlined {n0} new icon placeholders; {len(re.findall(r"<svg class=.ic", src))} icons total')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
