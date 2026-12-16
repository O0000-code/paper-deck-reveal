#!/usr/bin/env python3
"""检查脚本的回归测试：每个用例是一条曾经被静默放过（或被误报）的具体输入，来自 1.8.0 的两轮代码审查。
一页样本只放一种缺陷，断言核对的是那一页、那一类诊断——撤掉对应的那一处修复，对应的用例就会失败。
改了 scripts/ 下任一检查，跑一遍：
  python3 -m unittest tests/test_check_scripts.py          （浏览器部分需要 Playwright：PLAYWRIGHT_ROOT=<node_modules>）
PDR_SCRIPTS_DIR=<目录> 换一套脚本来跑（用来证明这些用例在旧脚本上会变红）。"""
import importlib.util, json, os, re, shutil, struct, subprocess, sys, tempfile, unittest, zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]; A = ROOT / 'assets'
S = Path(os.environ.get('PDR_SCRIPTS_DIR', ROOT / 'scripts'))
C2 = ROOT / 'tests' / 'fixtures' / 'c2'
C4 = ROOT / 'tests' / 'fixtures' / 'c4'
C5 = ROOT / 'tests' / 'fixtures' / 'c5'
PW = os.environ.get('PLAYWRIGHT_ROOT', '')


def run(*cmd, env=None):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, env=env)
    return r.returncode, r.stdout + r.stderr


def page(body, cls='content', attrs=''):
    return f'<section class="{cls}"{attrs}><h2 class="t2"><span class="ex">样本</span></h2><div class="slide-body">{body}</div></section>'


GRID = '<div style="display:grid;grid-template-columns:1fr 1fr;gap:24px">{}</div>'
# ---------------------------------------------------------------- 浏览器检查的样本 deck：一页一种缺陷
SLIDES = [
    ('uncounted', page('<p class="ui-body" style="color:#c0392b">不计页数的页里的红字</p>', attrs=' data-visibility="uncounted"')),
    ('clean', page('<div class="cols2"><div class="col"><p class="ui-section">左</p><div class="ui-card"><p class="ui-body">左</p></div></div>'
                   '<div class="col"><p class="ui-section">右</p><div class="ui-card"><p class="ui-body">右</p></div></div></div>')),
    ('oklch', page('<div style="width:120px;height:40px;background:oklch(62% 0.25 30)"></div>')),
    ('p3', page('<p class="ui-body" style="color:color(display-p3 1 0 0)">广色域红字</p>')),
    ('gradient', page('<div style="width:120px;height:40px;background:linear-gradient(red, blue)"></div>')),
    ('hidden', page('<p class="ui-body" style="visibility:hidden;color:red;font-size:13px">隐藏</p><p class="ui-body" style="opacity:0;color:red;font-size:13px">透明</p>'
                    '<div style="opacity:0"><p class="ui-body" style="color:red;font-size:13px">父元素透明</p><span class="fx-ps-size"></span></div>')),
    ('iframe_svg', page('<iframe src="interactive/svg.html" style="width:600px;height:300px;border:0"></iframe>')),
    ('iframe_pseudo', page('<iframe src="interactive/pseudo.html" style="width:600px;height:300px;border:0"></iframe>')),
    ('stack', '<section><section class="content"><h2 class="t2"><span class="ex">栈 1</span></h2><div class="slide-body"><p class="ui-body">干净</p></div></section>'
              '<section class="content"><h2 class="t2"><span class="ex">栈 2</span></h2><div class="slide-body"><p class="ui-body" style="color:#c0392b">纵向子页里的红字</p></div></section></section>'),
    ('stackbg', '<section style="background:#c0392b"><section class="content" style="background:transparent"><h2 class="t2"><span class="ex">父栈红底</span></h2>'
                '<div class="slide-body"><p class="ui-body">子页本身干净</p></div></section></section>'),
    ('pseudo_size', page('<p class="ui-body"><span class="fx-ps-size"></span>正文</p>')),
    ('pseudo_color', page('<p class="ui-body"><span class="fx-ps-color"></span>正文</p>')),
    ('section_pseudo', page('<p class="ui-body">正文</p>', cls='content fx-sec')),
    ('srgb', page('<p class="ui-body" style="color:color(srgb 0.25098 0.25098 0.25098)">与 #404040 等价的写法</p>')),
    ('textclip', page('<div class="ui-card" style="height:60px;overflow:hidden;display:block">一行<br>两行<br>三行<br>四行<br>五行</div>')),
    ('innerclip', page('<div class="ui-card"><p class="ui-body" style="height:28px;overflow:hidden">第一行<br>第二行<br>第三行</p></div>')),
    ('topclip', page('<div class="ui-card" style="margin:40px"><div style="margin-top:-36px;width:80px;height:30px;background:#eee"></div></div>')),
    ('leftclip', page('<div class="ui-card" style="margin:40px"><div style="margin-left:-36px;width:80px;height:30px;background:#eee"></div></div>')),
    ('elemclip', page('<div class="ui-card"><div style="height:30px;overflow:hidden"><div style="height:100px;width:80px;background:#eee"></div></div></div>')),
    ('axisok', page('<div class="ui-card"><p class="ui-body" style="width:100px;overflow-y:clip;overflow-x:visible;white-space:nowrap">横向伸出去但没被裁的一行字</p></div>')),
    ('cards', page('<div style="display:flex;gap:24px;align-items:flex-start"><div class="ui-card" style="flex:1;height:100px"></div>'
                   '<div class="ui-card" style="flex:1;height:150px"></div></div>')),
    # 两列外壳等高（网格默认拉伸），里面的卡片一高一矮；不用 .cols2——它会把列里的卡片拉到同高，渲染出来本来就是齐的
    ('shells', page(GRID.format('<div><div class="ui-card" style="height:150px"></div></div><div><div class="ui-card" style="height:300px"></div></div>'))),
    ('headtop', page(GRID.format('<div><p class="ui-section">左</p><div class="ui-card" style="height:300px"></div></div>'
                                 '<div><p class="ui-section">右</p><div class="ui-card" style="height:250px;margin-top:50px"></div></div>'))),
    ('headfig', page(GRID.format('<div><p class="ui-section">左</p><figure class="ui-figure"><div class="frame"><div style="height:120px;background:#eee"></div></div><figcaption>Fig. 1</figcaption></figure></div>'
                                 '<div><p class="ui-section">右</p><div class="ui-card" style="height:400px"></div></div>'))),
    ('grid2x2', page('<div style="display:grid;grid-template-columns:1fr 1fr;gap:8px 24px">' + '<div class="ui-card" style="height:50px"></div>' * 4 + '</div>')),
    ('coverrule', '<section class="cover pg-cover"><div class="cv-main"><h1>Title</h1>'
                  '<div class="cv-rule" style="border-top:1px solid #ddd;width:200px;height:0"></div></div></section>'),
    ('bgrule', page('<p class="ui-body">上</p><div style="height:1px;background:#ddd;width:400px"></div><p class="ui-body">下</p>')),
    # I：两条短条目被 space-between 摊满一张高卡（案例 G 的作者页）；同样的列表按内容定高不报
    ('spreadgap', page('<div class="ui-card" style="height:420px;display:flex;flex-direction:column"><ul class="ui-items plain spread">'
                       '<li class="ui-item"><p class="ui-body">甲</p></li><li class="ui-item"><p class="ui-body">乙</p></li></ul></div>')),
    ('spreadok', page('<div class="ui-card"><ul class="ui-items plain spread">'
                      '<li class="ui-item"><p class="ui-body">甲</p></li><li class="ui-item"><p class="ui-body">乙</p></li></ul></div>')),
]
DECK_CSS = ('.reveal .fx-ps-size::before{ content: "结果"; font-size: 13px; color: var(--ink-3); }\n'
            '.reveal .fx-ps-color::before{ content: "结果"; font-size: var(--fs-sm); color: #999999; }\n'
            '.reveal section.fx-sec::before{ content: "注"; font-size: 13px; color: #999999; position: absolute; left: 0; top: 0; }\n')
FX = {'svg.html': '<svg width="200" height="100"><line x1="0" y1="50" x2="200" y2="50" stroke="red" stroke-width="4"/></svg>',
      'pseudo.html': '<style>.d::before{content:"";display:block;width:50px;height:20px;background:red}</style><div class="d"></div>'}


def labels():   # 报告里的页号：顶层第 h 页写 h，纵向栈第 h 页的第 v 个子页写 h.v
    nums = {}
    for h, (name, html) in enumerate(SLIDES, 1):
        kids = len(re.findall(r'<section\b', html)) - 1
        if kids > 0:
            for v in range(1, kids + 1): nums[f'{name}{v}'] = f'{h}.{v}'
        else:
            nums[name] = str(h)
    return nums


def build(dirpath, slides_html, deck_css=''):
    d = Path(dirpath)
    shutil.copytree(A / 'reveal', d / 'reveal')
    (d / 'assets').mkdir(); shutil.copytree(A / 'fonts', d / 'assets' / 'fonts')
    for f in ['reveal_focus_patch.js', 'deck_notes_editor.js', 'spring.js', 'deck_ui.js', 'deck_charts.js', 'page_gsap.js']: shutil.copy2(A / f, d / 'assets' / f)
    shutil.copytree(A / 'vendor', d / 'assets' / 'vendor')   # 骨架默认载入的动效层（1.9.4 起）
    for f in ['tokens.css', 'theme.css', 'layouts.css', 'components.css', 'motion.css']: shutil.copy2(A / f, d / f)
    (d / 'deck.css').write_text(deck_css, encoding='utf-8')
    (d / 'interactive').mkdir()
    for f, body in FX.items():
        (d / 'interactive' / f).write_text(f'<!doctype html><meta charset="utf-8"><body style="margin:0;background:#fff">{body}</body>', encoding='utf-8')
    sc = (A / 'deck_scaffold.html').read_text(encoding='utf-8')
    sc, n = re.subn(r'<section class="cover pg-cover".*?<section class="closing".*?</section>', lambda m: '\n'.join(slides_html), sc, count=1, flags=re.S)
    built = len(re.findall(r'<section\b', re.sub(r'<!--.*?-->', '', sc, flags=re.S)))
    want = sum(len(re.findall(r'<section\b', h)) for h in slides_html)
    if n != 1 or built != want:   # 样本没装进去，后面的断言就全是空转
        raise RuntimeError(f'样本 deck 装配失败：替换 {n} 次，页面 {built} 个，应为 {want}')
    (d / 'index.html').write_text(sc, encoding='utf-8')
    return d


def pages_in(out, pat):
    return {m.group(1) for m in re.finditer(pat, out, re.M)}


