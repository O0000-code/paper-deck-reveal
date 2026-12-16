#!/usr/bin/env python3
"""
notes_budget_check.py — 演讲者备注的闸（D 域，装入后跑；两种形态各自的来历见 speaker_notes_method.md §0.1 / §3）

读时间表 + 装入后的成片。两种备注形态共用的检查：
  1) 时间表：各页预算之和 ≤ 时段 × (1 − 提问余量)；第一张分割页之前的元信息页占比 ≤ 上限
  2) 首条为 ⏱ 的旧页校验预算行；新版两段式直接使用时间表预算，
     逐页校验口述估时及段落结构（不允许时长、要点、操作提醒等旧段）。
     时间表可用「口述秒」和「操作秒」两列，预算合计两列，口述估时与口述秒比较。

短提词形态（--form cue）另查：
  3) 内容行数 ≤ 上限（⏱ 行与「↓ 时间紧」压缩行不计）；每行字数 ≤ 上限
  4) 不复述幻灯（软提示）：某行去标点后有 ≥ dup-len 字连续出现在本页幻灯文字里

口述形态（--form script）另查：
  5) 层级为「必讲 / 有时间再讲」的页要有口述
  6) 口述里不出现统计量的数值（F、t、p、d、η²、OR、χ² 之类；--speak-stats 关掉这一项）
  7) 预算与口述字数相称：口述字数 ÷ 语速 = 估计用时。逐页差得多时软提示；
     全片预算比估计用时多出 25% 以上、或少于估计用时的 80%，硬违规（时间表与口述脱节）。
     含 <iframe> 的交互页与 section-divider 分割页显示实际口述估时和预算，跳过估时容差比较。
  8) 备查（软提示）：每页条数 > 上限、单条过长、没有写成「问 → 答」

两段式另查（1.9.5）：
  9) 每页提词区的「问：」≤ --page-questions（默认 2；不计页码的备用页与分割页不查）——硬违规
 10) 结尾页（class="closing"）备注里要有「问答速查」块——硬违规；
     问答时人停在这一页，按主题列最可能的追问，一句答案 + 页码

形态怎么定：--form 显式给；否则读时间表里的「备注形态: script|cue」；都没有就看成片——
任一页备注里有「备查」块或内容行平均超过 40 字按 script，否则按 cue。

其他行为：时间表页名与成片标题对不上只软提示；分割页靠 <section class="section-divider"> 识别；
--prep 给讲稿 md 时按语速估算通读时长（软提示）。

用法：
  python3 notes_budget_check.py <deck 目录或 index.html> --plan <时间表.md> [--form script|cue] [--rate 245]
         [--user-authored] [--speak-stats] [--prep 讲稿.md]
         [--tolerance 0.25] [--max-lines 3] [--max-chars 32] [--front-share 0.07] [--dup-len 8]
         [--backup-items 4] [--backup-chars 80]
  --rate 缺省时读时间表里的「语速: N 字/分」，都没有则两段式 245、旧式 200（可在时间表指定本场语速）。
  --user-authored：口述是汇报人自己讲的或自己写的。不拿写法规则判他的原文（跳过 3、4、5、6、8），
                   时间相关的 1、2、7 照跑。
时间表格式见 assets/time_plan_template.md。
退出码：通过或只有软提示 → 0；有硬违规 → 1；输入错误 → 2。
"""
import argparse, html, math, re, sys
from collections import Counter
from pathlib import Path

from deck_html import (
    NON_CONTENT, SourceHTML, add_deck_argument, fallback_key, normalize, note_elements,
    page_key, page_sections, page_title, read_source, require_deck,
)

PUNCT = r'[\s，。、；：？！「」『』（）()—…·\-\[\]“”·⏱▸↓→×·]'
# 口述里不该出现的统计量写法：符号后跟比较符与数字（标签已剥掉）
STAT_RE = re.compile(
    r'(?:(?<![A-Za-z])(?:F|t|p|d|dz|r|b|z|OR|SE|SD|M|CI|χ²|χ2|η²p|η²|ηp²|β|α)\s*(?:\([^)]{0,24}\))?\s*[=<>≤≥]\s*[−-]?\d*\.?\d)'
    r'|(?:(?<![A-Za-z])p\s*(?:小于|大于|等于)\s*\.?\d)'
)


