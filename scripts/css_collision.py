#!/usr/bin/env python3
"""查 theme.css 中含撞名类、实际命中成片的规则。--static 保留纯静态比对。"""

import argparse
from collections import defaultdict
from dataclasses import dataclass
import json
from pathlib import Path
import re
import subprocess

from deck_html import SourceHTML, read_source

ASSETS = Path(__file__).resolve().parents[1] / 'assets'
CSS_PART = re.compile(r'''/\*.*?\*/|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|\\.|[()[\]{},;]''', re.S)
IDENT = r'[-_a-zA-Z\u0080-\uffff][\w-]*'
CLASS = re.compile(rf'\.({IDENT})')
ID = re.compile(rf'#({IDENT})')
CLASS_ATTR = re.compile(r'''\[\s*class\s*~=\s*(?:"([^"]+)"|'([^']+)'|([-\w]+))[^\]]*\]''', re.I)
GROUP = re.compile(r'^@(?:media|supports|layer|container|scope|starting-style|document)\b')
PROPERTY = re.compile(rf'^\s*({IDENT})\s*:')
JS_COMMENT_OR_STRING = re.compile(r'''//[^\n]*|/\*[\s\S]*?\*/|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|`(?:\\.|[^`\\])*`''')
# These classes are intentional integration points for the scaffold and components.
SCAFFOLD_CLASSES = {'slides', 'slide-body', 'cover', 'closing', 'interactive-slide', 'gloss'}


@dataclass
class Rule:
    selectors: list[str]
    declarations: dict[str, str]
    group: tuple[str, ...]


def split_css(value, delimiter):
    """Split at the top level, including selector lists with functional pseudo-classes."""
    spans = []
    depth = start = 0
    for part in CSS_PART.finditer(value):
        token = part.group()
        if token in ('(', '[', '{'):
            depth += 1
        elif token in (')', ']', '}'):
            depth -= 1
        elif token == delimiter and depth == 0:
            spans.append(value[start:part.start()].strip())
            start = part.end()
    return spans + [value[start:].strip()]


def rules(source, scope=()):
    """Read style rules and keep the containing at-rules for the report."""
    source = re.sub(r'/\*.*?\*/', ' ', source, flags=re.S)
    depth = brackets = start = body = 0
    for part in CSS_PART.finditer(source):
        token = part.group()
        if token in ('(', '['):
            brackets += 1
        elif token in (')', ']'):
            brackets -= 1
        elif brackets:
            continue
        elif token == ';' and not depth:
            start = part.end()
        elif token == '{':
            if not depth:
                heading = source[start:part.start()].strip()
                body = part.end()
            depth += 1
        elif token == '}':
            depth -= 1
            if depth:
                continue
            contents = source[body:part.start()]
            if GROUP.match(heading):
                yield from rules(contents, (*scope, heading))
            elif heading and not heading.startswith('@'):
                declarations = {m.group(1): entry[m.end():].strip()
                                for entry in split_css(contents, ';') if (m := PROPERTY.match(entry))}
                yield Rule(split_css(heading, ','), declarations, scope)
            start = part.end()


def unquoted(selector):
    return re.sub(r'''"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*' ''', '""', selector, flags=re.X)


def selector_classes(selector):
    return set(CLASS.findall(unquoted(selector))) | {
        next(value for value in match.groups() if value is not None)
        for match in CLASS_ATTR.finditer(selector)
    }


def collision_candidates(deck, allow):
    definitions = defaultdict(set)
    for rule in rules(read_source(deck / 'deck.css')):
        for selector in rule.selectors:
            # Reveal is the common scope prefix of both sheets.
            names = selector_classes(re.sub(r'^\.reveal\s+(?![>+~\s])', '', selector))
            for name in names:
                if name not in allow:
                    definitions[name].add(selector)
    candidates = []
    for rule in rules(read_source(deck / 'theme.css')):
        selectors = []
        for selector in rule.selectors:
            names = sorted(selector_classes(selector) & definitions.keys())
            if names:
                selectors.append((selector, names))
        if selectors:
            candidates.append((rule, selectors))
    return definitions, candidates


def static_collision(deck, allow):
    definitions, candidates = collision_candidates(deck, allow)
    matches = defaultdict(list)
    for rule, selectors in candidates:
        for selector, names in selectors:
            for name in names:
                matches[name].append((selector, rule.declarations))
    for name in sorted(matches):
        print(f'.{name}')
        for selector in sorted(definitions[name]):
            print(f'  deck.css  {selector}')
        for selector, properties in matches[name]:
            print(f'  theme.css {selector}  → {", ".join(properties)}')
    print(f'撞名 {len(matches)} 个')
    return int(bool(matches))