def blocks(out):
    """把逐页报告切成 {页号: 该页的报告文本}（三个浏览器脚本都以 p<页号> 开头）。"""
    res, cur = {}, None
    for line in out.splitlines():
        m = re.match(r'^p(\d+(?:\.\d+)?)\b', line)
        if m: cur = m.group(1); res[cur] = res.get(cur, '') + line + '\n'; continue
        if cur and line.startswith(' '): res[cur] += line + '\n'
        else: cur = None
    return res


def playwright_ok():
    if not PW: return False
    return run('node', '-e', "require('module').createRequire(require('path').resolve(process.argv[1], 'loader.cjs'))('playwright')", PW)[0] == 0


@unittest.skipUnless(playwright_ok(), '没有 Playwright（设 PLAYWRIGHT_ROOT=<node_modules>）')
class BrowserChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix='pdr_checks_')
        cls.deck = build(Path(cls.tmp) / 'main', [h for _, h in SLIDES], DECK_CSS)
        cls.n = labels()
        env = dict(os.environ, PLAYWRIGHT_ROOT=PW)
        cls.hue = run('node', S / 'hue_scan.mjs', cls.deck, env=env)
        cls.tok = run('node', S / 'token_conformance.mjs', cls.deck, '--verbose', env=env)
        cls.lay = run('node', S / 'layout_audit.mjs', cls.deck, env=env)
        clean = [SLIDES[1][1]]
        cls.shell = run('node', S / 'hue_scan.mjs', build(Path(cls.tmp) / 'shell', clean, '.reveal .slides{ background: #c0392b !important; }\n'), env=env)
        cls.over = run('node', S / 'token_conformance.mjs', build(Path(cls.tmp) / 'over', clean, ':root{ --fs-base: 13px; }\n'), '--verbose', env=env)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def report(self, which, name):
        return blocks(getattr(self, which)[1]).get(self.n[name], '')

    # hue_scan
    def test_hue_reports_each_case(self):
        want = {'uncounted': 'rgb(192, 57, 43)', 'oklch': 'backgroundColor', 'p3': 'color', 'gradient': 'backgroundImage',
                'iframe_svg': 'stroke', 'iframe_pseudo': '::before', 'stack2': 'rgb(192, 57, 43)', 'stackbg1': 'backgroundColor'}
        for name, key in want.items():
            self.assertIn(key, self.report('hue', name), f'hue_scan 在 {name} 漏报 {key}\n{self.hue[1][-1500:]}')
        self.assertEqual(self.hue[0], 1)

    def test_hue_spares(self):
        for name in ['clean', 'hidden', 'stack1', 'srgb']:
            self.assertEqual(self.report('hue', name), '', f'hue_scan 误报 {name}')

    def test_hue_page_shell(self):
        self.assertEqual(self.shell[0], 1, f'纸面（.slides）的红底没报\n{self.shell[1][-800:]}')

    # token_conformance
    def test_token_reports_each_case(self):
        want = {'uncounted': 'rgb(192, 57, 43)', 'p3': 'rgb(', 'pseudo_size': '13px', 'pseudo_color': 'rgb(153, 153, 153)',
                'section_pseudo': '13px', 'stack2': 'rgb(192, 57, 43)'}
        for name, key in want.items():
            self.assertIn(key, self.report('tok', name), f'token_conformance 在 {name} 漏报 {key}\n{self.tok[1][-1500:]}')
        self.assertNotIn('13px', self.report('tok', 'pseudo_color'))
        self.assertEqual(self.tok[0], 1)

    def test_token_spares(self):
        for name in ['clean', 'hidden', 'stack1', 'srgb']:
            self.assertEqual(self.report('tok', name), '', f'token_conformance 误报 {name}：{self.report("tok", name)}')

    def test_token_override_cannot_move_baseline(self):
        code, out = self.over
        self.assertEqual(code, 1, f'deck.css 改写 --fs-base 骗过了基准\n{out[-800:]}'); self.assertIn('13px', out)

    # layout_audit
    def test_layout_reports_each_case(self):
        want = {'textclip': '  E ', 'innerclip': '  E ', 'topclip': '  E ', 'leftclip': '  E ', 'elemclip': '  E ',
                'cards': '容器底差', 'shells': '容器底差', 'headtop': '容器顶差', 'coverrule': '  A ', 'bgrule': '  A '}
        for name, key in want.items():
            self.assertIn(key, self.report('lay', name), f'layout_audit 在 {name} 漏报 {key.strip()}\n{self.lay[1][-2500:]}')
        self.assertEqual(self.lay[0], 1)

    def test_layout_distributed_space(self):
        self.assertIn('  I ', self.report('lay', 'spreadgap'), f'layout_audit 没报出均分的空隙\n{self.report("lay", "spreadgap")}')
        self.assertNotIn('  I ', self.report('lay', 'spreadok'), f'layout_audit 误报按内容定高的列表：{self.report("lay", "spreadok")}')

    def test_layout_spares(self):
        for name, letters in {'clean': 'ACE', 'axisok': 'E', 'headfig': 'C', 'grid2x2': 'C'}.items():
            got = self.report('lay', name)
            for L in letters:
                self.assertNotIn(f'  {L} ', got, f'layout_audit 在 {name} 误报 {L}：{got}')

    # template_check：出厂模板全绿，三组负向对照各自报出（R16 #4 #26）
    def test_template_check_full_run(self):
        d = Path(self.tmp) / 'tpl'
        code, out = run(sys.executable, S / 'template_check.py', '--out', d, env=dict(os.environ, PLAYWRIGHT_ROOT=PW))
        self.assertEqual(code, 0, out[-2000:])
        self.assertEqual(len(re.findall(r'^负向对照 .* OK ', out, re.M)), 5, out[-2000:])
        self.assertIn('（30 页）', out)


# ---------------------------------------------------------------- 文本检查
CLEAN_NOTES = '<aside class="notes" data-x="a"><p>p=.05</p></aside>'   # 备注里的写法不该影响屏上检查


def sec(body, cls='content', notes=CLEAN_NOTES):
    return f'<section class="{cls}"><h2>t</h2><div class="slide-body">{body}</div>{notes}</section>\n'