def zh_len(t):
    return len(re.sub(PUNCT, '', t))


def parse_secs(t):
    """「75」「75 s」「1.5 min」→ 秒；解析不了返回 None。"""
    m = re.match(r'^\s*(\d+(?:\.\d+)?)\s*(min|m|s|秒|分)?\s*$', t.strip())
    if not m:
        return None
    v = float(m.group(1)); u = m.group(2) or 's'
    return int(round(v * 60)) if u in ('min', 'm', '分') else int(round(v))


def parse_plan(path):
    txt = read_source(path)
    slot = re.search(r'时段\s*[:：]\s*(\d+(?:\.\d+)?)', txt)
    margin = re.search(r'提问余量\s*[:：]\s*(\d+(?:\.\d+)?)\s*%', txt)
    rate = re.search(r'语速\s*[:：]\s*(\d+(?:\.\d+)?)', txt)
    form = re.search(r'备注形态\s*[:：]\s*(script|cue)', txt)
    rows = []
    columns = {}
    headers = {
        'idx': {'页序', '页码', '#'},
        'key': {'key', '页 key', '页键', '页面 key'},
        'name': {'页', '页名', '标题'},
        'tier': {'层级'},
        'budget': {'预算', '约秒', '秒', '时长', '预算（秒）', '预算(s)', '预算(秒)'},
        'spoken': {'口述秒', '口述秒数', '口述（秒）', '口述(秒)'},
        'operation': {'操作秒', '操作秒数', '操作（秒）', '操作(秒)'},
    }
    oral_headers = headers['budget'] | headers['spoken']
    for line in txt.splitlines():
        if not line.strip().startswith('|'):
            columns = {}
            continue
        cells = [x.strip().strip('`') for x in re.split(r'(?<!\\)\|', line.strip().strip('|'))]
        if all(re.fullmatch(r':?-+:?', c) for c in cells):
            continue
        if any(c.lower() in oral_headers for c in cells):
            columns = {field: i for field, names in headers.items()
                       for i, cell in enumerate(cells) if cell.lower() in names}
            continue
        if not ('budget' in columns or 'spoken' in columns) or not any(c in columns for c in ('idx', 'key', 'name')):
            continue
        row = {name: cells[index] for name, index in columns.items() if index < len(cells)}
        idx, key = row.get('idx', ''), row.get('key', '')
        name = row.get('name', '')
        if not key and not idx.isdigit():
            if re.fullmatch(r'pg-[\w:-]+', idx or name):
                key = idx or name
            else:
                continue
        if not key and re.fullmatch(r'pg-[\w:-]+', name):
            key, name = name, ''
        spoken = parse_secs(row.get('spoken', row.get('budget', '')))
        raw_operation = row.get('operation', '')
        operation = 0 if raw_operation in ('', '-', '—') else parse_secs(raw_operation)
        if spoken is None or operation is None:
            raise ValueError(f'时间表预算看不懂：{line}（写 75 / 75 s / 1.5 min）')
        rows.append(dict(idx=int(idx) if idx.isdigit() else None,
                         key=key, name=name, tier=row.get('tier', ''), budget=spoken + operation,
                         spoken=spoken, operation=operation))

    if not rows:
        # 逐页文字稿：### 9 · 研究问题 / ### pg-rq + **口述**（⏱ 65 s · 必讲）。
        heads = list(re.finditer(r'^#{2,6}\s+(\d+|pg-[\w:-]+)(?:\s*[·｜|]\s*(.*))?\s*$', txt, re.M))
        for i, m in enumerate(heads):
            block = txt[m.end():heads[i + 1].start() if i + 1 < len(heads) else len(txt)]
            timer = re.search(r'^\s*\*\*口述\*\*[^\n]*⏱([^\n]*)', block, re.M)
            secs = cue_secs(f'⏱ {timer.group(1).lstrip()}') if timer else None
            if secs is not None:
                ident = m.group(1)
                rows.append(dict(idx=int(ident) if ident.isdigit() else None,
                                 key='' if ident.isdigit() else ident, name=(m.group(2) or '').strip(),
                                 tier='', budget=secs, spoken=secs, operation=0))
    if not rows:
        raise ValueError('没有找到逐页预算。请使用含「预算」或「约秒」的时间表，或有 ⏱ 的逐页文字稿')
    for field in ('idx', 'key'):
        values = [row[field] for row in rows if row[field]]
        if len(values) != len(set(values)):
            raise ValueError(f'时间表中有重复的{"页序" if field == "idx" else "页 key"}')
    return (float(slot.group(1)) * 60 if slot else None,
            float(margin.group(1)) / 100 if margin else 0.15, rows,
            float(rate.group(1)) if rate else None, form.group(1) if form else None)


