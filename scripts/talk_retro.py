#!/usr/bin/env python3
"""
talk_retro.py — 汇报后复盘：现场转写 × 成片 × 提词 → 每页用时 / 口述字 / 提词转移率 / 听众插话（D 域）

为什么有它：讲稿写得对不对，只有台上用过才知道。汇报后把录音转写切到页，算出可跨场比较的数：
提词转移率（每条提词的字 n-gram 有多少出现在该页口述里，页均；⏱ / ↓ 行不算——它们本来就不念）、
前后半用时比、各页用时；「后三分之一失真页数」要人对着口述判，脚本不出。

输入：
  --transcript  转写文件。支持两种行式：`[HH:MM:SS]` 独占一行、下一行正文；或 `HH:MM:SS 正文` 同行
  --bounds      页界文件，每行 `幻灯序号 HH:MM:SS`（该页开始时刻）；末行可写 `END HH:MM:SS`。
                页界要人来定（转写里没有页标题），按口述内容对着成片判；分割页不必列，并入相邻页
  --deck        成片 index.html（取每页标题、幻灯文字、aside 里的提词）
  --audience    可选：听众发言的行首前缀清单（每行一个）；命中的行不计入汇报人口述
  --ngram       转移率用的字 n-gram 长度（默认 3；ASR 噪声大，只看量级）
输出：每页表 + 汇总（总时长、语速、前后半占比、转移率）；--json 另存机器可读结果。
"""
import argparse, html, json, re, sys


def sec(t):
    h, m, s = t.split(':'); return int(h) * 3600 + int(m) * 60 + int(s)


def zh_len(t):
    return len(re.sub(r'[\s，。、；：？！「」（）()—…·\-\[\]“”]', '', t))


def norm(t):
    return re.sub(r'[\s，。、；：？！「」（）()—…·\-\[\]“”]', '', t)


def grams(t, n):
    t = norm(t); return {t[i:i + n] for i in range(len(t) - n + 1)}


def parse_transcript(path):
    txt = open(path, encoding='utf-8').read()
    rows = re.findall(r'\[(\d\d:\d\d:\d\d)\]\s*\n([^\n]*)', txt)
    if not rows:
        rows = re.findall(r'^(\d\d:\d\d:\d\d)\s+(.*)$', txt, re.M)
    if not rows:
        sys.exit('转写里没有识别到时间戳（[HH:MM:SS] 或行首 HH:MM:SS）')
    return [(sec(t), s.strip()) for t, s in rows]


def parse_deck(path):
    src = open(path, encoding='utf-8').read()
    pages = []
    for s in re.findall(r'<section\b.*?</section>', src, re.S):
        aside = re.search(r'<aside class="notes">(.*?)</aside>', s, re.S)
        lis = [html.unescape(re.sub(r'<[^>]+>', '', x)).strip() for x in re.findall(r'<li>(.*?)</li>', aside.group(1), re.S)] if aside else []
        body = re.sub(r'<aside class="notes">.*?</aside>|<svg.*?</svg>|<script.*?</script>', '', s, flags=re.S)
        title = re.search(r'<h[12][^>]*>(.*?)</h[12]>', body, re.S)
        title = html.unescape(re.sub(r'<[^>]+>', '', title.group(1))).strip() if title else '(无标题)'
        vis = re.sub(r'\s+', '', html.unescape(re.sub(r'<[^>]+>', ' ', body)))
        pages.append(dict(title=title, lis=[x for x in lis if x], vis=vis, divider='section-divider' in s.split('>', 1)[0]))
    return pages


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--transcript', required=True); ap.add_argument('--bounds', required=True)
    ap.add_argument('--deck', required=True); ap.add_argument('--audience'); ap.add_argument('--ngram', type=int, default=3)
    ap.add_argument('--json')
    a = ap.parse_args()
    rows = parse_transcript(a.transcript)
    pages = parse_deck(a.deck)
    bounds = []; end = None
    for line in open(a.bounds, encoding='utf-8'):
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        k, t = line.split()
        if k.upper() == 'END':
            end = sec(t)
        else:
            bounds.append((int(k), sec(t)))
    bounds.sort(key=lambda x: x[1])
    if end is None:
        end = rows[-1][0] + 1
    aud = [l.strip() for l in open(a.audience, encoding='utf-8')] if a.audience else []
    aud = [x for x in aud if x]
    is_aud = lambda t: any(t.startswith(p) for p in aud)

    out = []
    for i, (idx, t0) in enumerate(bounds):
        t1 = bounds[i + 1][1] if i + 1 < len(bounds) else end
        p = pages[idx - 1] if 0 < idx <= len(pages) else dict(title=f'#{idx}', lis=[], vis='')
        u = [t for s, t in rows if t0 <= s < t1 and not is_aud(t)]
        au = [t for s, t in rows if t0 <= s < t1 and is_aud(t)]
        speech = ''.join(u)
        G = grams(speech, a.ngram)
        hits = []
        for li in p['lis']:
            if li.startswith('⏱') or li.startswith('↓'):
                continue
            g = grams(li, a.ngram)
            hits.append(len(g & G) / len(g) if g else 0)
        out.append(dict(idx=idx, title=p['title'], sec=t1 - t0, spoken=zh_len(speech), aud_turns=len(au), aud_chars=sum(zh_len(x) for x in au),
                        cue_lines=len(p['lis']), cue_chars=sum(zh_len(x) for x in p['lis']), slide_chars=zh_len(p['vis']),
                        transfer=(sum(hits) / len(hits) if hits else None), line_hits=hits))
    tot = sum(o['sec'] for o in out); spoken = sum(o['spoken'] for o in out)
    print(f"{'#':>3} {'页':<14}{'秒':>5}{'口述字':>7}{'听众':>5}{'提词行':>6}{'提词字':>6}{'幻灯字':>6}{'转移率':>7}")
    for o in out:
        tr = f"{o['transfer']:.0%}" if o['transfer'] is not None else '—'
        print(f"{o['idx']:>3} {o['title'][:12]:<14}{o['sec']:>5}{o['spoken']:>7}{o['aud_turns']:>5}{o['cue_lines']:>6}{o['cue_chars']:>6}{o['slide_chars']:>6}{tr:>7}")
    half = len(out) // 2
    front = sum(o['sec'] for o in out[:half])
    trs = [o['transfer'] for o in out if o['transfer'] is not None]
    print(f"总时长 {tot/60:.1f} min · 口述 {spoken} 字 · 毛语速 {spoken/tot*60:.0f} 字/分 · 听众发言 {sum(o['aud_chars'] for o in out)} 字")
    print(f"前半 {half} 页占 {front/tot:.0%} · 提词平均转移率 {sum(trs)/len(trs):.0%}（n={len(trs)} 页）" if trs else f"前半 {half} 页占 {front/tot:.0%}")
    if a.json:
        json.dump(dict(pages=out, total_sec=tot, spoken=spoken), open(a.json, 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