class TextChecks(unittest.TestCase):
    def lint(self, script, content, *extra, suffix='.html'):
        with tempfile.NamedTemporaryFile('w', suffix=suffix, delete=False, encoding='utf-8') as f:
            f.write(content)
        try:
            return run(sys.executable, S / script, f.name, *extra)
        finally:
            os.unlink(f.name)

    def expect(self, script, bodies, code_want, layer=None, **kw):
        for b in bodies:
            code, out = self.lint(script, sec(b, **kw))
            self.assertEqual(code, code_want, f'{script} 对「{b}」应退出 {code_want}\n{out}')
            if layer: self.assertIn(layer, out, f'{script} 报的不是{layer}：{out}')

    # apa_lint
    def test_apa_operators(self):
        self.expect('apa_lint.py', ['<p>p&gt;.05</p>', '<p>p&lt; .05</p>', '<p>p &lt;.05</p>', '<p>p =.05</p>', '<p>p= .05</p>'], 1)

    def test_apa_greek_italic(self):
        self.expect('apa_lint.py', ['<p><em class="stat">α</em></p>', '<p><em><span>α</span></em></p>', '<p><em>η<sup>2</sup></em></p>'], 1)

    def test_apa_citations(self):
        self.expect('apa_lint.py', ['<p>如 鲁宾等, 2025 所述</p>', '<p>Müller, 2025 认为</p>', '<p>(Wang et al.,2025)</p>'], 1)

    def test_apa_article_numbers(self):
        self.expect('apa_lint.py', ['<p class="reference">A, B. (2024). T. <em>J, 10</em>, 22. https://doi.org/x</p>',
                                    '<p>C, D. (2024). T. <em>J, 10</em>, 1234. <a href="https://doi.org/x">DOI</a></p>'], 1, cls='content refs-page')

    def test_apa_clean_and_offscreen_ignored(self):
        self.expect('apa_lint.py', ['<p>p = .05，(Rubin, 2025)，Rubin (2025)，η<sup>2</sup> = .04，Google Scholar，2026-11</p>'], 0)
        code, out = self.lint('apa_lint.py', '<section><p>正常</p></section><script>let x=1;</script><!-- a=1 -->')
        self.assertEqual(code, 0, out)

    def test_apa_no_sections_is_input_error(self):
        self.assertEqual(self.lint('apa_lint.py', '<p>p=.05</p>')[0], 2)

    # claim_lint：负例的备注是干净的，报错必须来自屏上
    def test_claim_equivalence_flagged(self):
        self.expect('claim_lint.py', ['<p>未检出显著差异，因此两组效果相同。</p>', '<p>两组效果相同，并不影响后续分析。</p>',
                                      '<p>两组改善幅度相当。</p>', '<p>两组同样有效。</p>', '<p>两组没有差异。</p>', '<p>两组模式相同。</p>',
                                      '<p>改善幅度一致。</p>', '<p>未检出显著差异说明两组效果相同。</p>', '<p>两组效果相同，你是否同意？</p>',
                                      '<p>两组<strong>没有差异</strong>。</p>', '<p>两组<strong>同样有效</strong>。</p>'], 1, layer='屏上')

    def test_claim_correct_wording_spared(self):
        self.expect('claim_lint.py', ['<p>There was no significant difference between groups.</p>', '<p>结果并非完全相同。</p>',
                                      '<p>不能认为两组效果相同。</p>', '<p>假设两组效果相同。</p>', '<p>两组变化幅度未检出显著差异。</p>',
                                      '<p>贝叶斯因子支持「没有差别」。</p>', '<p>情绪上得到的好处是不是一样。</p>', '<p>两组效果相同吗？</p>',
                                      '<p>因为没有检出显著差异，并不能直接说明两组没有差异。</p>'], 0)

    def test_claim_notes_layer(self):
        code, out = self.lint('claim_lint.py', sec('<p>正文</p>', notes='<aside class="notes"><p>两组效果相同。</p></aside>'))
        self.assertEqual(code, 1); self.assertIn('备注', out)

    def test_claim_no_sections_is_input_error(self):
        self.assertEqual(self.lint('claim_lint.py', '<p>两组效果相同</p>')[0], 2)

    # cite_explained
    def test_cite_forms(self):
        md = ('### 1 · a\n**屏上**\nRubin (2025) 发现\n**口述**\n无\n### 2 · b\n**屏上**\n（Rubin, 2025）\n**口述**\n无\n'
              '### 3 · c\n**屏上**\n(王, 2025)\n**口述**\n无\n### 4 · d\n**屏上**\n(Rubin, 2025)\n**口述**\nRubin 让被试……\n'
              '### 5 · e\n**屏上**\nHu, Ho, et al. (2026)\n**口述**\n无\n### 6 · f\n**屏上**\n根据王等（2025）的发现\n**口述**\n王让被试完成任务\n')
        code, out = self.lint('cite_explained.py', md, suffix='.md')
        self.assertEqual(code, 1); self.assertEqual(pages_in(out, r'^p(\d+) 未交代'), {'1', '2', '3', '5'}, out)

    def test_cite_prefixed_citation(self):
        # 案例 G：「（3 题，改编自 Leary, 1983）」旧正则认不出，p10、p13 两处漏报
        for told, status in (('无', 1), ('改编自利里 1983 年的量表', 0)):
            md = f'### 1 · a\n**屏上**\n负面评价（3 题，改编自 Leary, 1983）；共情 (adapted from Davis, 1983)\n**口述**\n{told}，戴维斯\n'
            code, out = self.lint('cite_explained.py', md, '--alias', 'Leary=利里', '--alias', 'Davis=戴维斯', suffix='.md')
            self.assertEqual(code, status, out)
        md = '### 1 · a\n**屏上**\n（3 题，改编自 Leary, 1983）\n**口述**\n无\n'
        self.assertIn('Leary, 1983', self.lint('cite_explained.py', md, suffix='.md')[1])

    def test_cite_alias_file(self):
        md = '### 1 · a\n**屏上**\n(Rubin et al., 2025)\n**口述**\n鲁宾等人让被试读一条回复\n'
        self.assertEqual(self.lint('cite_explained.py', md, suffix='.md')[0], 1)
        with tempfile.NamedTemporaryFile('w', suffix='.txt', delete=False, encoding='utf-8') as f:
            f.write('# 译名\nRubin=鲁宾\n')
        try:
            self.assertEqual(self.lint('cite_explained.py', md, '--alias-file', f.name, suffix='.md')[0], 0)
        finally:
            os.unlink(f.name)

    def test_cite_deck_mode(self):
        # 直接读成片：屏上 = section 去掉 notes；口述与备查 = notes。逐页稿摘要没写的引用也查得到
        page = ('<div class="reveal"><div class="slides">'
                '<section class="content pg-pilot"><p>共情 <span class="ui-cite">（3 题，改编自 <em>Davis</em>, 1983）</span></p>'
                '<aside class="notes"><p>{talk}</p></aside></section>'
                '<section class="content pg-x"><p>无引用</p><aside class="notes"><p>x</p></aside></section>'
                '</div></div>')
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / 'index.html'
            for talk, status in (('先看前测', 1), ('题目改编自 Davis 1983 年的人际反应指数', 0)):
                f.write_text(page.format(talk=talk), encoding='utf-8')
                for target in (f, Path(d)):
                    code, out = run(sys.executable, S / 'cite_explained.py', '--deck', target)
                    self.assertEqual(code, status, out)
                    if status:
                        self.assertIn('p1 pg-pilot 未交代', out)
            f.write_text('<p>no sections</p>', encoding='utf-8')
            self.assertEqual(run(sys.executable, S / 'cite_explained.py', '--deck', f)[0], 2)

    def test_cite_input_errors(self):
        for md in ['## 页 1\n(Rubin, 2025)\n', '### 1 · a\n**屏上**\n(Rubin, 2025)\n',
                   '### 1 · a\n**屏上**\nx\n**口述**\ny\n### 1 · b\n**屏上**\nx\n**口述**\ny\n',
                   '### 1 · a\n**口述**\n无\n**屏上**\n(Rubin, 2025)\n']:
            self.assertEqual(self.lint('cite_explained.py', md, suffix='.md')[0], 2, md)

    # inline_icons
    def icons(self, src):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / 'index.html'; f.write_text(src, encoding='utf-8')
            code, out = run(sys.executable, S / 'inline_icons.py', f, A / 'icons')
            return code, out, f.read_text(encoding='utf-8')

    def test_inline_icons_variants_and_attrs(self):
        code, out, got = self.icons('<p><i data-i="check" class="ic"></i><i class="ic" data-i="check" aria-hidden="true" id="a1"></i>'
                                    '<I CLASS="ic" DATA-I="check"></I><svg class="ic" data-i="check" id="next" style="width:40px"><path d="x"/></svg></p>'
                                    '<!-- <i class="ic" data-i="示例"></i> -->')
        self.assertEqual(code, 0, out); self.assertNotRegex(got.split('<!--')[0], r'(?i)<i\b')
        for a in ['id="a1"', 'id="next"', 'style="width:40px"']: self.assertIn(a, got)

    def test_inline_icons_escapes_attributes(self):
        code, out, got = self.icons('<i class="ic a&quot;b" data-i="check"></i>')
        self.assertEqual(code, 0, out); self.assertIn('class="ic a&quot;b"', got)

    def test_inline_icons_failure_writes_nothing(self):
        for src in ['<i class="ic" data-i="check"></i><i class="ic" data-i="no-such-icon"></i>', '<i class="ic" data-i></i>']:
            code, out, got = self.icons(src)
            self.assertEqual(code, 1, out); self.assertEqual(got, src, '失败时文件被改写了')


@unittest.skipUnless(playwright_ok(), '没有 Playwright（设 PLAYWRIGHT_ROOT=<node_modules>）')
class AlignmentChecks(unittest.TestCase):
    CSS = """
    .c2-row { display: grid; grid-template-columns: 1fr 1fr; gap: 24px; }
    .c2-row > .g-card { height: 105px; padding: 16px; background: #eee; }
    .c2-row p { margin: 0; }
    .c2-grid { display: grid; gap: 12px; }
    .c2-badge { display: inline-block; padding-inline: 12px; border-radius: 8px; background: #eee; }
    """

    def test_first_lines_and_column_start_before_and_after(self):
        with tempfile.TemporaryDirectory() as tmp:
            for edition, want in [('before', 1), ('after', 0)]:
                with self.subTest(edition=edition):
                    raw = (C2 / f'layout-{edition}.html').read_text(encoding='utf-8')
                    path = build(Path(tmp) / edition, [raw], self.CSS)
                    status, out = run('node', S / 'layout_audit.mjs', path)
                    self.assertEqual(status, want, out)
                    if want:
                        pages = blocks(out)
                        self.assertRegex(pages['1'], 'F .*Tab「02长期效应」')
                        self.assertRegex(pages['2'], r'G .*起点差 9\.0px')
                        self.assertRegex(pages['3'], r'F .*首行顶差 26\.0px')
                    else:
                        self.assertIn('F 同排首行顶不齐 0 · G 同列起点近似对齐 0', out)

    def test_ignored_element_and_deliberate_indent(self):
        raw = (C2 / 'layout-before.html').read_text(encoding='utf-8')
        raw = raw.replace('padding-top:32px"><p>', 'padding-top:32px"><p data-audit-ignore>')
        raw = raw.replace('class="c2-row"><div class="g-card"><p>同一个主题',
                          'class="c2-row" data-audit-ignore><div class="g-card"><p>同一个主题')
        raw = raw.replace('padding-left:25px', 'padding-left:52px')
        with tempfile.TemporaryDirectory() as tmp:
            path = build(Path(tmp) / 'clean', [raw], self.CSS)
            status, out = run('node', S / 'layout_audit.mjs', path)
        self.assertEqual(status, 0, out)