def cue_secs(line):
    """⏱ 行 → 秒：「⏱ 1.5 min · 必讲」「⏱ 75 s」；没有时长返回 None。"""
    m = re.search(r'⏱\s*(\d+(?:\.\d+)?)\s*(min|m|s|秒|分)', line)
    return parse_secs(m.group(1) + ' ' + m.group(2)) if m else None


def strip_tags(x):
    return html.unescape(re.sub(r'<[^>]+>', '', x)).strip()


def top_level_items(aside_html):
    """备注里最外层 <ul> 的各个 <li>：返回 [(本条自己的文字, [子条文字…]), …]。按标签深度切，不靠非贪婪正则。"""
    items = []; depth_ul = 0; cur = None; sub = None; buf = []
    for tok in re.split(r'(<ul\b[^>]*>|</ul>|<li\b[^>]*>|</li>)', aside_html):
        if not tok:
            continue
        if re.match(r'<ul\b', tok):
            depth_ul += 1
            if depth_ul == 2 and cur is not None:
                cur['own'] += ''.join(buf); buf = []
        elif tok == '</ul>':
            depth_ul -= 1
        elif re.match(r'<li\b', tok):
            if depth_ul == 1:
                cur = dict(own='', subs=[]); buf = []
            elif depth_ul >= 2:
                sub = []
        elif tok == '</li>':
            if depth_ul == 1 and cur is not None:
                cur['own'] += ''.join(buf); buf = []
                items.append((strip_tags(cur['own']), [strip_tags(x) for x in cur['subs'] if strip_tags(x)]))
                cur = None
            elif depth_ul >= 2 and cur is not None and sub is not None:
                cur['subs'].append(''.join(sub)); sub = None
        else:
            if depth_ul >= 2 and sub is not None:
                sub.append(tok)
            elif depth_ul == 1 and cur is not None:
                buf.append(tok)
    return [it for it in items if it[0] or it[1]]


BACKUP_HEAD = re.compile(r'^(备查|备份信息|备查信息)')


FORBIDDEN_SECTION = re.compile(r'^(要点|操作提醒|时长|时间预算|↓\s*时间紧)(?:\s*[：:（(]|\s*$)')
REMARKS = re.compile(r'^(?:备注|备查|备份信息)(?:$|[：:（(])')
QUICK_HEAD = re.compile(r'^问答速查\s*(?:$|[：:（(])')
ORAL_LABEL = re.compile(r'^口述(?:$|[：:（(])')


def note_blocks(node):
    """A paragraph or outer list item, with nested list items kept distinct."""
    for child in node.elements():
        if child.tag in NON_CONTENT:
            continue
        if child.tag in {'li', 'p', 'h2', 'h3', 'h4', 'h5', 'h6'}:
            own = normalize(child.text(lambda n: n.tag in NON_CONTENT | {'ul', 'ol'}))
            nested = [normalize(n.text()) for n in child.walk() if n.tag == 'li']
            if own or nested:
                yield own, nested
        else:
            yield from note_blocks(child)


