#!/usr/bin/env python3
"""
visible_text_lint.py — 屏上文字的制作痕迹检查（装配后跑；为什么要有它见 SKILL.md「每句话只有三个去向」）

只读成片里投影给听众看的字（<section> 内、去掉 <aside class="notes">、<script>、<style>、注释），查四类不该上屏的东西：

  A 制作与版本说明（硬）  依据哪个版本、预览版、「本汇报 / 本页 …」这类关于成片自己的话；「作者说明：」「作者的引言论述」这类自造的来源标签
  B 汇报人标注（硬）      把「汇报人」「我的判断」当标签写在内容页上（封面的「汇报人 姓名」不算）
  C 内部用语（硬）        只有制作者懂的分类名与工序词：固有结构、被试视角、观众层、必讲 / 一句带过 …
  D 来源页码脚注（硬）    「作者预印本 pp.9–11」这类挂在页面上的出处定位（引文括注里的页码不算）
  E 自辩与口径（软，按密度转硬）  「原文未给 / 未报告 / 未说明」「口径」「疑似」「不猜改」「尚未取得」…
                          图注里一句「以表为准」是正常的；全片这类话超过预算就是在替自己辩护

另报两个读数（软）：内容页平均屏上字数（偏空 / 偏满时提示）、带分步（fragment）的页数。
另报 F 来历未标（软，1.9.5）：备注里说了这页有论文之外的东西（为汇报做的模拟、外部参照、按公开数据算的数），
  屏上却没有来历标签 .ui-prov 的页。案例 F 组会上，这三样都被听众当成了论文的结果（自制模拟读成「换模型就不显著」、
  外部效应量参照猜成「审稿人让作者做的」）。报出来的页由人判：屏上确有这样东西就挂标签，只在备注里提到的放行。

不查的页：封面、分割页、参考文献页、结束页之后的备用页（附录可以讨论版本差异）。
规则是词表与正则，会有漏报和误报：报出来的每一条由人判；确认合理的用 --allow 放行。

用法：
  python3 visible_text_lint.py <deck 目录或 index.html> [--hedge-budget N] [--allow 词1,词2] [--include-backup] [--json out.json]
  --hedge-budget 缺省 = max(4, 内容页数 × 0.3) 取整。
退出码：有硬违规 → 1；否则 0。
"""
import argparse, html, json, re, sys
from deck_html import add_deck_argument, read_source, require_deck

RULES = {
    'A 制作与版本说明': [
        r'本(汇报|版|片|次汇报)(依据|口径|基于|只|仅|采用|使用)',
        r'本版口径', r'预览版', r'汇报依据',
        r'(依据|基于)(期刊正式版|期刊版|正式版|作者预印本|预印本)',
        r'曾以预印本', r'其余页面不使用', r'本页的.{0,12}(只作|仅作|不使用)',
        r'作者说明[:：]', r'作者的引言论述', r'（发表版）|\(发表版\)',
        r'到此为止', r'不复刻',
    ],
    'B 汇报人标注': [
        r'[（(]汇报人[）)]', r'汇报人的(判断|评述|评价|看法)', r'^汇报人(?![\s:：]*[A-Za-z一-龥]{1,10}\s*[·｜|])',
        r'我的(判断|看法)[:：]', r'我判为',
    ],
    'C 内部用语': [
        r'固有结构', r'被试视角', r'观众层', r'亲自做一遍',
        r'(必讲|一句带过|有时间再讲)\b', r'时间紧[:：]', r'证据能支持到哪',
        r'零知识读者', r'正确性门', r'render-?QA',
    ],
    'D 来源页码脚注': [
        r'(作者)?预印本\s*,?\s*pp?\.\s*\d', r'^\s*pp?\.\s*\d+\s*[–-]\s*\d+',
        r'(?<![(（,，]\s)(?<!\d{4}[,，]\s)pp\.\s*\d+\s*[–-]\s*\d+(?![^（(]*[)）])',
    ],
}
HEDGES = [
    r'(原文|论文|作者|正文|补充材料)(并)?未(给|给出|报|报告|说明|解释|定义|单列|交代|公布|列明|提供)',
    r'未完整(列明|报告|说明)', r'口径', r'疑似', r'不猜改', r'尚未取得', r'无法核实', r'未能(核实|取得|执行)',
    r'不能(概括|据此|直接)(为|说|比较|判断)', r'需要分别核对', r'原值保留',
]
# 「公开数据」出现在同一条备注里就算：同一件事有很多写法（按 / 用 / 用 OSF 公开数据复算、公开数据里、（公开数据）），
# 只认动词搭配会整片漏报（案例 G v1.3：手查 6 处该挂，旧写法一处没中）。只是复核论文自己的数、结果一致的，人判放行。
PROV_NOTE = re.compile(r'为汇报做|汇报(做|加)的|我们(做|加|算|重算|重跑)的|外部参照|(?:OSF\s*)?公开数据|原始数据')
NOTES_ASIDE = re.compile(r'<aside\b[^>]*\bclass\s*=\s*["\'][^"\']*\bnotes\b[^"\']*["\'][^>]*>(.*?)</aside>', re.S | re.I)
PROV_CLASS = re.compile(r'\bclass\s*=\s*["\'](?:[^"\']*\s)?ui-prov(?:\s[^"\']*)?["\']', re.I)


