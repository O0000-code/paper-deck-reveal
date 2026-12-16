#!/usr/bin/env python3
"""按 key 管理 reveal 页面。用法：python3 deck_pages.py <index.html> <命令> --help。"""

import argparse
from collections import Counter
from contextlib import contextmanager
import fcntl
from html import escape
import json
import os
from pathlib import Path
import re
import stat
import sys
import tempfile

from deck_html import (
    SourceHTML, fallback_key, note_elements, page_key, page_sections, page_title,
    read_source, section_children, slides_root,
)

ARCHIVE_HEAD = '<!doctype html>\n<meta charset="utf-8">\n<!-- deck_pages.py parked pages -->\n'


def named(sections):
    counts = Counter(map(page_key, sections))
    return [(page_key(s) if counts[page_key(s)] == 1 else fallback_key(s), s) for s in sections]


def lookup(sections, key):
    matches = [s for s in sections if key in (page_key(s), fallback_key(s))]
    if len(matches) != 1:
        message = '页名有歧义，请用 list 显示的类型与标题，或给页面加唯一 id' if matches else '找不到页面'
        raise ValueError(f'{message} {key}')
    return matches[0]


def exact_section(source):
    tree = SourceHTML(source)
    sections = section_children(tree.root)
    if (len(sections) != 1 or not sections[0].closed
            or source[:sections[0].start].strip() or source[sections[0].end:].strip()):
        raise ValueError('输入文件须包含一个完整的 <section>…</section>')
    return sections[0]


def same_position(source, node, text):
    return source[:node.start] + text + source[node.end:]


def insert_at(source, offset, text):
    newline = '\r\n' if '\r\n' in source else '\n'
    return source[:offset] + newline + text + newline + source[offset:]


def read_archive(path):
    if not path.exists():
        return ARCHIVE_HEAD, []
    source = read_source(path)
    if not source.startswith(ARCHIVE_HEAD):
        raise ValueError('parked.html 已存在，但缺少 deck_pages.py 生成的文件头')
    entries = []
    for entry in SourceHTML(source).root.elements():
        if 'data-deck-park' not in entry.attrs:
            continue
        meta = json.loads(entry.attrs['data-deck-park'])
        children = section_children(entry)
        if not entry.closed or len(children) != 1 or not children[0].closed:
            raise ValueError('parked.html 中有不完整的页面')
        if not isinstance(meta, dict) or not isinstance(meta.get('key'), str) or 'after' not in meta:
            raise ValueError('parked.html 中有无效的暂存记录')
        entries.append((meta, entry, children[0]))
    return source, entries