def two_part_notes(asides):
    oral, remarks, quick, issues = [], [], [], []
    after_remarks = False; seen_remarks = False; in_quick = False
    if len(asides) > 1:
        issues.append('一页有多个 notes')
    for aside in asides:
        for own, subs in note_blocks(aside):
            for line in (own, *subs):
                if '⏱' in line:
                    issues.append('提词区出现 ⏱')
                forbidden = FORBIDDEN_SECTION.match(line)
                if forbidden:
                    issues.append(f'提词区出现「{forbidden.group(1)}」段')
            if own.startswith('⏱') or FORBIDDEN_SECTION.match(own):
                continue
            qmark = QUICK_HEAD.match(own)
            if qmark:   # 问答速查（结尾页）：属于备注区，但条目单独记，不占每页问数、不进口述
                after_remarks = True; in_quick = True
                rest = own[qmark.end():].strip()
                quick.extend(([rest] if rest else []) + [x for x in subs if x])
                continue
            marker = REMARKS.match(own)
            if marker:
                if seen_remarks:
                    issues.append('重复的备注段')
                after_remarks = True; seen_remarks = True; in_quick = False
                rest = own[marker.end():].strip()
                if rest and marker.group().endswith(('：', ':')):
                    remarks.append(rest)
                remarks.extend(subs)
            elif after_remarks and in_quick:
                quick.extend(x for x in (own, *subs) if x)
            elif after_remarks:
                if ORAL_LABEL.match(own):
                    issues.append('口述段出现在备注之后')
                remarks.extend(x for x in (own, *subs) if x)
            else:
                if ORAL_LABEL.match(own):
                    own = re.sub(r'^口述(?:[（(][^）)]*[）)])?\s*[:：]?\s*', '', own)
                oral.extend(x for x in (own, *subs) if x)
    for i, line in enumerate(remarks):
        if i and re.match(r'^操作\s*[:：]', line):
            issues.append('「操作」须为备注第一条')
    if any(re.match(r'^操作\s*[:：]', line) for line in oral):
        issues.append('「操作」须放入备注')
    return oral, remarks, quick, list(dict.fromkeys(issues))


def parse_deck(path):
    src = read_source(path)
    pages = []
    for s in page_sections(SourceHTML(src)):
        asides = note_elements(s)
        aside = asides[0] if asides else None
        first = next(note_blocks(aside), ('', []))[0] if aside else ''
        legacy = first.startswith('⏱')
        items = top_level_items(src[aside.open_end:aside.close_start]) if legacy else []
        if legacy and not items:
            items = list(note_blocks(aside))
        oral, backup, quick, issues = ([], [], [], []) if legacy else two_part_notes(asides)
        timer = ''; squeeze = []; oper = []
        for own, subs in items:
            if own.startswith('⏱') and not timer:
                timer = own
            elif own.startswith('↓ 时间紧'):
                squeeze.append(own)
            elif own.startswith('操作提醒'):
                oper.append(own)
            elif BACKUP_HEAD.match(own):
                rest = BACKUP_HEAD.sub('', own)
                rest = re.sub(r'^[（(][^）)]*[）)]', '', rest).strip()
                backup += ([rest] if rest else []) + subs
            else:
                oral.append(own + (' ' + ' '.join(subs) if subs else ''))
        vis = s.text(lambda n: n in asides or n.tag in NON_CONTENT | {'svg', 'section'})
        vis = re.sub(r'[\s，。、；：？！「」『』（）()—…·\-\[\]“”]', '', vis)
        optional = (s.attrs.get('data-visibility') == 'uncounted'
                    or any(c in s.classes for c in ('section-divider', 'refs-page', 'appendix', 'appendix-slide')))
        pages.append(dict(title=page_title(s) or '(无标题)', key=page_key(s), fallback=fallback_key(s),
                          timer=timer, squeeze=squeeze, oper=oper, oral=oral, backup=backup,
                          has_notes=bool(asides), legacy=legacy, issues=issues, optional=optional, vis=vis,
                          divider='section-divider' in s.classes,
                          closing='closing' in s.classes,
                          quick=quick,
                          interactive=any(n.tag == 'iframe' for n in s.walk())))
    return pages


def guess_form(pages):
    if any(p['backup'] for p in pages):
        return 'script'
    lines = [x for p in pages for x in p['oral']]
    return 'script' if lines and sum(zh_len(x) for x in lines) / len(lines) > 40 else 'cue'


