#!/usr/bin/env python3
"""扫 reveal 成片的屏上措辞。--notes 同时扫口述。"""

import argparse
from pathlib import Path
import re

from deck_html import (
    HEADINGS, NON_CONTENT, SourceHTML, add_deck_argument, is_notes, normalize, note_elements,
    page_key, page_sections, read_source,
)

DEFAULT_WORDS = Path(__file__).with_name('screen_voice_words.txt')

CLAUSE = r'[^。；！？!?\n]'
RULES = (
    ('对比框架', re.compile(
        rf'(?:不是|不只是|不仅是|不仅仅是|并非|没有){CLAUSE}{{0,60}}?而是'
        rf'|而(?:不(?:只是|仅是|是)|非)|与其说{CLAUSE}{{0,60}}?不如说'
    )),
    ('不等于式收句', re.compile(r'不等于')),
    ('口号式碎片', re.compile(rf'问{CLAUSE}{{1,16}}?[，,、]\s*测{CLAUSE}{{1,24}}')),
)
QUESTION = re.compile(
    r'从哪(?:儿|里)?来|(?:谁|什么人)在用|用多少|有多(?:大|小|久|强|远)(?!的)'
    r'|测得稳不稳|能说到哪|测的是哪|怎么(?:测|看|做|算|解释|处理|来的|回事)'
    r'|哪(?:个|种)(?:更|才)|是不是|有没有|能不能|会不会|稳不稳|怎么办'
)
LABEL_CLASS = re.compile(r'(?:^|-)(?:title|heading|eyebrow|badge|label|tab|kicker)(?:$|-)')
NOTE_BOUNDARY = re.compile(r'^(?:备注|备查|备份信息)(?:$|[：:（(])')
OLD_NOTE_LABEL = re.compile(r'^(?:⏱|↓\s*时间紧|要点\s*[：:]|操作提醒\s*[：:])')
BLOCKS = HEADINGS | frozenset('address article aside blockquote br button caption dd div dl dt figcaption figure footer header li main ol p pre section table tbody td th thead tr ul svg text'.split())


def hidden(node, *, voice_ignore=True):
    return (
        node.tag in NON_CONTENT
        or node.tag in {'desc', 'title', 'defs'}
        or 'hidden' in node.attrs
        or (voice_ignore and 'data-screen-voice-ignore' in node.attrs)
        or bool(re.search(r'(?:^|;)\s*(?:display\s*:\s*none|visibility\s*:\s*hidden)\b',
                          node.attrs.get('style') or '', re.I))
    )


def is_label(node):
    return (
        node.tag in HEADINGS | {'th', 'dt', 'caption'}
        or node.attrs.get('role') in {'heading', 'tab', 'columnheader', 'rowheader'}
        or any(LABEL_CLASS.search(c) for c in node.classes)
        or any(c in {'ui-section', 'ui-meta', 'who', 'g-chip'} for c in node.classes)
    )


def segments(root, skip):
    """Keep inline markup in the same text run; do not join separate blocks."""
    pending = []

    def visit(node, label):
        for child in node.children:
            if isinstance(child, str):
                pending.append(child)
            elif not skip(child):
                if child.tag == 'br':
                    pending.append(' ')
                elif child.tag in BLOCKS or (is_label(child) and not label):
                    yield from flush(label)
                    yield from visit(child, label or is_label(child))
                    yield from flush(label or is_label(child))
                else:
                    yield from visit(child, label)

    def flush(label):
        value = normalize(''.join(pending))
        pending.clear()
        if value:
            yield label, value

    yield from visit(root, is_label(root))
    yield from flush(is_label(root))


def load_terms(words, blacklist):
    terms = {}
    for line in read_source(words).splitlines():
        if line.strip() and not line.lstrip().startswith('#'):
            label, sep, word = line.partition('label:')
            label_only = not label.strip() and bool(sep)
            terms[(word if label_only else line).strip()] = label_only
    if blacklist is None or not blacklist.is_file():
        return terms

    active = False
    for line in read_source(blacklist).splitlines():
        if re.match(r'^#{1,2}\s', line):
            active = bool(re.match(r'^##\s+汇报\s*deck(?:\b|[（(])', line))
        if not active or not line.startswith('- '):
            continue
        # Markdown prose and citations are explanatory. Read the actual list after the label.
        body = re.sub(r'（[^（）]*）|\([^()]*\)', ' ', line[2:])
        # Backticks hold examples or a regex. The built-in syntax rules already cover regexes.
        ticks = re.findall(r'`([^`]+)`', body)
        clean = re.sub(r'`[^`]+`', '', body)
        heading, sep, rest = clean.partition('：')
        label_only = heading.startswith(('标题里', 'bullet 前缀'))
        if heading.startswith('对称句式'):
            continue
        for item in ticks + (rest.split('·') if sep and '·' in rest else []):
            term = item.split('——', 1)[0].strip(' 「」“”')
            if term and re.fullmatch(r'[\w\u3400-\u9fff ，、：]+', term) and not term.isdecimal():
                terms.setdefault(term, label_only)
    # Ignore an empty prefix-only entry and prefer the longer phrase where terms overlap.
    return dict(sorted(((w, label) for w, label in terms.items() if w), key=lambda item: -len(item[0])))


def oral_segments(aside, skip=hidden):
    for _, value in segments(aside, skip):
        if NOTE_BOUNDARY.match(value):
            break
        if not OLD_NOTE_LABEL.match(value):
            yield False, re.sub(r'^口述\s*[：:]?\s*', '', value, count=1)


def lint_text(value, label, screen, terms):
    spans = []

    def report(category, start, end, whole=False):
        if any(start < right and end > left for left, right in spans):
            return
        spans.append((start, end))
        hits.append((category, value if whole else value[start:end]))

    hits = []
    for category, regex in RULES:
        for match in regex.finditer(value):
            report(category, *match.span(), whole=True)
    if screen and label and QUESTION.search(value):
        report('口语问句标签', 0, len(value), whole=True)
    for term, label_only in terms.items():
        if label_only and not (screen and label):
            continue
        for match in re.finditer(re.escape(term), value):
            report('词表措辞', *match.span(), whole=True)
    return hits


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    add_deck_argument(parser)
    parser.add_argument('--notes', action='store_true', help='追加扫描口述')
    parser.add_argument('--wordlist', type=Path, default=DEFAULT_WORDS)
    parser.add_argument('--blacklist', type=Path, help='可选的已判决 Markdown 词表')
    args = parser.parse_args()
    try:
        terms = load_terms(args.wordlist, args.blacklist)
        pages = list(page_sections(SourceHTML(read_source(args.deck))))
        if not pages:
            raise ValueError('没有找到页面')
    except (OSError, ValueError) as exc:
        parser.exit(2, f'{exc}\n')

    hits = 0
    for i, page in enumerate(pages, 1):
        layers = [('屏上', segments(page, lambda node: hidden(node) or is_notes(node) or node.tag == 'section'))]
        if args.notes:
            layers.extend(('口述', oral_segments(aside)) for aside in note_elements(page))
        for layer, blocks in layers:
            seen = set()
            for label, value in blocks:
                for category, match in lint_text(value, label, layer == '屏上', terms):
                    diagnostic = (category, match)
                    if diagnostic in seen:
                        continue
                    seen.add(diagnostic)
                    hits += 1
                    print(f'{layer} p{i} {page_key(page)} ｜ {category} ｜ {match}')
    print(f'合计命中 {hits}')
    return int(hits > 0)


if __name__ == '__main__':
    raise SystemExit(main())