class C2TextChecks(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='pdr_c2_')
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name)

    def copy_text(self, name, text):
        path = self.path / name
        path.write_text(text, encoding='utf-8')
        return path

    def voice(self, deck, *args):
        # The public defaults use only the bundled word list.
        return run(sys.executable, S / 'screen_voice_lint.py', deck, *args)

    def test_voice_before_r10_and_final(self):
        status, out = self.voice(C2 / 'voice-before.html')
        self.assertEqual(status, 1, out)
        for key, category, phrase in [
            ('pg-why-sc', '口号式碎片', '问长期，测一般的那一种'),
            ('pg-sample2', '口语问句标签', '样本从哪来'),
            ('pg-quad', '词表措辞', '混淆还是中介'),
            ('pg-quad', '词表措辞', '作者的两难'),
        ]:
            self.assertRegex(out, rf'屏上 p\d+ {key} ｜ {category} ｜ [^\n]*{phrase}')
        self.assertEqual(self.voice(C2 / 'voice-after.html'), (0, '合计命中 0\n'))

    def test_voice_layers_and_sentence_boundaries(self):
        raw = """<section id="tone">
        <p>不是受试者的原话。</p><p>而是这类句式的一个例子。</p>
        <p>第一行只做描述。</p><p>这是问卷要问的内容。</p>
        <p hidden>作者的两难</p>
        <aside id="other" class="example notes"><p>看这些系数有多大。</p>
        <h3>备注</h3><p>不是这个，而是那个。</p></aside>
        </section>"""
        deck = self.copy_text('tone.html', raw)
        self.assertEqual(self.voice(deck, '--notes'), (0, '合计命中 0\n'))
        deck = self.copy_text('tone.html', raw.replace(
            '看这些系数有多大。', '与其<em>说</em>是变化，不如说是差异。'))
        status, out = self.voice(deck, '--notes')
        self.assertEqual(status, 1, out)
        self.assertIn('口述 p1 tone ｜ 对比框架', out)
        self.assertIn('合计命中 1', out)

    def test_voice_wordlist_and_genre_section(self):
        words = self.copy_text('words.txt', '# 字面词条\n特殊口号\nlabel: 文学标签\n')
        decided = self.copy_text('decided.md', """## 汇报 deck / 汇报文字稿
- 标题里的评价词：示例词 · 独立词
## 论文
- 示例：论文术语 · 不应命中
""")
        deck = self.copy_text('words.html', '<section class="pg-w"><h3>示例词</h3>'
                              '<p>论文术语和文学标签。</p><p>特殊口号</p></section>')
        status, out = run(sys.executable, S / 'screen_voice_lint.py', deck,
                          '--wordlist', words, '--blacklist', decided)
        self.assertEqual(status, 1, out)
        self.assertIn('合计命中 2', out)
        self.assertIn('词表措辞 ｜ 示例词', out)
        self.assertIn('词表措辞 ｜ 特殊口号', out)

    def budget(self, deck, plan=C2 / 'plan.md', *args):
        return run(sys.executable, S / 'notes_budget_check.py', '--deck', deck, '--plan', plan, *args)

    def test_two_part_budget_and_50_percent_overrun(self):
        deck = C2 / 'notes.html'
        status, out = self.budget(deck)
        self.assertEqual(status, 0, out)
        self.assertIn('p1 pg-rq · 265 字', out)
        source = deck.read_text(encoding='utf-8')
        start = source.index('<li>', source.index('<aside'))
        first = source[start:source.index('</li>', start) + len('</li>')]
        add = re.sub('[^\u4e00-\u9fff]', '', (first * 4))[:133]
        red = self.copy_text('extended.html', source[:start] + f'<li>{add}</li>' + source[start:])
        status, out = self.budget(red)
        self.assertEqual(status, 1, out)
        self.assertRegex(out, r'p1 pg-rq · 398 字 .*超出容差')

    def test_forbidden_note_blocks_and_key_binding(self):
        source = (C2 / 'notes.html').read_text(encoding='utf-8')
        point = source.index('<li>', source.index('<aside'))
        source = ('<section class="section-divider"><h2>过渡</h2></section>' + source[:point]
                  + '<li>口述</li><li>⏱ 65 s</li><li>要点：先讲样本</li>'
                  + '<li>操作提醒：翻页</li><li>时长：65 秒</li>' + source[point:])
        status, out = self.budget(self.copy_text('old-labels.html', source))
        self.assertEqual(status, 1, out)
        self.assertIn('p2 pg-rq · 265 字', out)
        for text in ['提词区出现 ⏱', '「要点」段', '「操作提醒」段', '「时长」段']:
            self.assertIn(text, out)
        self.assertNotIn('缺本页预算', out)

    def test_provenance_report_needs_tag_on_screen(self):
        """1.9.5：备注说这页有论文之外的东西（为汇报做的模拟、按公开数据算的数），屏上要有 .ui-prov；软报告。"""
        page = ('<section class="content pg-sim"><h2>模拟</h2><p>两种模型的估计{tag}</p>'
                '<aside class="notes"><ul><li>口述。</li><li><strong>备注</strong><ul>'
                '<li>问：这是论文的吗？→ 不是，是为汇报做的模拟。</li></ul></li></ul></aside></section>')
        deck = '<section class="cover"><h1>T</h1></section>' + page
        status, out = run(sys.executable, S / 'visible_text_lint.py', self.copy_text('prov.html', deck.format(tag='')))
        self.assertEqual(status, 0, out)
        self.assertIn('F 来历未标（软）：1 页', out)
        self.assertIn('备注提到「为汇报做」', out)
        tagged = deck.format(tag='<span class="ui-prov is-add">汇报补充</span>')
        status, out = run(sys.executable, S / 'visible_text_lint.py', self.copy_text('prov-ok.html', tagged))
        self.assertIn('F 来历未标（软）：0 页', out)
        plain = deck.format(tag='').replace('是为汇报做的模拟', '论文没有解释为什么')
        status, out = run(sys.executable, S / 'visible_text_lint.py', self.copy_text('prov-plain.html', plain))
        self.assertIn('F 来历未标（软）：0 页', out)
        # 案例 F 第 26 页的原话；注释里的伪标签、ui-provider 不算标签；跨段不拼词（Codex 审查 2026-12-10）
        real = deck.format(tag='').replace('是为汇报做的模拟', '按公开数据和作者代码重跑的')
        for name, variant, want in [
                ('prov-p26.html', real, 1),
                ('prov-comment.html', real.replace('<h2>模拟</h2>', '<h2>模拟</h2><!-- .ui-prov -->'), 1),
                ('prov-lookalike.html', real.replace('{tag}', '').replace('估计', '估计<span class="ui-provider">x</span>'), 1),
                ('prov-split.html', deck.format(tag='').replace('是为汇报做的模拟', '这些是我们</li><li>算的是均值'), 0),
                # 案例 G v1.3 的写法：只认动词搭配时一处都不中（1.9.7）
                ('prov-osf.html', deck.format(tag='').replace('是为汇报做的模拟', '用 OSF 公开数据复算的总差异'), 1),
                ('prov-paren.html', deck.format(tag='').replace('是为汇报做的模拟', '平均 48 对 54 个词（公开数据）'), 1)]:
            status, out = run(sys.executable, S / 'visible_text_lint.py', self.copy_text(name, variant))
            self.assertEqual(status, 0, out)
            self.assertIn(f'F 来历未标（软）：{want} 页', out)
            if want:
                self.assertIn('第 2 页', out)

    def test_page_question_cap_and_closing_quick_reference(self):
        """1.9.5：案例 F 上台版每页 3–18 问、全片 151 条，台上一次没找到；提词区每页 ≤2 问，结尾页要有问答速查。"""
        source = (C2 / 'notes.html').read_text(encoding='utf-8')
        extra = '<li>问：第三问？→ 一句话。</li>'
        three = source.replace('</ul></li></ul></aside>', extra + '</ul></li></ul></aside>', 1)
        status, out = self.budget(self.copy_text('three.html', three))
        self.assertEqual(status, 1, out)
        self.assertIn('提词区 3 问 > 2', out)
        status, out = self.budget(self.copy_text('three-ok.html', three), C2 / 'plan.md', '--page-questions', '3')
        self.assertEqual(status, 0, out)
        backup = three.replace('<section class="pg-rq"', '<section data-visibility="uncounted" class="pg-rq"', 1)
        self.assertNotEqual(backup, three)
        status, out = self.budget(self.copy_text('backup.html', backup))
        self.assertNotIn('问 >', out)
        closing = '<section class="closing"><h2>Thank you</h2><aside class="notes"><ul><li>谢谢大家。</li>{}</ul></aside></section>'
        plan = self.copy_text('plan2.md', (C2 / 'plan.md').read_text(encoding='utf-8') + '| closing:Thank you | Thank you | 一句带过 | 4 | 1 |\n')
        status, out = self.budget(self.copy_text('no-quick.html', source + closing.format('')), plan)
        self.assertEqual(status, 1, out)
        self.assertIn('结尾页备注没有「问答速查」', out)
        quick = '<li><strong>问答速查</strong><ul><li><strong>测量</strong><ul><li>原题？→ 第 15 页</li></ul></li></ul></li>'
        status, out = self.budget(self.copy_text('quick.html', source + closing.format(quick)), plan)
        self.assertEqual(status, 0, out)
        self.assertNotIn('重复的备注段', out)
        # 已有普通备注、速查里又有三条「问：」：速查条目不占每页问数，也不进口述（Codex 审查 2026-12-10）
        full = ('<li><strong>备注</strong><ul><li>操作：按 → 翻备用页</li></ul></li>'
                '<li><strong>问答速查</strong><ul><li>问：甲？→ 第 2 页</li><li>问：乙？→ 第 3 页</li><li>问：丙？→ 第 4 页</li></ul></li>')
        status, out = self.budget(self.copy_text('quick-full.html', source + closing.format(full)), plan)
        self.assertEqual(status, 0, out)
        self.assertRegex(out, r'p2 closing:Thank you · 4 字')
        self.assertNotIn('重复的备注段', out)
        # 只提到速查四个字、没有条目，不算有速查
        status, out = self.budget(self.copy_text('quick-empty.html', source + closing.format('<li>详见问答速查</li>')), plan)
        self.assertEqual(status, 1, out)
        self.assertIn('结尾页备注没有「问答速查」', out)
        # 汇报人自写模式只跑时间相关检查
        status, out = self.budget(self.copy_text('no-quick-ua.html', source + closing.format('')), plan, '--user-authored')
        self.assertEqual(status, 0, out)

    def test_numbered_manuscript_and_legacy_timer(self):
        manuscript = self.copy_text('manuscript.md', '### 1 · 研究问题\n\n**口述**（⏱ 65 s · 必讲）\n')
        status, out = self.budget(C2 / 'notes.html', manuscript)
        self.assertEqual(status, 0, out)
        for seconds, want in [(70, 0), (60, 1)]:
            old_plan = self.copy_text('old.md', '时段: 20 min\n\n| 页序 | 页 | 层级 | 预算 |\n'
                                      f'|---|---|---|---|\n| 1 | 研究问题 | 必讲 | {seconds} |\n')
            status, out = self.budget(C2 / 'notes-legacy.html', old_plan, '--form', 'cue', '--user-authored')
            self.assertEqual(status, want, out)
            if want:
                self.assertIn('⏱ 70s ≠ 时间表 60s', out)


class DeckPagesChecks(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='pdr_c2_pages_')
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.deck = self.root / 'index.html'
        # Generate the two-space lines so checkout and editor whitespace policies
        # cannot strip the byte sequence this round-trip test must preserve.
        fixture = (C2 / 'pages.html').read_text(encoding='utf-8')
        padded = fixture.replace('\n\n</section>', '\n  \n</section>')
        self.original = padded.replace('\n', '\r\n').encode('utf-8')
        self.deck.write_bytes(self.original)

    def cmd(self, *args, want=0):
        status, out = run(sys.executable, S / 'deck_pages.py', self.deck, *args)
        self.assertEqual(status, want, out)
        return out

    def get_bytes(self, key):
        result = subprocess.run([sys.executable, S / 'deck_pages.py', self.deck, 'get', key], capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr.decode())
        return result.stdout

    def test_park_unpark_move_and_preserve_original_bytes(self):
        source = self.get_bytes('pg-rq')
        self.assertIn(b'<aside class="notes">', source)
        self.assertIn(b'\r\n  \r\n</section>', source)
        self.assertIn('2\tpg-rq\t研究问题\tnotes 有', self.cmd('list'))
        self.cmd('park', 'pg-rq')
        archive = self.root / 'parked.html'
        self.assertIn(source, archive.read_bytes())
        self.assertIn(b'&quot;after&quot;: &quot;pg-bg2&quot;', archive.read_bytes())
        self.assertEqual((self.root / '.before-park-pg-rq.html').read_bytes(), self.original)
        self.cmd('get', 'pg-rq', want=2)
        self.cmd('unpark', 'pg-rq')
        self.assertIn('2\tpg-rq', self.cmd('list'))
        self.assertEqual(self.get_bytes('pg-rq'), source)
        self.assertNotIn(source, archive.read_bytes())
        self.assertIn(source, (self.root / '.before-unpark-pg-rq-parked.html').read_bytes())
        self.cmd('move', 'pg-rq', '--after', 'pg-why-sc')
        self.assertIn('3\tpg-rq', self.cmd('list'))
        self.assertEqual(self.get_bytes('pg-rq'), source)
        self.assertEqual(self.deck.read_bytes().count('<!-- 页间保留注释 -->'.encode()), 2)

    def test_insert_put_and_reject_unsafe_edits(self):
        incoming = self.root / 'new.html'
        incoming.write_text('<section id="new" class="pg-other"><h3>新页</h3>\n</section>', encoding='utf-8')
        self.cmd('insert', '--after', 'pg-bg2', incoming)
        self.assertIn('2\tnew\t新页\tnotes 无', self.cmd('list'))
        before = self.deck.read_bytes()
        self.cmd('insert', '--after', 'pg-bg2', incoming, want=2)
        self.cmd('move', 'pg-rq', '--after', 'pg-rq', want=2)
        self.cmd('put', '不存在', incoming, want=2)
        self.assertEqual(self.deck.read_bytes(), before)
        previous = self.get_bytes('pg-rq')
        incoming.write_text('<section class="pg-rq" data-template="content">'
                            '<h2>新标题</h2>\n  </section>', encoding='utf-8')
        self.cmd('put', 'pg-rq', incoming)
        self.assertIn('3\tpg-rq\t新标题\tnotes 有', self.cmd('list'))
        start = previous.index(b'<aside')
        end = previous.index(b'</aside>') + len(b'</aside>')
        self.assertIn(previous[start:end], self.get_bytes('pg-rq'))
        self.assertEqual((self.root / '.before-put-pg-rq.html').read_bytes(), before)

    def test_fallback_key_and_first_page_restore(self):
        source = self.deck.read_bytes().replace(b'class="content pg-bg2"', b'class="content"', 1)
        self.deck.write_bytes(source)
        key = 'content:研究背景'
        self.assertIn(f'1\t{key}', self.cmd('list'))
        first = self.get_bytes(key)
        self.cmd('park', key)
        self.cmd('unpark', key)
        self.assertEqual(self.get_bytes(key), first)
        self.assertIn(f'1\t{key}', self.cmd('list'))
        self.cmd('park', key)
        self.cmd('unpark', key, '--after', 'pg-why-sc')
        self.assertIn(f'3\t{key}', self.cmd('list'))
        self.assertEqual(len(list(self.root.glob('.before-park-*.html'))), 3)