def main():
    ap = argparse.ArgumentParser()
    add_deck_argument(ap, legacy_flag=True)
    ap.add_argument('--plan', required=True)
    ap.add_argument('--form', choices=['script', 'cue'], default=None,
                    help='备注形态；缺省读时间表「备注形态:」，再缺省看成片')
    ap.add_argument('--prep', help='讲稿（prep）md，可选：估算通读时长')
    ap.add_argument('--rate', type=float, default=None, help='有效语速，字/分；缺省读时间表「语速:」，再缺省两段式 245、旧式 200')
    ap.add_argument('--tolerance', type=float, default=0.25,
                    help='两段式的逐页相对容差（默认 0.25，另留 1 秒取整余量）')
    ap.add_argument('--max-lines', type=int, default=3, help='cue：每页内容行上限（不含 ⏱ / ↓ 行）')
    ap.add_argument('--max-chars', type=int, default=32, help='cue：每行字数上限')
    ap.add_argument('--front-share', type=float, default=0.07, help='第一张分割页之前各页预算占比上限')
    ap.add_argument('--dup-len', type=int, default=8)
    ap.add_argument('--backup-items', type=int, default=4, help='script：每页备查条数的提示线')
    ap.add_argument('--backup-chars', type=int, default=80, help='script：单条备查字数的提示线')
    ap.add_argument('--speak-stats', action='store_true', help='script：汇报人明说要念统计量时，关掉「口述里不出现统计量」')
    ap.add_argument('--page-questions', type=int, default=2,
                    help='两段式：每页提词区「问：」条数上限（硬）；完整备查留在逐页稿')
    ap.add_argument('--no-quick', action='store_true', help='两段式：不要求结尾页有「问答速查」（只在汇报人明说不需要时用）')
    ap.add_argument('--user-authored', action='store_true',
                    help='口述是汇报人自己讲的或写的：不判写法，只跑时间相关的检查')
    a = ap.parse_args()

    try:
        slot_s, margin, plan, plan_rate, plan_form = parse_plan(a.plan)
        pages = parse_deck(require_deck(ap, a))
        if not pages:
            raise ValueError('没有找到页面')
    except (OSError, ValueError) as exc:
        ap.exit(2, f'{exc}\n')
    new_count = sum(p['has_notes'] and not p['legacy'] for p in pages)
    old_count = sum(p['legacy'] for p in pages)
    if slot_s is None and not new_count and old_count:
        ap.exit(2, '旧式时间表缺「时段: N min」\n')
    rate = a.rate if a.rate is not None else plan_rate
    new_rate = rate if rate is not None else 245.0
    old_rate = rate if rate is not None else 200.0
    if not all(math.isfinite(v) and v > 0 for v in (new_rate, old_rate)):
        ap.error('语速须为正数')
    if not math.isfinite(a.tolerance) or a.tolerance < 0:
        ap.error('容差须为非负数')
    form = a.form or plan_form or guess_form([p for p in pages if p['legacy']])
    usable = slot_s * (1 - margin) if slot_s is not None else None
    hard = 0; soft = 0
    slot_info = f'时段 {slot_s/60:.0f} min · 提问余量 {margin:.0%} · 可用 {usable/60:.1f} min' if usable is not None else '时间表未设时段'
    styles = ([f'两段式 {new_count} 页 @ {new_rate:g} 字/分'] if new_count else [])
    if old_count:
        styles.append(f'旧式 {form} {old_count} 页 @ {old_rate:g} 字/分')
    print(f'{slot_info} · 成片 {len(pages)} 页 · 时间表 {len(plan)} 行 · {", ".join(styles)}')
    by_idx = {r['idx']: r for r in plan if r['idx'] is not None and not r['key']}
    by_key = {r['key']: r for r in plan if r['key']}
    key_counts = Counter(key for page in pages for key in {page['key'], page['fallback']})
    matched = set()
    total = 0; front = 0; seen_div = False; est_total = 0.0; backup_total = 0; oral_total = 0; qa_form_miss = 0
    head = (f"{'#':>3} {'页':<14}{'层级':<10}{'预算':>5} {'口述字':>6} {'估时':>5} {'备查':>4}  问题" if form == 'script'
            else f"{'#':>3} {'页':<14}{'层级':<10}{'预算':>5} {'行':>3} {'最长行':>5} {'提词字':>5}  问题")
    if old_count:
        print(head)
    old_total = 0; old_spoken_budget = 0
    for i, p in enumerate(pages, 1):
        keys = (p['key'], p['fallback'])
        r = next((by_key[key] for key in keys if key in by_key
                  and key_counts[key] == 1), None)
        r = r or by_idx.get(i)
        if r:
            matched.add(id(r))
        budget = r['budget'] if r else 0
        spoken = r['spoken'] if r else 0
        operation = r['operation'] if r else 0
        compare = not (p['interactive'] or p['divider'])
        tier = r['tier'] if r else '—'
        total += budget
        if p['divider']:
            seen_div = True
        if not seen_div and not p['divider']:
            front += budget
        issues = []
        if not p['legacy'] and (new_count or not old_count):
            issues.extend(p['issues'])
            oral_chars = sum(zh_len(line) for line in p['oral'])
            est = oral_chars / new_rate * 60
            if r is None and not p['optional']:
                issues.append('时间表缺本页预算')
            if r and spoken and not oral_chars and not p['divider']:
                issues.append('有口述预算但没有口述')
            if r and oral_chars and compare and abs(est - spoken) > max(1, a.tolerance * spoken):
                issues.append(f'预算 {spoken}s，口述估时 {est:.1f}s，超出容差')
            nq = sum(1 for x in p['backup'] + p['oral'] if re.match(r'^问\s*[:：]', x))
            if not a.user_authored and not p['optional'] and not p['divider'] and nq > a.page_questions:
                issues.append(f'提词区 {nq} 问 > {a.page_questions}（只留最可能被问的，其余留在逐页稿；问答速查放结尾页）')
            if p['closing'] and not a.user_authored and not a.no_quick and not p['quick']:   # 只认骨架里的结尾页（class="closing"）；没有结尾页不查
                issues.append('结尾页备注没有「问答速查」')
            if r or issues:
                status = ' · '.join(issues) if issues else ('✓' if compare else '估时仅报数')
                split = f'（口述 {spoken}s + 操作 {operation}s）' if operation else ''
                print(f'p{i} {p["key"]} · {oral_chars} 字 ≈ {est:.1f}s / '
                      f'预算 {str(budget) + "s" if r else "—"}{split} · {status}')
            hard += len(issues)
            continue

        # 2) Legacy cue/script notes use their in-page ⏱ line.
        old_total += budget
        if p['has_notes']:
            if not p['timer']:
                issues.append('首条不是 ⏱ 预算行'); hard += 1
            else:
                cs = cue_secs(p['timer'])
                if cs is None:
                    issues.append('⏱ 行没有时长'); hard += 1
                elif r and abs(cs - budget) > 5:
                    issues.append(f'⏱ {cs}s ≠ 时间表 {budget}s'); hard += 1
        if r and r['name'] and r['name'] not in p['title'] and p['title'] not in r['name']:
            issues.append(f'时间表页名「{r["name"]}」≠ 成片「{p["title"]}」'); soft += 1

        oral_chars = sum(zh_len(x) for x in p['oral'])
        oral_total += oral_chars; backup_total += sum(zh_len(x) for x in p['backup'])
        if form == 'script':
            est = oral_chars / old_rate * 60
            if compare:
                est_total += est
                old_spoken_budget += spoken
            if not a.user_authored:
                if oral_chars == 0 and re.search(r'必讲|有时间再讲', tier) and not p['divider']:
                    issues.append('没有口述'); hard += 1
                if not a.speak_stats:
                    hits = [m.group(0) for x in p['oral'] for m in STAT_RE.finditer(x)]
                    if hits:
                        issues.append(f'口述里有统计量 {len(hits)} 处（如「{hits[0][:18]}」）'); hard += 1
                if len(p['backup']) > a.backup_items:
                    issues.append(f'备查 {len(p["backup"])} 条 > {a.backup_items}'); soft += 1
                longb = [x for x in p['backup'] if zh_len(x) > a.backup_chars]
                if longb:
                    issues.append(f'备查有 {len(longb)} 条超过 {a.backup_chars} 字'); soft += 1
                qa_form_miss += sum(1 for x in p['backup'] if not re.match(r'^问[:：]', x))
            if compare and spoken and abs(spoken - est) > max(25, 0.5 * spoken):
                issues.append(f'预算 {spoken}s 与口述估时 {est:.0f}s 差得多'); soft += 1
            if not compare:
                issues.append('估时仅报数')
            print(f"{i:>3} {p['title'][:12]:<14}{tier[:8]:<10}{budget:>5} {oral_chars:>6} {est:>5.0f} {len(p['backup']):>4}  {'; '.join(issues)}")
        else:
            content = p['oral'] + p['oper']
            lines = ([p['timer']] if p['timer'] else []) + content + p['squeeze']
            longest = max((zh_len(x) for x in lines), default=0)
            chars = sum(zh_len(x) for x in lines)
            if not a.user_authored:
                if len(content) > a.max_lines:
                    issues.append(f'内容行 {len(content)} > {a.max_lines}'); hard += 1
                if longest > a.max_chars:
                    issues.append(f'最长行 {longest} 字 > {a.max_chars}'); hard += 1
                for x in lines:
                    core = re.sub(r'[\s，。、；：？！「」『』（）()—…·\-\[\]“”⏱▸↓→]', '', x)
                    for k in range(0, max(0, len(core) - a.dup_len + 1), 2):
                        if core[k:k + a.dup_len] in p['vis']:
                            issues.append(f'复述幻灯「{x[:14]}…」'); soft += 1; break
            print(f"{i:>3} {p['title'][:12]:<14}{tier[:8]:<10}{budget:>5} {len(lines):>3} {longest:>5} {chars:>5}  {'; '.join(issues)}")

    if new_count or not old_count:
        for row in plan:
            if id(row) not in matched:
                print(f'✗ 时间表项目未对应到成片：{row["key"] or row["idx"]} {row["name"]}')
                hard += 1
    print(f'预算合计 {total/60:.1f} min', end='')
    if usable is None:
        print()
    elif total > usable:
        print(f' / 可用 {usable/60:.1f} min  ✗ 超 {(total-usable)/60:.1f} min'); hard += 1
    else:
        print(f' / 可用 {usable/60:.1f} min  ✓ 余 {(usable-total)/60:.1f} min')
    fs = front / total if total else 0
    print(f'前置元信息页（第一张分割页前）预算占比 {fs:.0%}（上限 {a.front_share:.0%}）' + ('  ⚠ 偏重' if fs > a.front_share else '  ✓'))
    if form == 'script' and old_count:
        print(f'口述合计 {oral_total} 字 ≈ {oral_total/old_rate:.1f} min @ {old_rate:.0f} 字/分；参与比较的口述估时 {est_total/60:.1f} min、口述预算 {old_spoken_budget/60:.1f} min；旧式总预算 {old_total/60:.1f} min', end='')
        if est_total and (old_spoken_budget > est_total * 1.25 or old_spoken_budget < est_total * 0.8):
            print('  ✗ 时间表与口述脱节（先按口述字数重填预算，再按层级增删口述）'); hard += 1
        else:
            print('  ✓')
        if oral_total and not a.user_authored:
            ratio = backup_total / oral_total
            print(f'备查合计 {backup_total} 字，是口述的 {ratio:.1f} 倍' + ('  ⚠ 备查比口述还长，台上找不到（写成「问 → 一句回答」，每页两三条）' if ratio > 1 else '  ✓'))
            if qa_form_miss:
                print(f'备查有 {qa_form_miss} 条没有写成「问：… → …」  ⚠')
    if a.prep:
        md = Path(a.prep).read_text(encoding='utf-8')
        rate = new_rate if new_count else old_rate
        n = sum(zh_len(l) for l in md.splitlines() if re.match(r'^\s*[-*]\s+', l))
        print(f'讲稿（prep）条目 {n} 字 ≈ 通读 {n/rate:.0f} min @ {rate:.0f} 字/分（超过时段 {slot_s/60:.0f} min 就读不完）' + ('  ⚠' if n / rate > slot_s / 60 else '  ✓'))
    print(f'硬违规 {hard} · 软提示 {soft}')
    sys.exit(1 if hard else 0)


if __name__ == '__main__':
    main()
