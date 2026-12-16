#!/usr/bin/env python3
"""claim_lint.py — 推断强度检查（paper_correctness.md Gate 3 Case C/D）：扫成片的屏上文字与备注，
找把「不显著」写成「相等」的结果句，和「只有 / 唯一」这类排他句。
  FAIL  等同句：结果（改善 / 变化 / 效果 / 幅度 / 模式……）写成「没有差别 / 一样 / 相同 / 相当 / 一致 / 同样有效」，
        「两组没有差异」「证明了…一样」。
        豁免只看否定、疑问、假设是否真的修饰这一处：同一分句里、在等同说法之前或之中，且中间没有「说明 / 因此 / 表明」
        这类推论词；疑问要落在等同说法所在的分句。「不能认为两组效果相同」「两组效果相同吗」不报；
        「未检出显著差异，因此两组效果相同」「未检出显著差异说明两组效果相同」「两组效果相同，你是否同意？」照报。
        加引号的「没有差别」是在说模型或假设的名字（如贝叶斯因子「支持没有差别」），不算；备查里的提问不算。
  WARN  排他句：变的只有 / 唯一的区别 / 只改变了 ……——回论证账本核对「操纵之外还有什么一起变」，核过的留着。
它只认措辞，管不到「真诚才缓解」这类借来的推理——那是论证账本与同行审读的事。
用法：python3 claim_lint.py <deck 目录或 index.html>
退出码：0 通过；1 有等同句；2 输入不对（读不到任何 <section>）。"""
import re, sys, html as H
from deck_html import deck_index, read_source

SAME = r'(?:没有差别|没有区别|没有差异|无差别|无差异|都一样|一样|相同|相当|一致|同样有效|同样好)'
EQ = re.compile(
    r'(?:改善|变化|效果|结果|收益|幅度|好处|模式|表现|得分|作用)[^，,。；;「」“”]{0,10}' + SAME +
    r'|(?:两组|二者|两者|组间)(?:之间)?(?:在[^，,。；;]{0,8}上)?(?:都|均)?(?:没有|无)(?:差别|差异|区别)'
    r'|(?:两组|二者|两者)(?:都|均)?同样(?:有效|好)'
    r'|证明了?[^，,。；;]{0,12}(?:相同|一样|等效|没有差)'
    r'|\bno difference between|\bequally effective')
# 豁免：同一分句里、在等同说法之前出现
NEG = re.compile(r'是不是|一不一样|会不会|有没有|是否|不一样|并不|并非|不是|不能|不可|不等于|未证明|没有证明|尚未|不代表|而不是|'
                 r'未检出|没有检出|没有检测到|难以|无法|≠|假设|假定|如果|若|零假设|H0|预期|预设|\bnot\b|\bcannot\b|\bif\b|\bassum')
EXC = re.compile(r'变的只有|唯一的区别|唯一的差别|只改变了|只操纵了|只有[^，,。；;]{0,6}不同')
NOTES = re.compile(r"<aside\b(?=[^>]*\bclass\s*=\s*[\"'][^\"']*\bnotes\b)[^>]*>(.*?)</aside>", re.S | re.I)


BLOCK = r'(?:td|th|p|li|ul|ol|div|dd|dt|dl|h\d|figcaption|section|table|tr|br)'
CONNECT = re.compile(r'说明|因此|所以|表明|意味着|可见|故而|于是|这就是说|也就是说|即')   # 否定只管到这类推论词之前
MODAL = re.compile(r'(?:能|可以|可|直接|就|一定|必然|足以|足够|够|据此|由此)*')


def text(s):   # 块级边界分段（相邻两格不拼成一句）；行内标签直接去掉，不插空格（<strong>没有差异</strong> 照样连得上）
    s = re.sub(r'<(?:script|style)\b.*?</(?:script|style)>|<!--.*?-->', '', s, flags=re.S | re.I)
    s = re.sub(r'</?' + BLOCK + r'\b[^>]*>', '\n', s, flags=re.I)
    return H.unescape(re.sub(r'<[^>]+>', '', s))


QUEST = re.compile(r'吗|呢|[？?]')


def hit(rx, sent):
    """rx 在 sent 里的一处命中，且它没有被否定、疑问或假设修饰。返回命中或 None。
    否定 / 假设：同一分句里、在命中之前或之中，且和命中之间没有推论词（「未检出差异说明两组相同」里的「未检出」管不到「相同」）。
    疑问：命中所在的分句本身是问句（「两组效果相同吗」）；别的分句是问句不算（「两组效果相同，你是否同意？」照报）。"""
    for m in rx.finditer(sent):
        start = max(sent.rfind(c, 0, m.start()) for c in '，,：:') + 1
        ends = [i for i in (sent.find(c, m.end()) for c in '，,：:') if i >= 0]
        clause_end = min(ends) if ends else len(sent)
        seg = sent[start:m.end()]
        covered = False
        for n in NEG.finditer(seg):
            between = seg[n.end():m.start() - start] if n.end() < m.start() - start else ''
            c = CONNECT.search(between)
            # 推论词阻断否定，除非否定直接修饰这个推论词（「并不能直接说明」：中间只隔情态副词）
            if not c or MODAL.fullmatch(between[:c.start()]):
                covered = True; break
        if not covered and QUEST.search(sent[m.end():clause_end]):
            covered = True
        if not covered:
            return m
    return None


def main(argv):
    if not argv:
        print(__doc__); return 2
    try:
        source = read_source(deck_index(argv[0]))
    except OSError as exc:
        print(f'输入错误：{exc}', file=sys.stderr); return 2
    src = re.sub(r'<(?:script|style)\b.*?</(?:script|style)>|<!--.*?-->', '', source, flags=re.S | re.I)
    secs = re.split(r'(?=<section\b)', src)[1:]
    if not secs:
        print(f'输入错误：{argv[0]} 里没有 <section>，没有可检查的页'); return 2
    fail = warn = 0
    for i, s in enumerate(secs, 1):
        notes = ''.join(NOTES.findall(s))
        vis = NOTES.sub('', s)
        if 'refs-page' in vis[:vis.find('>') + 1]:
            continue
        for layer, t in (('屏上', text(vis)), ('备注', text(notes))):
            for sent in re.split(r'(?<=[。；！!;])|(?<=[？?])|\n', t):
                sent = ' '.join(sent.split())
                if not sent or sent.startswith('问：'):
                    continue   # 备查里「问：」开头的提问本身不是论断
                if hit(EQ, sent):
                    fail += 1; print(f'p{i} {layer} FAIL 等同句：{sent[:90]}')
                elif hit(EXC, sent):
                    warn += 1; print(f'p{i} {layer} WARN 排他句：{sent[:90]}')
    print(f'等同句 {fail} · 排他句 {warn}')
    return 1 if fail else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
