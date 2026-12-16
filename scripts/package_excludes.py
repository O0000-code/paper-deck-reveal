"""Print NUL-delimited rsync exclusions for unreferenced underscore paths and unreferenced vendor libraries.

Vendor libraries: a script or stylesheet under assets/vendor/ that nothing in the deck references (an older version left
behind after an upgrade, e.g. deck-charts-1.0.0 next to 1.1.0). It happened in two deliveries in a row and each time the
packaging session deleted it by hand. License and notice files stay: they are small and dropping the wrong one is worse."""

from collections import deque
from pathlib import Path
import os
import re
import sys
from urllib.parse import unquote, urlsplit

from deck_html import SourceHTML, read_source

CSS_URL = re.compile(r'''url\(\s*(?:"([^"]*)"|'([^']*)'|([^)'"]+?))\s*\)|@import\s+["']([^"']+)["']''', re.I)
JS_PATH = re.compile(r'''//[^\n]*|/\*[\s\S]*?\*/|["'`]([^\s"'\x60<>]+)["'`]''')
URL_ATTRS = {'src', 'href', 'xlink:href', 'poster', 'data', 'srcdoc', 'data-src', 'data-background-iframe',
             'data-background-image', 'data-background-video', 'data-background'}


def css_links(source):
    for match in CSS_URL.finditer(re.sub(r'/\*.*?\*/', '', source, flags=re.S)):
        yield next(value for value in match.groups() if value is not None)


def html_links(source):
    for node in SourceHTML(source).root.walk():
        for name in URL_ATTRS & node.attrs.keys():
            value = node.attrs[name]
            if not value:
                continue
            if name == 'srcdoc':
                yield from html_links(value)
            elif name == 'data-background-video':
                yield from value.split(',')
            else:
                yield value
        srcset = node.attrs.get('srcset') or node.attrs.get('data-srcset')
        if srcset and not srcset.lstrip().startswith('data:'):
            yield from (chunk.split()[0] for chunk in srcset.split(',') if chunk.strip())
        if node.attrs.get('style'):
            yield from css_links(node.attrs['style'])
        if node.tag == 'style':
            yield from css_links(node.text())
        if node.tag == 'script':
            yield from js_links(node.text())


def js_links(source):
    for match in JS_PATH.finditer(source):
        if match.group(1):
            yield match.group(1)


def references(path):
    if path.suffix.lower() in {'.html', '.htm'}:
        yield from html_links(read_source(path))
    elif path.suffix.lower() == '.css':
        yield from css_links(read_source(path))
    elif path.suffix.lower() in {'.js', '.mjs', '.cjs', '.json'}:
        yield from js_links(read_source(path))
    elif path.suffix.lower() == '.svg':
        yield from html_links(read_source(path))


def local_target(parent, value, root):
    try:
        url = urlsplit(value.strip())
    except ValueError:
        return None
    if url.scheme or url.netloc or url.path in {'', '.', '..'}:
        return None
    target = parent / unquote(url.path)
    # Keep lexical names for rsync, including an underscore symlink used as an asset.
    normalized = Path(os.path.abspath(target))
    return normalized if normalized.is_relative_to(root) and normalized.exists() else None


def exclusions(root):
    roots = [root / 'index.html', *(path for path in (root / 'interactive').glob('*.html')
                                    if not path.name.startswith('_') and '.before-' not in path.name)]
    pending = deque(roots)
    visited = set()
    protected = set()
    while pending:
        path = pending.popleft()
        if path in visited:
            continue
        visited.add(path)
        protected.add(path)
        protected.update(path.parents)
        if path.is_dir() or not path.resolve().is_relative_to(root):
            continue
        for value in references(path):
            target = local_target(path.parent, value, root)
            if target is not None:
                pending.append(target)

    omitted = set()
    vendor = root / 'assets' / 'vendor'
    candidates = sorted(root.rglob('_*'))
    if vendor.is_dir():
        candidates += sorted(path for path in vendor.iterdir()
                             if path.is_file() and path.suffix.lower() in {'.js', '.mjs', '.css'})
    for path in candidates:
        if path in protected or any(parent in omitted for parent in path.parents):
            continue
        omitted.add(path)
        # A leading slash anchors the filter to the transfer root. Escape rsync glob syntax.
        yield '/' + re.sub(r'([\\*?\[])', r'\\\1', path.relative_to(root).as_posix())


if __name__ == '__main__':
    for pattern in exclusions(Path(sys.argv[1]).resolve()):
        sys.stdout.buffer.write(pattern.encode() + b'\0')