def prov_fields(sec):
    """F 项：备注里说「这是我们加的 / 按公开数据算的」、屏上却没有 .ui-prov 的页。逐条目匹配，不跨段拼词；注释、脚本不算。"""
    body = re.sub(r'<!--.*?-->', '', sec, flags=re.S)
    body = re.sub(r'<(script|style|template)\b.*?</\1>', '', body, flags=re.S | re.I)
    notes = ''.join(NOTES_ASIDE.findall(body))
    screen = NOTES_ASIDE.sub('', body)
    hit = ''
    for chunk in re.split(r'<(?:/?(?:li|p|ul|ol|div|h\d)|br)\b[^>]*>', notes, flags=re.I):
        m = PROV_NOTE.search(html.unescape(re.sub(r'<[^>]+>', '', chunk)))
        if m:
            hit = m.group(0); break
    return hit, bool(PROV_CLASS.search(screen))
EXEMPT_TITLE = re.compile(r'参考文献|References|Thank\s*you|谢谢', re.I)


def blocks(section_html):
    s = re.sub(r'<!--.*?-->', '', section_html, flags=re.S)
    s = re.sub(r'<aside class="notes"[^>]*>.*?</aside>', '', s, flags=re.S)
    s = re.sub(r'<(script|style)\b.*?</\1>', '', s, flags=re.S)
    s = re.sub(r'<(br|/p|/li|/div|/td|/th|/tr|/h\d|/figcaption|/section|/dt|/dd|/span class="[^"]*(?:note|cap|sub)[^"]*")\b[^>]*>', '\n', s, flags=re.I)
    s = re.sub(r'<[^>]+>', '', s)
    s = html.unescape(s)
    return [re.sub(r'\s+', ' ', x).strip() for x in s.split('\n') if x.strip()]


def n_chars(lines):
    return len(re.sub(r'\s', '', ''.join(lines)))


