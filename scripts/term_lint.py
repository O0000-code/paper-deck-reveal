#!/usr/bin/env python3
"""按论证账本的「术语与口径」表检查屏上文字和口述中的禁用叫法。"""

import argparse
from pathlib import Path
import re

from deck_html import (SourceHTML, add_deck_argument, is_notes, note_elements,
                       page_key, page_sections, read_source)
from screen_voice_lint import hidden, oral_segments, segments

COLUMNS = {'屏上名', '口述名', '不用的叫法'}
HEADING = re.compile(r'^\s{0,3}(#{1,6})\s+(.*)$')
SEPARATOR = re.compile(r'^\s*:?-{3,}:?\s*$')


def cells(line):
    return [cell.strip().strip('`') for cell in re.split(r'(?<!\\)\|', line.strip().strip('|'))]


def forbidden_terms(source):
    lines = source.splitlines()
    level = None
    for i, line in enumerate(lines[:-1]):
        head = HEADING.match(line)
        if head:
            if level is not None and len(head[1]) <= level:
                level = None
            if '术语与口径' in head[2]:
                level = len(head[1])
        if level is None or '|' not in line or '|' not in lines[i + 1]:
            continue
        header = cells(line)
        divider = cells(lines[i + 1])
        if not COLUMNS <= set(header) or len(header) != len(divider) or not all(map(SEPARATOR.fullmatch, divider)):
            continue
        col = header.index('不用的叫法')
        words = {}
        for row in lines[i + 2:]:
            if '|' not in row or HEADING.match(row):
                break
            data = cells(row)
            if len(data) != len(header):
                raise ValueError(f'术语与口径表的列数不符：{row}')
            for entry in re.split(r'[,，、]', data[col]):
                word = entry.strip().strip('`「」“”')
                if word and word not in {'-', '—', '无'}:
                    words[word] = None
        return words
    raise ValueError('术语与口径表缺失，或缺列：屏上名 / 口述名 / 不用的叫法')


def term_hidden(node):
    style = node.attrs.get('style') or ''
    return (hidden(node, voice_ignore=False)
            or bool(re.search(r'(?:^|;)\s*opacity\s*:\s*0(?:\.0*)?\s*(?:!important\s*)?(?:;|$)', style, re.I)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ledger', required=True, type=Path, help='论证账本 Markdown')
    add_deck_argument(parser)
    args = parser.parse_args()
    try:
        words = forbidden_terms(read_source(args.ledger))
        slides = list(page_sections(SourceHTML(read_source(args.deck))))
        if not slides:
            raise ValueError('没有找到页面')
    except (OSError, ValueError) as error:
        parser.exit(2, f'{error}\n')

    matches = 0
    for number, slide in enumerate(slides, 1):
        layers = [('屏上', segments(slide, lambda node: term_hidden(node) or is_notes(node)
                              or node.tag in {'section', 'iframe'}))]
        layers.extend(('口述', oral_segments(note, term_hidden)) for note in note_elements(slide))
        for layer, blocks in layers:
            for _, sentence in blocks:
                for word in words:
                    for hit in re.finditer(re.escape(word), sentence):
                        snippet = sentence[max(0, hit.start() - 30):hit.end() + 30]
                        print(f'p{number} {page_key(slide)} ｜ {layer} ｜ 「{word}」 ｜ {snippet}')
                        matches += 1
    print(f'禁用叫法命中 {matches} 处')
    return int(bool(matches))


if __name__ == '__main__':
    raise SystemExit(main())