@contextmanager
def directory_lock(path):
    fd = os.open(path, os.O_RDONLY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        os.close(fd)


def write_atomic(path, source):
    fd, tmp = tempfile.mkstemp(prefix=f'.{path.name}-', dir=path.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8', newline='') as file:
            if path.exists():
                os.fchmod(file.fileno(), stat.S_IMODE(path.stat().st_mode))
            file.write(source)
            file.flush()
            os.fsync(file.fileno())
        os.replace(tmp, path)
    finally:
        Path(tmp).unlink(missing_ok=True)


def backup(path, source, command, key):
    label = re.sub(r'[^\w.-]+', '-', key).strip('.-')[:45] or 'page'
    prefix = f'.before-{command}-{label}' + ('-parked' if path.name == 'parked.html' else '')
    attempt = 1
    while True:
        suffix = '' if attempt == 1 else f'-{attempt}'
        copy = path.with_name(f'{prefix}{suffix}.html')
        try:
            with copy.open('x', encoding='utf-8', newline='') as file:
                file.write(source)
                file.flush()
                os.fsync(file.fileno())
            return copy
        except FileExistsError:
            attempt += 1


def ensure_new(sections, new, old=None, *, shared_key=False):
    key = page_key(new)
    already_shared = old is not None and page_key(old) == key
    for section in sections:
        if section is old or page_key(section) != key:
            continue
        # Existing decks may reuse a class (e.g. cover and closing).
        if not (shared_key or already_shared) or fallback_key(section) == fallback_key(new):
            raise ValueError(f'页面 key 已存在 {key}')


def move_page(source, page, anchor):
    if page is anchor:
        raise ValueError('不能把一页移到它自己之后')
    if page.parent is not anchor.parent and page.parent.tag == 'section' and len(section_children(page.parent)) == 1:
        raise ValueError('纵向栈仅剩一页，请保留该页或先移入另一页')
    text = source[page.start:page.end]
    removed = same_position(source, page, '')
    offset = anchor.end - (page.end - page.start if page.end < anchor.end else 0)
    return insert_at(removed, offset, text)


def edit(args, deck, source, tree, sections):
    command = args.command
    archive = deck.with_name('parked.html')
    if deck == archive:
        raise ValueError('请传入 deck 的 index.html')
    key = args.after if command == 'insert' else args.key
    page = lookup(sections, key) if command != 'unpark' else None
    if command in {'put', 'insert'}:
        raw = read_source(args.file)
        new = exact_section(raw)
        if section_children(new):
            raise ValueError('请一次传入一张页面')
        # Parked keys are reserved so their pages can be restored.
        _, entries = read_archive(archive)
        ensure_new(sections + [s for _, _, s in entries], new, page if command == 'put' else None)
        if command == 'put':
            old_notes = note_elements(page)
            if old_notes and not note_elements(new):
                notes = ''.join(source[n.start:n.end] for n in old_notes)
                raw = raw[:new.close_start] + notes + raw[new.close_start:]
            updates = [(deck, source, same_position(source, page, raw))]
        else:
            updates = [(deck, source, insert_at(source, page.end, raw))]
    elif command == 'move':
        updates = [(deck, source, move_page(source, page, lookup(sections, args.after)))]
    else:
        stored, entries = read_archive(archive)
        if command == 'park':
            siblings = section_children(page.parent)
            index = next(i for i, sibling in enumerate(siblings) if sibling is page)
            if page.parent.tag == 'section' and len(siblings) == 1:
                raise ValueError('纵向栈仅剩一页，请保留该页或先移入另一页')
            earlier = siblings[index - 1] if index else None
            meta = {'key': key, 'after': None}
            if sum(page_key(s) == page_key(page) for s in sections) > 1:
                meta['shared_key'] = True
            if earlier is not None:
                # A preceding stack is a structural anchor even though it has no own slide number.
                meta['after'] = next(k for k, s in named(siblings) if s is earlier)
            if page.parent.tag == 'section':
                meta['stack'] = page_key(page.parent)
            if any(m['key'] == key for m, _, _ in entries):
                raise ValueError(f'暂存页已存在 {key}')
            raw = source[page.start:page.end]
            encoded = escape(json.dumps(meta, ensure_ascii=False), quote=True)
            parked = f'<div data-deck-park="{encoded}">{raw}</div>\n'
            updates = [(archive, stored if archive.exists() else None, stored + parked),
                       (deck, source, same_position(source, page, ''))]
        else:
            matches = [item for item in entries if key in (item[0]['key'], page_key(item[2]), fallback_key(item[2]))]
            if len(matches) != 1:
                raise ValueError(f'暂存页不存在或页名有歧义 {key}')
            meta, wrapper, parked = matches[0]
            ensure_new(sections, parked, shared_key=meta.get('shared_key', False))
            if args.after:
                offset = lookup(sections, args.after).end
            else:
                parent = slides_root(tree)
                if 'stack' in meta:
                    parent = lookup(section_children(parent), meta['stack'])
                if meta['after'] is None:
                    offset = parent.open_end
                else:
                    offset = lookup(section_children(parent), meta['after']).end
            raw = stored[parked.start:parked.end]
            updates = [(deck, source, insert_at(source, offset, raw)),
                       (archive, stored, same_position(stored, wrapper, ''))]
    backups = [backup(p, old, command, key) for p, old, _ in updates if old is not None]
    # Transfer writes the destination first, so a process interruption leaves a copy.
    path, old_source, new_source = updates[0]
    write_atomic(path, new_source)
    if len(updates) == 2:
        other, _, other_source = updates[1]
        try:
            write_atomic(other, other_source)
        except OSError:
            if old_source is None:
                path.unlink()
            else:
                write_atomic(path, old_source)
            raise
    print(f'{command} {key} · 备份 {", ".join(p.name for p in backups)}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('deck', type=Path)
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('list')
    for command in ('get', 'put', 'insert', 'move', 'park', 'unpark'):
        sub = commands.add_parser(command)
        if command != 'insert':
            sub.add_argument('key')
        if command in {'insert', 'move', 'unpark'}:
            sub.add_argument('--after', required=command != 'unpark')
        if command in {'insert', 'put'}:
            sub.add_argument('file', type=Path)
    args = parser.parse_args()
    deck = args.deck.resolve()
    try:
        with directory_lock(deck.parent):
            source = read_source(deck)
            tree = SourceHTML(source)
            container = slides_root(tree)
            if container is None or not container.closed:
                raise ValueError('找不到完整的 .slides 容器')
            sections = list(page_sections(tree))
            if any(not s.closed for s in [*section_children(container), *sections]):
                raise ValueError('成片含有未闭合的 <section>')
            if args.command == 'list':
                for i, (key, page) in enumerate(named(sections), 1):
                    marker = '有' if note_elements(page) else '无'
                    print(f'{i}\t{key}\t{page_title(page)}\tnotes {marker}')
            elif args.command == 'get':
                page = lookup(sections, args.key)
                sys.stdout.buffer.write(source[page.start:page.end].encode('utf-8'))
            else:
                edit(args, deck, source, tree, sections)
    except (OSError, ValueError) as exc:
        parser.exit(2, f'{exc}\n')


if __name__ == '__main__':
    main()
