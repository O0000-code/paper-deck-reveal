#!/usr/bin/env python3
"""template_check.py — 出厂模板自检（取代 1.7 及以前的 template_system_check.py）。
把 deck_scaffold.html + section_templates.html 的全部页型（含封面与结尾，用 section_templates 里那两份替换
scaffold 自带的）装成一份测试 deck（占位符原样、图片换成灰色占位图），然后：
  1 类名对账：出厂样式里的每个 pg-* 都有对应骨架（含可选组件）；没有专属规则的骨架只提示；
  2 渲染检查：hue_scan（无彩色）、token_conformance（字号与颜色只取 token）、layout_audit（游离横线 / 上挤下空 /
    并排不齐 / 盒内裁切）全部通过；D/H 的间距读数直接印出，占位页不以内容密度拦截；
  3 负向对照，三次分开注入，各自要被对应的检查报出、且报的就是注入的那一项（运行出错不算报出）：
      红色字 → hue_scan 与 token_conformance 报 rgb(192, 57, 43)，且字号没有被一起报；
      13px 字 → token_conformance 报 13px，hue_scan 仍是 0；
      游离横线 → layout_audit 的 A 项大于 0。
验收载体是出厂模板，不是某份成片（成片自带修好的副本，拿它验永远是绿的）。
用法：python3 template_check.py [--out <空目录或上次的测试目录>] [--playwright <node_modules>]
退出码：0 全部通过；1 有不通过；2 用法或环境错误（含 --out 指向一个不是本脚本建的非空目录）。"""
import os, re, shutil, struct, subprocess, sys, tempfile, zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]; A = ROOT / 'assets'; S = ROOT / 'scripts'
MARK = '.pdr_template_check'


def gray_png(w=320, h=180, v=0xE5):
    raw = b''.join(b'\x00' + bytes([v, v, v]) * w for _ in range(h))
    def chunk(t, d): return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))