def main():
    ap = argparse.ArgumentParser()
    add_deck_argument(ap, legacy_flag=True)
    ap.add_argument('--hedge-budget', type=int, default=None)
    ap.add_argument('--allow', default='', help='逗号分隔：命中文本里含这些词的放行（人判为合理的）')
    ap.add_argument('--include-backup', action='store_true', help='结束页之后的备用页也查')
    ap.add_argument('--json')
    a = ap.parse_args()
    allow = [x for x in a.allow.split(',') if x]

    try:
        src = read_source(require_deck(ap, a))
    except OSError as exc:
        ap.exit(2, f'{exc}\n')
    secs = re.findall(r'<section\b.*?</section>', src, re.S)
    pages = []; closing_at = None
    for i, sec in enumerate(secs, 1):
        head = sec.split('>', 1)[0]
        lines = blocks(sec)
        t = re.search(r'<h[12][^>]*>(.*?)</h[12]>', sec, re.S)
        title = html.unescape(re.sub(r'<[^>]+>', '', t.group(1))).strip() if t else (lines[0] if lines else '(无标题)')
        kind = ('cover' if (i == 1 or 'data-template="cover"' in head) else
                'divider' if 'section-divider' in head or 'data-template="section"' in head else
                'closing' if 'data-template="closing"' in head or re.fullmatch(r'\s*(Thank\s*you|谢谢)\s*', title, re.I) else
                'refs' if EXEMPT_TITLE.search(title) else
                'interactive' if '<iframe' in sec else 'content')
        if kind == 'closing' and closing_at is None:
            closing_at = i
        prov_note, prov_tag = prov_fields(sec)
        pages.append(dict(no=i, title=title, kind=kind, lines=lines, chars=n_chars(lines), frag='class="fragment' in sec or ' fragment ' in sec,
                          prov_note=prov_note, prov_tag=prov_tag))
    for p in pages:
        if closing_at and p['no'] > closing_at and p['kind'] == 'content':
            p['kind'] = 'backup'

    checked = [p for p in pages if p['kind'] in ('content', 'interactive') or (a.include_backup and p['kind'] == 'backup') or p['kind'] == 'cover']
    content = [p for p in pages if p['kind'] == 'content']
    hard = []; hedge = []
    for p in checked:
        for ln in p['lines']:
            if any(w in ln for w in allow):
                continue
            for cat, pats in RULES.items():
                if p['kind'] == 'cover' and cat != 'A 制作与版本说明':
                    continue
                for pat in pats:
                    m = re.search(pat, ln)
                    if m:
                        hard.append(dict(page=p['no'], title=p['title'], cat=cat, hit=m.group(0), line=ln[:90])); break
            if p['kind'] != 'cover':
                for pat in HEDGES:
                    for m in re.finditer(pat, ln):
                        hedge.append(dict(page=p['no'], title=p['title'], hit=m.group(0), line=ln[:90]))

    budget = a.hedge_budget if a.hedge_budget is not None else max(4, int(len(content) * 0.3))
    avg = sum(p['chars'] for p in content) / len(content) if content else 0
    frag_pages = [p['no'] for p in pages if p['frag']]

    print(f'成片 {len(pages)} 页 · 内容页 {len(content)} · 结束页在第 {closing_at or "—"} 页（其后的备用页{"也查" if a.include_backup else "不查"}）')
    by_cat = {}
    for h in hard:
        by_cat.setdefault(h['cat'], []).append(h)
    for cat in RULES:
        hs = by_cat.get(cat, [])
        print(f'\n{cat}：{len(hs)} 处' + ('  ✗' if hs else '  ✓'))
        for h in hs[:12]:
            print(f"  第 {h['page']} 页「{h['title'][:14]}」 命中「{h['hit']}」：{h['line']}")
        if len(hs) > 12:
            print(f'  … 另有 {len(hs) - 12} 处')
    unmarked = [p for p in checked if p['kind'] != 'cover' and p['prov_note'] and not p['prov_tag']
                and not any(w in p['prov_note'] for w in allow)]
    print(f'\nF 来历未标（软）：{len(unmarked)} 页' + ('  ⚠ 屏上确有论文之外的东西就挂 .ui-prov；只在备注里提到的、只是复核论文自己的数且一致的，放行' if unmarked else '  ✓'))
    for p in unmarked:
        print(f"  第 {p['no']} 页「{p['title'][:14]}」 备注提到「{p['prov_note']}」，屏上没有来历标签")
    over = len(hedge) > budget
    print(f'\nE 自辩与口径：{len(hedge)} 处（预算 {budget}）' + ('  ✗ 超出预算：这些话的去向是备查或核验记录' if over else '  ✓'))
    for h in hedge[:(14 if over else 6)]:
        print(f"  第 {h['page']} 页「{h['title'][:14]}」 命中「{h['hit']}」：{h['line']}")
    if len(hedge) > (14 if over else 6):
        print(f'  … 另有 {len(hedge) - (14 if over else 6)} 处')
    note = ''
    if avg and avg < 260:
        note = '  ⚠ 偏空：对照样张（内容页平均约 390 字）看看是不是少放了听众需要的东西'
    elif avg > 500:
        note = '  ⚠ 偏满：看看哪些是口述里不打算讲的，移进备查'
    print(f'\n内容页平均屏上字数 {avg:.0f}' + note)
    print(f'带分步的页 {len(frag_pages)} 页' + (f'（第 {",".join(map(str, frag_pages[:12]))} 页）：每个分步都要多按一次键，确认它们各自为听众改进了什么' if frag_pages else ''))
    n_hard = len(hard) + (1 if over else 0)
    print(f'\n硬违规 {len(hard)} 处' + (' + 自辩措辞超预算' if over else '') + f' · 自辩措辞 {len(hedge)} 处')
    if a.json:
        json.dump(dict(pages=len(pages), content_pages=len(content), avg_chars=round(avg), hard=hard, hedges=hedge,
                       hedge_budget=budget, fragment_pages=frag_pages,
                       provenance_unmarked=[dict(page=p['no'], title=p['title'], hit=p['prov_note']) for p in unmarked]), open(a.json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    sys.exit(1 if n_hard else 0)


if __name__ == '__main__':
    main()