class TemplateCheckGuards(unittest.TestCase):
    """R16 #1 #5：不需要浏览器的两项。"""
    def test_refuses_foreign_nonempty_dir(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / 'keep.txt').write_text('别删我', encoding='utf-8')
            code, out = run(sys.executable, S / 'template_check.py', '--out', d)
            self.assertEqual(code, 2, out); self.assertEqual((Path(d) / 'keep.txt').read_text(encoding='utf-8'), '别删我')

    def test_placeholder_png_decodes(self):
        spec = importlib.util.spec_from_file_location('tc', S / 'template_check.py'); tc = importlib.util.module_from_spec(spec); spec.loader.exec_module(tc)
        png = tc.gray_png(); self.assertEqual(png[:8], b'\x89PNG\r\n\x1a\n')
        i, idat, w, h = 8, b'', None, None
        while i < len(png):
            n, = struct.unpack('>I', png[i:i + 4]); t = png[i + 4:i + 8]; d = png[i + 8:i + 8 + n]
            self.assertEqual(struct.unpack('>I', png[i + 8 + n:i + 12 + n])[0], zlib.crc32(t + d) & 0xffffffff, f'{t} CRC 不对')
            if t == b'IHDR': w, h = struct.unpack('>II', d[:8])
            if t == b'IDAT': idat += d
            i += 12 + n
        self.assertEqual(len(zlib.decompress(idat)), h * (1 + 3 * w))