def rendered_collision(index, allow, playwright):
    _, candidates = collision_candidates(index.parent, allow | SCAFFOLD_CLASSES)
    queries = [{'selector': selector, 'groups': rule.group}
               for rule, selectors in candidates for selector, _ in selectors]
    if queries:
        command = ['node', str(Path(__file__).with_name('css_collision.mjs')), str(index)]
        if playwright:
            command.append(playwright)
        process = subprocess.run(command, input=json.dumps(queries), capture_output=True, text=True)
        if process.returncode:
            raise OSError(process.stderr.strip() or f'浏览器检查退出码 {process.returncode}')
        results = iter(json.loads(process.stdout))
    else:
        results = iter(())
    count = 0
    for rule, selectors in candidates:
        matches = [(selector, names, hits) for selector, names in selectors if (hits := next(results))]
        if not matches:
            continue
        count += 1
        heading = ', '.join(selector for selector, _, _ in matches)
        names = sorted({name for _, names, _ in matches for name in names})
        print(f'theme.css {" / ".join((*rule.group, heading))}  （{", ".join("." + name for name in names)}）')
        print('  设置 ' + '; '.join(f'{key}: {value}' for key, value in rule.declarations.items()))
        for selector, _, hits in matches:
            if len(matches) > 1:
                print(f'  选择器 {selector}')
            for hit in hits:
                prefix = '    ' if len(matches) > 1 else '  '
                print(f'{prefix}p{hit["page"]}  {hit["element"]}')
    print(f'实际撞名规则 {count} 条')
    return int(bool(count))


def factory_usage():
    # Reveal wrappers/states generated outside section_templates.html and deck_ui.js.
    classes = set('reveal reveal-viewport slides present past future visible current-fragment fragment slide-background has-dark-background has-light-background speaker-notes overview print-pdf'.split())
    ids = set()
    paths = [ASSETS / 'section_templates.html', ASSETS / 'deck_ui.js']
    paths.extend(path for path in sorted((ASSETS / 'interactive_template').rglob('*'))
                 if path.suffix in ('.html', '.js') and '.before-' not in path.name)
    for path in paths:
        source = read_source(path)
        js = [source] if path.suffix == '.js' else []
        if path.suffix == '.html':
            for node in SourceHTML(source).root.walk():
                classes.update(node.classes)
                if node.attrs.get('id'):
                    ids.add(node.attrs['id'])
                if node.tag == 'script':
                    js.append(node.text())
        for script in js:
            for match in JS_COMMENT_OR_STRING.finditer(script):
                value = match.group()
                if value.startswith('/'):
                    continue
                # Includes classList arguments, selector strings, and HTML strings built by JS.
                classes.update(re.findall(IDENT, value[1:-1]))
                ids.update(ID.findall(unquoted(value[1:-1])))
    return classes, ids


def reachable(selector, classes, ids):
    """Conservative static check of required positive class and ID references."""
    # Exclude attributes and negative conditions. Optional alternatives match if any can match.
    base = ''
    depth = start = 0
    for token in CSS_PART.finditer(selector):
        value = token.group()
        if value in ('[', '('):
            if not depth:
                start = token.start()
                base += selector[:start]
            depth += 1
        elif value in (']', ')'):
            depth -= 1
            if depth:
                continue
            prefix = re.search(r':(is|where|has)$', base)
            if value == ')' and prefix and not any(
                reachable(item, classes, ids) for item in split_css(selector[start + 1:token.start()], ',')
            ):
                return False
            if value == ']' and not selector_classes(selector[start:token.end()]) <= classes:
                return False
            return reachable(base + selector[token.end():], classes, ids)
    selector = unquoted(selector)
    return set(CLASS.findall(selector)) <= classes and set(ID.findall(selector)) <= ids


def legacy_report(theme):
    classes, ids = factory_usage()
    # Banner comments name the theme's legacy blocks. Preserve source order within each block.
    groups = defaultdict(list)
    heading = '基础规则'
    for source in re.split(r'(/\*\s*={3,}.*?\*/)', read_source(theme), flags=re.S):
        if source.startswith('/*') and re.match(r'/\*\s*={3,}', source):
            heading = next((line.strip(' =*/') for line in source.splitlines()
                            if line.strip(' =*/')), '基础规则')
            continue
        for rule in rules(source):
            unknown = [sel for sel in rule.selectors if not reachable(sel, classes, ids)]
            if unknown:
                groups[heading].append((rule.group, unknown))
    print(f'出厂使用证据缺失的主题选择器（{theme.name}）')
    for heading, entries in groups.items():
        print(f'[{heading}]')
        for scope, selectors in entries:
            prefix = ' / '.join(scope) + ' → ' if scope else ''
            print(f'  {prefix}{", ".join(selectors)}')
    print(f'候选选择器 {sum(len(selectors) for entries in groups.values() for _, selectors in entries)} 条')
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('deck', nargs='?', help='deck 目录或 index.html')
    parser.add_argument('--allow', default='', help='用逗号分隔的豁免类名')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--static', action='store_true', help='只比对 CSS 类名')
    mode.add_argument('--legacy-report', action='store_true', help='只报告 skill 自带主题的遗留选择器')
    parser.add_argument('--playwright', help='node_modules 或其父目录，也可设 PLAYWRIGHT_ROOT')
    args = parser.parse_args()
    if not args.legacy_report and not args.deck:
        parser.error('请指定 deck 目录或 index.html')
    try:
        deck = Path(args.deck) if args.deck else ASSETS
        directory = deck if deck.is_dir() else deck.parent
        if args.legacy_report:
            return legacy_report(directory / 'theme.css')
        allow = {item.strip().lstrip('.') for item in re.split('[,，、]', args.allow)}
        if args.static:
            return static_collision(directory, allow)
        index = deck / 'index.html' if deck.is_dir() else deck
        if not index.is_file():
            raise OSError(f'找不到成片 {index}')
        return rendered_collision(index, allow, args.playwright)
    except OSError as error:
        parser.exit(2, f'{error}\n')


if __name__ == '__main__':
    raise SystemExit(main())