def main(argv):
    args = argv[:]
    def opt(flag, default=None):
        if flag in args:
            i = args.index(flag); v = args[i + 1]; del args[i:i + 2]; return v
        return default
    out = opt('--out'); pw = opt('--playwright', os.environ.get('PLAYWRIGHT_ROOT', ''))
    out = Path(out) if out else Path(tempfile.mkdtemp(prefix='pdr_tplcheck_'))
    if out.exists() and any(out.iterdir()) and not (out / MARK).exists():
        print(f'拒绝：{out} 不是空目录，也不是本脚本上次建的测试目录。换一个空目录，或不给 --out。'); return 2
    fails = []
    # ---------- 1 类名对账 ----------
    tpl = (A / 'section_templates.html').read_text(encoding='utf-8')
    markup = re.sub(r'<!--.*?-->', '', tpl, flags=re.S)
    used = {name for attr in re.findall(r'class="([^"]*)"', markup)
            for name in attr.split() if name.startswith('pg-')}
    styles = [A / name for name in ('layouts.css', 'components.css', 'gen-ui.css')]
    styled = set()
    for path in styles:
        css = re.sub(r'/\*.*?\*/', '', path.read_text(encoding='utf-8'), flags=re.S)
        classes = set(re.findall(r'\.(pg-[\w-]+)', css))
        styled.update(classes)
        for name in sorted(classes - used):
            fails.append(f'类名对账：{path.relative_to(A)} 有 .{name}，骨架里没有这个页型')
    for c in sorted(used - styled): print(f'提示：.{c} 没有专属规则（只用通用的撑满 / 两栏工具），这可以是有意的')
    # ---------- 2 装测试 deck ----------
    if out.exists(): shutil.rmtree(out)
    out.mkdir(parents=True); (out / MARK).write_text('template_check.py 的测试目录，可整个删掉\n', encoding='utf-8')
    shutil.copytree(A / 'reveal', out / 'reveal')
    (out / 'assets').mkdir()
    for d in ['fonts', 'icons']: shutil.copytree(A / d, out / 'assets' / d)
    for f in ['reveal_focus_patch.js', 'spring.js', 'deck_ui.js', 'deck_notes_editor.js']:
        shutil.copy2(A / f, out / 'assets' / f)
    for f in ['tokens.css', 'theme.css', 'layouts.css', 'components.css', 'gen-ui.css', 'motion.css', 'deck.css']:
        shutil.copy2(A / f, out / f)
    (out / 'assets' / 'figs').mkdir(); (out / 'assets' / 'authors').mkdir(); (out / 'interactive').mkdir()
    png = gray_png()
    for d in ['figs', 'authors']: (out / 'assets' / d / 'placeholder.png').write_bytes(png)
    (out / 'interactive' / 'placeholder.html').write_text('<!doctype html><meta charset="utf-8"><body style="margin:0;background:#fff"></body>', encoding='utf-8')
    # 可选示例参与类名对账。默认页型仍在这里验，生成式组件另有 runtime_demo。
    default_markup = re.sub(r'<template\b[^>]*>.*?</template>', '', markup, flags=re.S)
    secs = re.findall(r'<section\b.*?</section>', default_markup, re.S)
    note = '<aside class="notes"><ul><li>〔口述〕</li></ul></aside>\n</section>'
    def prep(s):
        s = re.sub(r'src="assets/(figs|authors)/〔文件名〕"', r'src="assets/\1/placeholder.png"', s)
        s = s.replace('src="interactive/〔name〕.html"', 'src="interactive/placeholder.html"')
        return s[:s.rindex('</section>')] + note
    cover = [prep(s) for s in secs if 'data-template="cover"' in s]
    closing = [prep(s) for s in secs if 'data-template="closing"' in s]
    body = [prep(s) for s in secs if 'data-template="cover"' not in s and 'data-template="closing"' not in s]
    if len(cover) != 1 or len(closing) != 1:
        print('section_templates.html 里封面或结尾骨架不是正好一份'); return 2
    sc = (A / 'deck_scaffold.html').read_text(encoding='utf-8')
    sc, n1 = re.subn(r'<section class="[^"]*\bcover\b[^"]*" data-template="cover">.*?</section>', lambda m: cover[0], sc, count=1, flags=re.S)
    sc, n2 = re.subn(r'<section class="[^"]*\bclosing\b[^"]*" data-template="closing">.*?</section>', lambda m: '\n'.join(body) + '\n' + closing[0], sc, count=1, flags=re.S)
    if n1 != 1 or n2 != 1:
        print('找不到 scaffold 里的封面或结尾页'); return 2
    nc = re.sub(r'<!--.*?-->', '', sc, flags=re.S)
    if len(re.findall(r'<section\b', nc)) != len(re.findall(r'</section>', nc)) or len(re.findall(r'<section\b', nc)) != len(body) + 2:
        print('装出来的 deck 里 <section> 开闭不配对或页数不对，骨架有结构错误'); return 2
    (out / 'index.html').write_text(sc, encoding='utf-8')
    r = subprocess.run([sys.executable, str(S / 'inline_icons.py'), str(out / 'index.html'), str(out / 'assets' / 'icons')], capture_output=True, text=True)
    if r.returncode:
        fails.append(f'inline_icons.py 失败：{(r.stdout + r.stderr).strip()[-300:]}')
    env = dict(os.environ)
    if pw: env['PLAYWRIGHT_ROOT'] = pw

    env_errors = []
    def node(script, *a):
        r = subprocess.run(['node', str(S / script), str(out), *a], capture_output=True, text=True, env=env)
        txt = (r.stdout + r.stderr).strip()
        if r.returncode not in (0, 1):   # 检查自己跑不起来（Playwright、页面加载……）：环境错误，不算通过也不算检出
            env_errors.append(f'{script} {" ".join(a)} 运行出错（exit {r.returncode}）：{(txt.splitlines() or [""])[-1][:200]}')
        return r.returncode, txt, (txt.splitlines() or [''])[-1]

    for script in ['hue_scan.mjs', 'token_conformance.mjs', 'layout_audit.mjs']:
        code, report, tail = node(script)
        print(f'{script:24s} exit {code}  {tail}')
        if script == 'layout_audit.mjs' and code == 1:
            # Generic placeholder text cannot fill every archetype. Keep D/H/I visible,
            # while the normal layout command still fails on D/H/I for a filled deck.
            summary = dict(re.findall(r'\b([A-I]) [^·]+? (\d+)(?= ·|$)', tail))
            if set(summary) == set('ABCDEFGHI') and all(summary[item] == '0' for item in 'ABCEFG'):
                print('  占位页 D/H/I 读数如下，实际成片按硬违规处理')
                page = ''
                for line in report.splitlines():
                    if re.match(r'^p\d', line):
                        page = line
                    elif line.startswith(('  D ', '  H ', '  I ')):
                        print(f'  {page}{line}')
                continue
        if code: fails.append(f'{script} 在出厂模板上不通过（exit {code}）：{tail}（逐页细节：node scripts/{script} {out}）')
    # ---------- 3 负向对照 ----------
    orig = (out / 'deck.css').read_text(encoding='utf-8')
    RED = 'rgb(192, 57, 43)'
    def inject(css):
        (out / 'deck.css').write_text(orig + '\n' + css + '\n', encoding='utf-8')
    def expect(label, ok, detail):
        print(f'负向对照 {label:28s} {"OK" if ok else "FAIL"}  {detail}')
        if not ok: fails.append(f'负向对照失败：{label}（{detail}）')
    inject('.reveal .ui-title{ color: #c0392b !important; }')
    c1, t1, _ = node('hue_scan.mjs'); c2, t2, _ = node('token_conformance.mjs', '--verbose')
    expect('红色字 → hue_scan', c1 == 1 and RED in t1, f'exit {c1}')
    expect('红色字 → token_conformance', c2 == 1 and RED in t2 and '13px' not in t2, f'exit {c2}')
    inject('.reveal .ui-desc{ font-size: 13px !important; }')
    c1, t1, _ = node('hue_scan.mjs'); c2, t2, _ = node('token_conformance.mjs', '--verbose')
    expect('13px → token_conformance', c2 == 1 and '13px' in t2, f'exit {c2}')
    expect('13px → hue_scan 不受影响', c1 == 0, f'exit {c1}')
    inject('.reveal .slide-body > .ui-section{ border-bottom: 1px solid #e5e5e5 !important; }')
    c3, t3, tail3 = node('layout_audit.mjs')
    m = re.search(r'A 游离横线 (\d+)', tail3)
    expect('游离横线 → layout_audit', c3 == 1 and m is not None and int(m.group(1)) > 0, f'exit {c3} · {tail3[:60]}')
    (out / 'deck.css').write_text(orig, encoding='utf-8')
    print(f'\n测试 deck：{out}（{len(body) + 2} 页）')
    if env_errors:
        print('环境错误（检查没跑起来，结论无效）：'); [print('  ·', e) for e in env_errors]; return 2
    if fails:
        print('FAIL'); [print('  ·', f) for f in fails]; return 1
    print('PASS'); return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