class C4TextChecks(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.deck = Path(self.tmp.name) / 'deck'
        self.deck.mkdir()
        self.index = self.deck / 'index.html'

    def call(self, script, *args):
        return run(sys.executable, S / script, *args)

    def test_text_cli_dir_index_and_legacy_flags(self):
        good = sec('<p>普通正文。</p>', notes='<aside class="notes"><p>正文</p></aside>')
        bad = good.replace('普通正文。', '这是预览版。两组效果相同。两组并非不同，而是相同。p=.05')
        plan = self.deck / 'plan.md'
        plan.write_text('| 页序 | 预算 |\n|---|---|\n| 1 | 2 |\n', encoding='utf-8')
        for script in ['visible_text_lint.py', 'screen_voice_lint.py', 'apa_lint.py',
                       'claim_lint.py', 'notes_budget_check.py']:
            options = ('--plan', plan, '--rate', '60') if script == 'notes_budget_check.py' else ()
            legacy = [('--deck', self.index)] if script in ('visible_text_lint.py', 'notes_budget_check.py') else []
            for status, content in [(1, bad.replace('>正文</', '>' + '讲述' * 20 + '</', 1)), (0, good)]:
                self.index.write_text(content, encoding='utf-8')
                for variant in [(self.deck,), (self.index,), *legacy]:
                    with self.subTest(script=script, input=variant, status=status):
                        code, out = self.call(script, *variant, *options)
                        self.assertEqual(code, status, out)

    def test_citation_named_headings_and_last(self):
        source = (C4 / 'citations.md').read_text(encoding='utf-8')
        manuscript = self.deck / 'slides.md'
        for fixed in (False, True):
            manuscript.write_text(source.replace('这一页比较', 'Lee 比较') if fixed else source, encoding='utf-8')
            code, out = self.call('cite_explained.py', manuscript)
            self.assertEqual(code, int(not fixed), out)
            self.assertIn(f'未交代引用的页：{int(not fixed)}', out)
            if not fixed:
                self.assertIn('p2 pg-rq 未交代： Lee, 2026', out)
                self.assertEqual(self.call('cite_explained.py', manuscript, '--last', '1')[0], 0)
        manuscript.write_text(source + source[source.index('### pg-rq'):], encoding='utf-8')
        self.assertEqual(self.call('cite_explained.py', manuscript)[0], 2)

    def test_apa_journal_comma(self):
        text = '<section class="refs-page"><p>A. (2024). T. <em>Journal of Consumer Research, 52</em>(2), 1–5.</p></section>'
        for status, content in [(1, text), (0, text.replace(', 52', '</em>, <em>52'))]:
            self.index.write_text(content, encoding='utf-8')
            code, out = self.call('apa_lint.py', self.deck)
            self.assertEqual(code, status, out)
            self.assertEqual('刊名与卷号之间的逗号须用正体' in out, bool(status), out)

    def test_budget_spoken_plus_operation_and_exemptions(self):
        plan = self.deck / 'plan.md'
        plan.write_text('语速: 60 字/分\n\n| 页 key | 操作秒 | 口述秒 |\n|---|---|---|\n'
                        '| pg-rq | 18 | 12 |\n| pg-flow | 60 | 10 |\n| pg-divider | — | 25 |\n', encoding='utf-8')
        pages = ('<section id="pg-rq"><aside class="notes"><p>这里报研究问题</p></aside></section>'
                 '<section id="pg-flow"><iframe></iframe><aside class="notes"><p>开始</p></aside></section>'
                 '<section id="pg-divider" class="section-divider"><aside class="notes"><p>过渡</p></aside></section>')
        for status, content in [(1, pages), (0, pages.replace('这里报研究问题', '这里报告的是一项研究问题'))]:
            self.index.write_text(content, encoding='utf-8')
            code, out = self.call('notes_budget_check.py', self.deck, '--plan', plan)
            self.assertEqual(code, status, out)
            self.assertIn('预算 30s（口述 12s + 操作 18s）', out)
            self.assertIn('p2 pg-flow · 2 字 ≈ 2.0s / 预算 70s（口述 10s + 操作 60s） · 估时仅报数', out)
            self.assertIn('p3 pg-divider · 2 字 ≈ 2.0s / 预算 25s · 估时仅报数', out)
            self.assertEqual(out.count('超出容差'), status, out)

    def test_term_visibility_and_occurrence_count(self):
        deck = ('<div class="slides"><section id="pg-rq"><p>让<strong>机器</strong>朋友回答，机器朋友发言。</p>'
                '<p hidden>聊天帮手</p><p style="opacity:0">聊天帮手</p><p>旁观者留下。</p>'
                '<aside class="notes"><p>口述：AI 搭档提供支持。</p><h3>备注（问到再用）</h3>'
                '<p>聊天帮手</p></aside></section></div>')
        for status, content in [(1, deck), (0, deck.replace('<strong>机器</strong>朋友', '自动化系统')
                                           .replace('机器朋友', '自动化系统').replace('AI 搭档', '自动化系统'))]:
            self.index.write_text(content, encoding='utf-8')
            code, out = self.call('term_lint.py', '--ledger', C4 / 'terms.md', self.deck)
            self.assertEqual(code, status, out)
            self.assertEqual(out.count('p1 pg-rq ｜ 屏上 ｜ 「机器朋友」'), 2 if status else 0, out)
            self.assertEqual(out.count('p1 pg-rq ｜ 口述 ｜ 「AI 搭档」'), status, out)
            self.assertIn(f'禁用叫法命中 {3 if status else 0} 处', out)

    def test_css_collision_and_legacy_report(self):
        theme = self.deck / 'theme.css'
        theme.write_text('@media (min-width: 100px) { .reveal .chain .ch-concl {background: #eee; margin-top: 12px} }',
                         encoding='utf-8')
        (self.deck / 'deck.css').write_text('.reveal .ui-alert.ch-concl { display: flex; }', encoding='utf-8')
        red, out = self.call('css_collision.py', self.deck, '--static')
        self.assertEqual(red, 1, out)
        self.assertIn('deck.css  .reveal .ui-alert.ch-concl', out)
        self.assertIn('theme.css .reveal .chain .ch-concl  → background, margin-top', out)
        self.assertEqual(self.call('css_collision.py', self.index, '--static', '--allow', 'ch-concl')[0], 0)
        (self.deck / 'deck.css').write_text('.reveal .ui-alert.research-conclusion {display:flex}', encoding='utf-8')
        self.assertEqual(self.call('css_collision.py', self.deck, '--static')[0], 0)
        code, report = self.call('css_collision.py', '--legacy-report')
        self.assertEqual(code, 0, report)
        self.assertIn('  .reveal .chain .ch-concl\n', report)
        self.assertNotIn('  .reveal .slides section\n', report)
        theme.write_text('.reveal :is(.g-tabs-pill, .absent) { display:block }\n'
                         '.reveal [class~="retired-card"] { color:black }', encoding='utf-8')
        code, report = self.call('css_collision.py', self.deck, '--legacy-report')
        self.assertEqual(code, 0, report)
        self.assertIn('[class~="retired-card"]', report)
        self.assertNotIn('.g-tabs-pill', report)

    def test_package_excludes_work_files_and_keeps_dependencies(self):
        interactive = self.deck / 'interactive'
        interactive.mkdir()
        keep = ['_assets/by-index.svg', 'interactive/_stimuli_s1.js', 'interactive/_asset.png',
                'interactive/_from_js.mp3', 'interactive/_nested/live.js',
                'assets/vendor/deck-charts-1.1.0.iife.js', 'assets/vendor/deck-charts-LICENSES.txt']
        drop = ['_sections.html', '_refs.html', '_sample_sections.html', '_probe_hero.html',
                '_gen/generated.html', 'interactive/_s1_flow.src.html', 'interactive/_unused.js', '_qa_test/a.png',
                'assets/vendor/deck-charts-1.0.0.iife.js']   # 升级后留下的旧库：v1.3、v1.4 两次都靠手删
        for name in keep + drop:
            path = self.deck / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text('placeholder', encoding='utf-8')
        self.index.write_text('<div class="reveal"><div class="slides"><section>'
                              '<img src="_assets/by-index.svg"><iframe src="interactive/flow.html"></iframe>'
                              '<script src="assets/vendor/deck-charts-1.1.0.iife.js"></script>'
                              '</section></div></div>', encoding='utf-8')
        (interactive / 'flow.html').write_text('<script src="_stimuli_s1.js"></script><img srcset="_asset.png 1x">'
                                                '<script src="_nested/live.js"></script><script>// "_unused.js"</script>', encoding='utf-8')
        (interactive / '_stimuli_s1.js').write_text('const media = "_from_js.mp3";', encoding='utf-8')
        (interactive / '_s1_flow.src.html').write_text('<script src="_unused.js"></script>', encoding='utf-8')
        output = self.deck.parent / 'package'
        code, out = run('zsh', S / 'package_deck.sh', self.deck, output)
        self.assertEqual(code, 0, out)
        self.assertEqual([name for name in keep if not (output / name).is_file()], [])
        self.assertEqual([name for name in drop + ['_gen'] if (output / name).exists()], [])
        self.assertTrue(all((self.deck / name).is_file() for name in drop))


@unittest.skipUnless(playwright_ok(), '没有 Playwright（设 PLAYWRIGHT_ROOT）')
class C4BrowserChecks(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def test_browser_cli_paths_and_resolution(self):
        for fixed in (False, True):
            style = '' if fixed else ' style="color:#c0392b"'
            deck = build(self.root / str(fixed), [page(f'<p class="ui-body"{style}>正文</p>')])
            env = dict(os.environ)
            env.pop('PLAYWRIGHT_ROOT', None)
            root = Path(PW)
            parent = root.parent if root.name == 'node_modules' else root
            modules = parent / 'node_modules'
            for script in ('hue_scan.mjs', 'token_conformance.mjs'):
                for target, explicit, fallback in [(deck, modules, None),
                                                   (deck / 'index.html', parent, None),
                                                   (deck / 'index.html', None, modules),
                                                   (deck, None, parent)]:
                    args = ('--playwright', explicit) if explicit else ()
                    run_env = dict(env, PLAYWRIGHT_ROOT=str(fallback)) if fallback else env
                    code, out = run('node', S / script, target, *args, env=run_env)
                    self.assertEqual(code, int(not fixed), (script, target, explicit, fallback, out))

    def test_layout_card_void_and_block_gap(self):
        source = (C4 / 'layout.html').read_text(encoding='utf-8')
        common = """
          .c4-sparse, .c4-dense {position:relative;box-sizing:border-box;height:240px;padding:16px}
          .c4-dense {display:flex;align-items:center}
          .reveal .content .c4-gap {display:flex;flex-direction:column;justify-content:start}
          .c4-gap > div {height:72px}
        """
        for fixed in (False, True):
            edits = ('.c4-sparse:not([data-audit-ignore]){height:100px}\n.reveal .content .c4-gap {gap:64px}' if fixed
                     else '.reveal .content .c4-gap {gap:117px}')
            deck = build(self.root / str(fixed), [source], common + edits)
            code, out = run('node', S / 'layout_audit.mjs', deck / 'index.html', '--playwright', PW)
            self.assertEqual(code, int(not fixed), out)
            if not fixed:
                self.assertRegex(blocks(out)['1'], r'D Tab「求助的障碍」.*卡内空隙（卡底）')
                self.assertRegex(blocks(out)['2'], r'H .*块间空洞 117\.0px')
                self.assertRegex(blocks(out)['3'], r'D div\.g-study\b.*卡内空隙（卡底）')
                self.assertIn('D 卡内空隙 2', out)
            else:
                self.assertIn('D 卡内空隙 0', out)
                self.assertIn('H 块间空洞 0', out)

    def test_display_number_glyph_alignment(self):
        source = ('<section class="content"><div class="c4-row"><div class="g-card"><p class="c4-num">48</p></div>'
                  '<div class="g-card"><p class="c4-heading">TITLE</p></div></div></section>')
        css = """
          .c4-row { display:grid;grid-template-columns:1fr 1fr }
          .c4-row .g-card {height:90px;padding:12px}
          .c4-row p {margin:0;font-family:Arial,sans-serif;line-height:1}
          .c4-row .c4-num {font-size:48px}
          .c4-row .c4-heading {font-size:20px;margin-top:3px}
        """
        for fixed in (False, True):
            deck = build(self.root / str(fixed), [source], css if fixed else css.replace('3px', '20px'))
            code, out = run('node', S / 'layout_audit.mjs', deck)
            self.assertEqual(code, int(not fixed), out)
            self.assertIn(f'F 同排首行顶不齐 {int(not fixed)}', out)

    def test_svg_effective_size(self):
        diagram = ('<svg width="280" height="220" viewBox="0 0 560 440"><g transform="scale(1.55)">'
                   '<text x="10" y="40" font-size="16">中介标签</text>'
                   '<g opacity="0"><text x="10" y="80" font-size="5">隐藏</text></g></g></svg>')
        for fixed in (False, True):
            deck = build(self.root / str(fixed), [page(diagram.replace('1.55', '2') if fixed else diagram)])
            path = deck / 'index.html' if fixed else deck
            code, out = run('node', S / 'token_conformance.mjs', path, '--playwright', PW)
            self.assertEqual(code, int(not fixed), out)
            self.assertIn(f'SVG 有效字号低于 16px 总数 {int(not fixed)}', out)
            if not fixed:
                self.assertIn('SVG 字号 12.40px < 16px（原 16px）「中介标签」', out)

    def test_boundary_key_handoff_stops_probe(self):
        frame = (C4 / 'interaction.html').read_text(encoding='utf-8')
        config = self.root / 'interaction.json'
        config.write_text(json.dumps({'maxSteps': 8, 'advanceKey': 'ArrowRight'}), encoding='utf-8')
        slides = ['<section class="interactive-slide" data-state="iframe" data-template="interactive">'
                  '<iframe src="interactive/flow.html" style="width:600px;height:300px;border:0"></iframe></section>',
                  '<section class="closing" data-template="closing"><h2>结束</h2></section>']
        for fixed in (False, True):
            deck = build(self.root / str(fixed), slides)
            shutil.copy2(A / 'gen-ui.css', deck / 'gen-ui.css')
            for name in ('spring.js', 'deck_ui.js'):
                shutil.copy2(A / name, deck / 'assets' / name)
            for path in (deck / 'interactive').glob('*.html'):
                path.unlink()
            # A red case emits no handoff and must exhaust the probe. The green case
            # sends the same boundary message as the real Raveendhran interactions.
            (deck / 'interactive' / 'flow.html').write_text(
                frame.replace('/* HANDOFF */', 'parent.postMessage({revealNav: "next"}, "*");') if fixed else frame,
                encoding='utf-8')
            output = self.root / f'{fixed}-qa'
            code, out = run('node', S / 'render_qa.mjs', deck / 'index.html', '--out', output,
                            '--phase', '1', '--interaction-config', config)
            self.assertEqual(code, 0, out)  # Reaching the step cap is a P2 diagnostic.
            report = json.loads((output / 'render_qa_report.json').read_text(encoding='utf-8'))
            result = report['meta']['interactions'][0]
            self.assertEqual(result['stepsUsed'], 3 if fixed else 8, report)
            self.assertEqual(result['handedOffTo'], 2 if fixed else None, report)
            self.assertEqual(len(list(output.glob('interaction_s01_step*.png'))), 3 if fixed else 8)
            self.assertEqual(any(item['area'] == 'boundary-nav' for item in report['issues']), not fixed)


@unittest.skipUnless(playwright_ok(), '没有 Playwright（设 PLAYWRIGHT_ROOT）')
class C5BrowserChecks(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='pdr_c5_')
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def fixture(self, name):
        return (C5 / f'{name}.html').read_text(encoding='utf-8')

    def qa_deck(self, edition, slides):
        deck = build(self.root / edition, slides)
        shutil.copy2(A / 'gen-ui.css', deck / 'gen-ui.css')
        for name in ('spring.js', 'deck_ui.js'):
            shutil.copy2(A / name, deck / 'assets' / name)
        for path in (deck / 'interactive').glob('*.html'):
            path.unlink()
        return deck

    def test_card_max_gap_and_visibility(self):
        css = """
          .g-card {box-sizing:border-box;height:310px;padding:16px}
          .ch-stat {display:flex;flex-direction:column;align-items:flex-start}
          .reveal .ch-stat p {margin:0}
          .ch-bars {margin-top:auto}
          .pg-lineage-map .g-card {height:auto}
        """
        source = self.fixture('card-v11')
        # The two red cards have matching geometry but belong to different tab states.
        content = source[source.index('<div class="g-card'):source.rindex('</section>')]
        tabs = ('<section class="content"><div role="tablist">'
                '<button id="first" role="tab" aria-selected="true">负面遭遇</button>'
                '<button id="next" role="tab" onclick="document.getElementById(\'next-panel\').hidden=false;'
                'document.getElementById(\'first-panel\').hidden=true">求助障碍</button></div>'
                '<div id="first-panel" role="tabpanel" aria-labelledby="first">' + content + '</div>'
                '<div id="next-panel" hidden role="tabpanel" aria-labelledby="next">' + content + '</div></section>')
        deck = build(self.root / 'gaps', [tabs, self.fixture('card-f')], css)
        code, out = run('node', S / 'layout_audit.mjs', deck, '1')
        self.assertEqual(code, 1, out)
        for tab in ('负面遭遇', '求助障碍'):
            self.assertIn(f'Tab「{tab}」 div.g-card.ch-stat 卡内空隙（中间）', out)
        self.assertIn('D 卡内空隙 2', out)
        code, out = run('node', S / 'layout_audit.mjs', deck, '2')
        self.assertEqual(code, 0, out)
        self.assertIn('D 卡内空隙 0', out)

    def test_card_top_gap_and_atomic_figure_table(self):
        css = """
          .g-card {box-sizing:border-box;height:320px;display:flex;flex-direction:column;justify-content:flex-end}
          .g-card figure, .g-card table {height:100%;width:100%;margin:0}
          .g-card figure {display:flex;flex-direction:column;justify-content:space-between}
          .g-card td {vertical-align:top}
        """
        charts = [
            '<div class="g-card"><figure><p>量尺上端</p><figcaption>量尺下端</figcaption></figure></div>',
            '<div class="g-card ui-table-wrap"><table><tr><td>表格上行</td></tr><tr><td>表格下行</td></tr></table></div>',
        ]
        deck = build(self.root / 'regions', [page('<div class="g-card"><p>结论</p></div>'), *map(page, charts)], css)
        code, out = run('node', S / 'layout_audit.mjs', deck)
        self.assertEqual(code, 1, out)
        self.assertIn('div.g-card 卡内空隙（卡顶）', blocks(out).get('1', ''), out)
        self.assertIn('D 卡内空隙 1', out)

    def test_css_reports_only_rendered_theme_selectors(self):
        source = self.fixture('collision')
        theme = ('.reveal .chain .ch-concl, .reveal .chain .ch-concl::before { background: #eee; max-width: 44em }\n'
                 '.reveal .study-block .b { color: #444 }\n'
                 '.reveal .gloss { font-style: italic }\n'
                 '@media print { .reveal .chain .ch-concl { padding: 10px } }')
        css = '.reveal .slide-body.chain, .reveal .ch-concl, .reveal .b, .reveal .gloss { display: block }'
        for fixed in (False, True):
            deck = build(self.root / str(fixed), [source], css)
            if fixed:
                for file in ('index.html', 'deck.css'):
                    path = deck / file
                    path.write_text(path.read_text(encoding='utf-8').replace('ch-concl', 'qc-next')
                                    .replace('slide-body.chain', 'slide-body.qchain')
                                    .replace('slide-body chain', 'slide-body qchain'), encoding='utf-8')
            (deck / 'theme.css').write_text(theme, encoding='utf-8')
            code, out = run(sys.executable, S / 'css_collision.py', deck / 'index.html')
            self.assertEqual(code, int(not fixed), out)
            self.assertIn(f'实际撞名规则 {0 if fixed else 1} 条', out)
            self.assertNotIn('.study-block .b', out)
            self.assertNotIn('padding: 10px', out)
            if not fixed:
                self.assertIn('.ch-concl::before', out)
                self.assertIn('设置 background: #eee; max-width: 44em', out)
                self.assertIn('p1  div.ui-alert.is-inline.ch-concl', out)

    def test_same_kind_uses_pg_class_then_template(self):
        pages = re.findall(r'<section\b.*?</section>', self.fixture('drift'), re.S)
        for edition in ('original', 'drift', 'template'):
            with self.subTest(edition=edition):
                slides = pages.copy()
                if edition == 'drift':
                    slides[1] = slides[1].replace('pg-dots"', 'pg-dots changed"')
                if edition == 'template':
                    slides[:2] = [html.replace('pg-result noline pg-dots', 'noline') for html in slides[:2]]
                    slides[1] = slides[1].replace('class="content noline"', 'class="content noline changed"')
                deck = self.qa_deck(edition, slides)
                output = self.root / f'{edition}-qa'
                code, out = run('node', S / 'render_qa.mjs', deck, '--phase', '1', '--out', output)
                self.assertEqual(code, int(edition != 'original'), out)
                self.assertTrue((output / 'render_qa_report.json').is_file(), out)
                report = json.loads((output / 'render_qa_report.json').read_text(encoding='utf-8'))
                kinds = [item['where'] for item in report['issues'] if item['area'] == 'same-kind-drift']
                self.assertEqual(kinds, {'original': [], 'drift': ['pg-dots'], 'template': ['figure']}[edition], report)

    def test_focus_nav_skips_only_after_arrow_handoff(self):
        frame = (C4 / 'interaction.html').read_text(encoding='utf-8')
        config = self.root / 'interaction.json'
        config.write_text(json.dumps({'maxSteps': 5, 'advanceKey': 'ArrowRight'}), encoding='utf-8')
        slides = ['<section class="cover" data-template="cover"><h1>演示前</h1></section>', self.fixture('focus'),
                  '<section class="closing" data-template="closing"><h2>结束</h2></section>']
        for fixed in (False, True):
            deck = self.qa_deck(str(fixed), slides)
            handoff = 'parent.postMessage({revealNav: "next"}, "*");' if fixed else ''
            (deck / 'interactive' / 'flow.html').write_text(frame.replace('/* HANDOFF */', handoff), encoding='utf-8')
            output = self.root / f'{fixed}-qa'
            code, out = run('node', S / 'render_qa.mjs', deck, '--out', output, '--interaction-config', config)
            self.assertEqual(code, 0, out)
            self.assertTrue((output / 'render_qa_report.json').is_file(), out)
            report = json.loads((output / 'render_qa_report.json').read_text(encoding='utf-8'))
            boundary = report['meta']['interactions'][0]
            self.assertEqual(boundary['handedOffTo'], 3 if fixed else None, report)
            self.assertEqual(any(item['area'] == 'focus-nav' for item in report['issues']), not fixed, report)

    def test_svg_tspan_normal_text_and_marker_floors(self):
        source = self.fixture('tspan')
        cases = {
            'ordinary': (source, 'SVG 字号 13.00px < 16px（原 13px）「中介标签」'),
            'raised': (source.replace('font-size="13"', 'font-size="15.5"'), None),
            'subfloor': (source.replace('font-size="13"', 'font-size="16"').replace('12">**', '11.7">**'),
                         'SVG 字号 11.70px < 12px（原 11.7px）「**」'),
            'unraised': (source.replace('font-size="13"', 'font-size="16"').replace('16">†', '13">†'),
                         'SVG 字号 13.00px < 16px（原 13px）「†」'),
        }
        for name, (svg, issue) in cases.items():
            with self.subTest(name=name):
                deck = build(self.root / name, [page(svg)])
                code, out = run('node', S / 'token_conformance.mjs', deck, '--verbose')
                self.assertEqual(code, int(issue is not None), out)
                if issue:
                    self.assertIn(issue, out)
                    self.assertEqual(out.count('    SVG 字号'), 1, out)


# ---------------------------------------------------------------- motion_audit：放一遍动效
def _model_svg(style=''):
    g = lambda m, v: f'<g data-model="{m}"{style}><text x="150" y="40" font-size="24" fill="currentColor">{v}</text></g>'
    return ('<svg viewBox="0 0 300 80" width="300" height="80" data-model-switch="a b">' + g('a', '0.40') + g('b', '0.37') + '</svg>')


# 同一张图换成 data-vals：一个 <text>，按步列值；星号是上标；虚线到实线的线型过渡
SVG_VALS = ('<svg viewBox="0 0 300 120" width="300" height="120" fill="none" stroke="currentColor">'
            '<text x="150" y="40" font-size="24" fill="currentColor" stroke="none" text-anchor="middle" dominant-baseline="central" '
            'data-vals="0.40***|0.37***">0.40<tspan dy="-8" font-size="14">***</tspan></text>'
            '<text x="150" y="80" font-size="22" fill="currentColor" stroke="none" text-anchor="middle" dominant-baseline="central" data-vals="负性情绪|焦虑">负性情绪</text>'
            '<path d="M20 110L280 110" stroke-dasharray="3 5" stroke-opacity="0.32" data-vals-stroke-dasharray="3 5|8 0" data-vals-stroke-opacity="0.32|1"/></svg>')


def _tabs(body):
    return ('<div class="g-tabs-list" role="tablist"><span class="g-ind"></span><button class="g-tab on" type="button" role="tab">甲</button>'
            '<button class="g-tab" type="button" role="tab">乙</button></div>' + body)


FRAG = '<div class="g-frag" aria-hidden="true"><span class="fragment"></span></div>'
MOTION = [
    # 同位换数用 data-vals：逐位滚动，不叠印
    ('m_vals', '<section class="content"><h2 class="t2"><span class="ex">读数</span></h2><div class="slide-body" data-tabs><div class="ui-card">' + _tabs(
               '<p class="ui-body">两组差异 <b data-vals="−0.26|−0.54">−0.26</b> <em>p</em> <span data-vals="= .001|< .001">= .001</span></p>'
               '<div style="position:relative;height:12px;background:#eee"><i style="position:absolute;left:0;top:0;bottom:0;width:20%;background:#111" data-vals-width="20%|45%"></i></div>')
               + '</div></div>' + FRAG + '</section>'),
    # 同一个对象的数与字在 SVG 里换：data-vals（数逐位滚动、字轨道推移、虚线合拢），不报
    ('m_svgvals', '<section class="content"><h2 class="t2"><span class="ex">图里换数</span></h2><div class="slide-body"><div class="ui-card">' + SVG_VALS + '</div></div>' + FRAG + '</section>'),
    # 模型切换把同一位置的两组标注交叉：汇报人 2026-12-10 判为生硬，报 M
    ('m_model', '<section class="content"><h2 class="t2"><span class="ex">模型标注</span></h2><div class="slide-body"><div class="ui-card">' + _model_svg() + '</div></div>' + FRAG + '</section>'),
    # 没有任何动画就换了字：报 J
    ('m_abrupt', '<section class="content"><h2 class="t2"><span class="ex">直接换</span></h2><div class="slide-body"><div class="ui-card">' + _model_svg(' style="transition: none !important"') + '</div></div>' + FRAG + '</section>'),
    # 案例 G 的毛病：两个面板就地交叉，切的只是数字
    # 汇报人否掉过的：Tab 旁再放一个进度条（「跟着 Tab 一起动，感觉两边重复了」）
    ('m_reject', '<section class="content"><h2 class="t2"><span class="ex">进度条</span></h2><div class="slide-body" data-tabs><div class="ui-card">' + _tabs(
                 '<div class="g-progress"><i></i></div><p class="ui-body">甲</p>') + '</div></div>' + FRAG + '</section>'),
    ('m_ghost', '<section class="content"><h2 class="t2"><span class="ex">同位交叉</span></h2><div class="slide-body" data-tabs><div class="ui-card">' + _tabs(
                '<div class="g-panels" data-swap="inplace"><div class="g-panel on"><p class="ui-body">两组差异 −0.26</p></div>'
                '<div class="g-panel"><p class="ui-body">两组差异 −0.54</p></div></div>') + '</div></div>' + FRAG + '</section>'),
]


def build_motion(dirpath, slides_html, layers=True):
    d = build(dirpath, slides_html)
    shutil.copy2(A / 'gen-ui.css', d / 'gen-ui.css')
    if not layers:   # 案例 G 的装配：动效层注释掉
        p = d / 'index.html'; h = p.read_text(encoding='utf-8')
        for f in ['assets/vendor/number-flow-0.6.2.iife.js', 'assets/vendor/gsap-3.15.1.min.js', 'assets/vendor/SplitText-3.15.1.min.js', 'assets/page_gsap.js']:
            h = h.replace(f'<script src="{f}"></script>', f'<!-- <script src="{f}"></script> -->')
        p.write_text(h, encoding='utf-8')
    return d


VALS_PROBE = r"""
const { createRequire } = require('module'); const path = require('path');
const { chromium } = createRequire(path.resolve(process.env.PLAYWRIGHT_ROOT, 'x.cjs'))('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1280, height: 720 } });
  await p.goto('file://' + process.argv[2]); await p.waitForFunction(() => window.Reveal && Reveal.isReady());
  await p.evaluate(() => Reveal.nextFragment()); await p.waitForTimeout(1500);
  const r = await p.evaluate(() => { const s = Reveal.getCurrentSlide();
    return { nf: s.querySelectorAll('[data-vals] > number-flow').length,
             texts: [...s.querySelectorAll('[data-vals]')].map(e => e.querySelector('number-flow') ? e.getAttribute('data-vals-now') : e.textContent),
             width: s.querySelector('[data-vals-width]').style.width }; });
  console.log(JSON.stringify(r)); await b.close();
})();
"""


CHART_PROBE = r"""
const { createRequire } = require('module'); const path = require('path');
const { chromium } = createRequire(path.resolve(process.env.PLAYWRIGHT_ROOT, 'x.cjs'))('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1280, height: 720 } });
  const errs = []; p.on('pageerror', (e) => errs.push(e.message)); p.on('console', (m) => { if (m.type() === 'error') errs.push(m.text()); });
  await p.goto('file://' + process.argv[2]); await p.waitForFunction(() => window.Reveal && Reveal.isReady());
  await p.waitForTimeout(800);
  for (let i = 0; i < 2; i++) { await p.evaluate(() => Reveal.nextFragment()); await p.waitForTimeout(700); }
  await p.evaluate(() => Reveal.prevFragment()); await p.waitForTimeout(700);
  const ticks = await p.evaluate(() => [...document.querySelectorAll('[data-forest-axis] text')].filter((t) => getComputedStyle(t.parentNode).opacity !== '0').length);
  console.log(JSON.stringify({ errs, ticks })); await b.close();
})();
"""
FOREST = ('<section class="content"><h2 class="t2"><span class="ex">区间图</span></h2><div class="slide-body" data-tabs>'
          '<div class="g-card" style="height:520px;display:flex;flex-direction:column">' + _tabs('')
          + '<div class="deck-chart" data-chart="forest" style="flex:1 1 auto;min-height:0">'
          '<script type="application/json">{"common":{"digits":2},"steps":['
          '{"domain":[-0.3,0.3],"step":0.1,"rows":[{"method":"甲","b":0.1,"lower":-0.05,"upper":0.25,"primary":true},{"method":"乙","b":0.05,"lower":-0.1,"upper":0.2}]},'
          '{"domain":[-0.5,0.2],"step":0.1,"rows":[{"method":"甲","b":-0.2,"lower":-0.4,"upper":0.0,"primary":true},{"method":"乙","b":-0.1,"lower":-0.3,"upper":0.1}]}'
          ']}</script></div></div></div>' + FRAG + '</section>')


@unittest.skipUnless(playwright_ok(), '没有 Playwright（设 PLAYWRIGHT_ROOT=<node_modules>）')
class ChartGlueChecks(unittest.TestCase):
    def test_forest_steps_without_console_errors(self):
        # shadcn 的 ChartContainer 在内层也写 data-chart；deck_charts.js 不能把它当成第二张图去挂（1.9.4 示例页实测）
        tmp = Path(tempfile.mkdtemp(prefix='pdr_chart_'))
        try:
            env = dict(os.environ, PLAYWRIGHT_ROOT=PW)
            probe = tmp / 'probe.cjs'; probe.write_text(CHART_PROBE, encoding='utf-8')
            code, out = run('node', probe, build_motion(tmp / 'd', [FOREST]) / 'index.html', env=env)
            self.assertEqual(code, 0, out[-800:])
            r = json.loads(out.strip().splitlines()[-1])
            self.assertEqual(r['errs'], [], r)
            self.assertGreater(r['ticks'], 3, r)   # 图确实画出来了
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


DASH_PROBE = r"""
const { createRequire } = require('module'); const path = require('path');
const { chromium } = createRequire(path.resolve(process.env.PLAYWRIGHT_ROOT, 'x.cjs'))('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1280, height: 720 } });
  await p.goto('file://' + process.argv[2]); await p.waitForFunction(() => window.Reveal && Reveal.isReady()); await p.waitForTimeout(600);
  const get = () => p.evaluate(() => getComputedStyle(document.querySelector('path[data-vals-stroke-dasharray]')).strokeDasharray);
  const dashed = await get();
  await p.evaluate(() => Reveal.nextFragment()); await p.waitForTimeout(1400); const solid = await get();
  await p.evaluate(() => Reveal.prevFragment()); await p.waitForTimeout(1400); const back = await get();
  console.log(JSON.stringify({ dashed, solid, back })); await b.close();
})();
"""


@unittest.skipUnless(playwright_ok(), '没有 Playwright（设 PLAYWRIGHT_ROOT=<node_modules>）')
class MotionChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix='pdr_motion_')
        env = dict(os.environ, PLAYWRIGHT_ROOT=PW)
        cls.on = run('node', S / 'motion_audit.mjs', build_motion(Path(cls.tmp) / 'on', [h for _, h in MOTION]), env=env)
        cls.off = run('node', S / 'motion_audit.mjs', build_motion(Path(cls.tmp) / 'off', [MOTION[0][1]], layers=False), env=env)
        cls.n = {name: str(i) for i, (name, _) in enumerate(MOTION, 1)}
        probe = Path(cls.tmp) / 'probe.cjs'
        probe.write_text(VALS_PROBE, encoding='utf-8')
        code, out = run('node', probe, build_motion(Path(cls.tmp) / 'vals', [MOTION[0][1]]) / 'index.html', env=env)
        cls.vals = json.loads(out.strip().splitlines()[-1]) if code == 0 else {'error': out[-800:]}

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_layers_reported_when_commented_out(self):
        code, out = self.off
        self.assertEqual(code, 1, out[-800:])
        for name in ['GSAP', 'NumberFlow', 'page_gsap.js']: self.assertIn(name, out)

    def test_ghost_found_only_where_labels_cross_at_once(self):
        code, out = self.on
        got = blocks(out)
        self.assertIn('M 叠印', got.get(self.n['m_ghost'], ''), f'面板就地交叉切数字没报出\n{out[-1500:]}')
        self.assertIn('M 叠印', got.get(self.n['m_model'], ''), f'模型切换的同位交叉没报出\n{out[-1500:]}')
        self.assertIn('J 直接换', got.get(self.n['m_abrupt'], ''), f'没有动画的换字没报出\n{out[-1500:]}')
        self.assertIn('Tab 旁的进度条', out, f'否掉过的进度条没报出\n{out[-1200:]}')
        for name in ['m_vals', 'm_svgvals']:
            self.assertNotIn('M 叠印', got.get(self.n[name], ''), f'{name} 误报叠印：{got.get(self.n[name])}')
            self.assertNotIn('J 直接换', got.get(self.n[name], ''), f'{name} 误报直接换：{got.get(self.n[name])}')
        self.assertNotIn('L 动效层未载入', out)

    def test_vals_roll_with_number_flow(self):
        code, out = self.on
        self.assertNotIn('运行出错', out, out[-800:])
        self.assertEqual(self.vals['nf'], 2, self.vals)          # 两处数字都换成了 number-flow
        self.assertEqual(self.vals['texts'], ['−0.54', '< .001'], self.vals)
        self.assertEqual(self.vals['width'], '45%', self.vals)

    def test_solid_line_rests_without_dash_pattern(self):
        tmp = Path(tempfile.mkdtemp(prefix='pdr_dash_'))
        try:
            env = dict(os.environ, PLAYWRIGHT_ROOT=PW)
            probe = tmp / 'probe.cjs'; probe.write_text(DASH_PROBE, encoding='utf-8')
            code, out = run('node', probe, build_motion(tmp / 'd', [MOTION[1][1]]) / 'index.html', env=env)
            self.assertEqual(code, 0, out[-800:])
            r = json.loads(out.strip().splitlines()[-1])
            self.assertEqual(r['dashed'], '3px, 5px', r)     # 第 0 步虚线
            self.assertEqual(r['solid'], 'none', r)          # 过渡结束后的实线：none，不是「8 0」
            self.assertEqual(r['back'], '3px, 5px', r)       # 再退回虚线
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class ModelToValsChecks(unittest.TestCase):
    """scripts/model_to_vals.py：同一个对象只留一份，按步列值；只在部分步才有的元素留在 data-model 里。"""
    SRC = ('<svg viewBox="0 0 600 204" data-model-switch="na anx">'
           '<rect x="4" y="136" width="168" height="64"/>'
           '<g data-model="na"><text x="512" y="168">负性情绪</text></g><g data-model="anx"><text x="512" y="168">焦虑</text></g>'
           '<g data-model="na"><path d="M178 168L422 168M422 168L417 163" stroke-opacity="0.32" stroke-dasharray="3 5"/>'
           '<text x="300" y="149" fill-opacity="0.6">−0.08</text></g>'
           '<g data-model="anx"><path d="M178 168L422 168M422 168L417 163" stroke-opacity="1"/>'
           '<text x="300" y="149" fill-opacity="0.85">−0.38<tspan dy="-8">***</tspan></text></g>'
           '<g data-model="na"><path d="M100 50L200 50" stroke-dasharray="3 5"/></g>'
           '<g data-model="anx"><path d="M100 50L200 50M200 50L195 45M200 50L195 55"/></g>'
           '<g data-model="anx"><circle cx="9" cy="9" r="3"/></g></svg>')

    def convert(self):
        d = Path(tempfile.mkdtemp(prefix='pdr_m2v_')); self.addCleanup(shutil.rmtree, d, True)
        (d / 'in.html').write_text('<p>x</p>' + self.SRC, encoding='utf-8')
        code, out = run(sys.executable, S / 'model_to_vals.py', d / 'in.html', '-o', d / 'out.html')
        self.assertEqual(code, 0, out)
        return (d / 'out.html').read_text(encoding='utf-8')

    def test_same_object_becomes_one_element(self):
        h = self.convert()
        self.assertIn('data-vals="负性情绪|焦虑"', h)
        self.assertIn('data-vals="−0.08|−0.38***"', h)                 # 上标星号进值里
        self.assertIn('data-vals-fill-opacity="0.6|0.85"', h)
        self.assertIn('data-vals-stroke-dasharray="3 5|8 0"', h)       # 实线写成同周期的「8 0」
        self.assertNotIn('stroke-dasharray="8 0"', h)                  # 元素本身不写「8 0」：静止的实线是 none（Chromium 圆头叠点）
        self.assertIn('data-vals-opacity="0|1"', h)                   # 只差箭头腿：腿单独一条，按步淡入

    def test_partial_elements_stay_in_model_groups(self):
        h = self.convert()
        self.assertIn('<g data-model="anx"><circle', h.replace('\n', ''))
        self.assertIn('data-model-switch="na anx"', h)


if __name__ == '__main__':
    unittest.main()
