"""Minimal HTML tree with source spans for reveal pages and their notes."""

from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path

HEADINGS = frozenset(f'h{i}' for i in range(1, 7))
VOID = frozenset('area base br col embed hr img input link meta param source track wbr'.split())
NON_CONTENT = frozenset({'script', 'style', 'template'})


@dataclass
class Element:
    tag: str
    attrs: dict
    start: int
    open_end: int
    close_start: int
    end: int
    parent: 'Element | None' = field(default=None, repr=False, compare=False)
    children: list = field(default_factory=list, repr=False, compare=False)
    closed: bool = False

    @property
    def classes(self):
        return (self.attrs.get('class') or '').split()

    def elements(self):
        return (child for child in self.children if isinstance(child, Element))

    def walk(self, skip=lambda _: False):
        for child in self.elements():
            if not skip(child):
                yield child
                yield from child.walk(skip)

    def text(self, skip=lambda _: False):
        return ''.join(
            child.text(skip) if isinstance(child, Element) else child
            for child in self.children
            if not isinstance(child, Element) or not skip(child)
        )


class SourceHTML(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.source = source
        self.lines = [0]
        self.lines.extend(i + 1 for i, c in enumerate(source) if c == '\n')
        self.root = Element('', {}, 0, 0, len(source), len(source))
        self.stack = [self.root]
        self.feed(source)
        self.close()

    def source_offset(self):
        line, column = self.getpos()
        return self.lines[line - 1] + column

    def push(self, tag, attrs, leaf):
        start = self.source_offset()
        end = start + len(self.get_starttag_text())
        parent = self.stack[-1]
        node = Element(tag, dict(attrs), start, end, end, end, parent=parent, closed=leaf)
        parent.children.append(node)
        if not leaf:
            self.stack.append(node)

    def handle_starttag(self, tag, attrs):
        # HTML permits omitted closing tags in lists and tables.
        scopes = {
            'li': ({'li'}, {'ul', 'ol', 'menu'}),
            'dt': ({'dt', 'dd'}, {'dl'}),
            'dd': ({'dt', 'dd'}, {'dl'}),
            'tr': ({'tr'}, {'table', 'thead', 'tbody', 'tfoot'}),
            'td': ({'td', 'th'}, {'tr', 'table'}),
            'th': ({'td', 'th'}, {'tr', 'table'}),
        }
        if tag in scopes:
            peers, bounds = scopes[tag]
            for index in range(len(self.stack) - 1, 0, -1):
                if self.stack[index].tag in peers:
                    self.finish(index, self.source_offset(), self.source_offset(), explicit=False)
                    break
                if self.stack[index].tag in bounds:
                    break
        self.push(tag, attrs, tag in VOID)

    def handle_startendtag(self, tag, attrs):
        self.push(tag, attrs, True)

    def finish(self, index, start, end, *, explicit=True):
        for child in self.stack[index:]:
            child.close_start = child.end = start
        self.stack[index].end = end
        self.stack[index].closed = explicit
        del self.stack[index:]

    def handle_endtag(self, tag):
        for index in range(len(self.stack) - 1, 0, -1):
            if self.stack[index].tag == tag:
                start = self.source_offset()
                self.finish(index, start, self.source.index('>', start) + 1)
                break

    def handle_data(self, data):
        self.stack[-1].children.append(data)


def deck_index(path):
    path = Path(path)
    return path / 'index.html' if path.is_dir() else path


def add_deck_argument(parser, *, legacy_flag=False):
    parser.add_argument('deck', nargs='?' if legacy_flag else None,
                        type=deck_index, help='deck 目录或 index.html')
    if legacy_flag:
        parser.add_argument('--deck', dest='deck_flag', type=deck_index, help='旧式输入写法')


def require_deck(parser, args):
    if bool(args.deck) == bool(args.deck_flag):
        parser.error('请通过位置参数或 --deck 指定一个 deck')
    return args.deck or args.deck_flag


def read_source(path):
    # newline='' preserves CRLF in sections, notes and the surrounding document.
    with open(path, encoding='utf-8', newline='') as file:
        return file.read()


def is_notes(node):
    return node.tag == 'aside' and 'notes' in node.classes


def skip_body(node):
    return is_notes(node) or node.tag in NON_CONTENT


def section_children(node):
    return [child for child in node.elements() if child.tag == 'section']


def slides_root(tree):
    return next((n for n in tree.root.walk(skip_body) if 'slides' in n.classes), None)


def page_sections(tree):
    container = slides_root(tree)
    if container is None:
        container = next((n for n in tree.root.walk(skip_body) if n.tag == 'body'), tree.root)
    for section in section_children(container):
        yield from section_children(section) or [section]


def note_elements(section):
    return [node for node in section.walk(
        lambda node: node.tag == 'section' or node.tag in NON_CONTENT
    ) if is_notes(node)]


def normalize(text):
    return ' '.join(text.split())


def page_title(section):
    head = next((node for node in section.walk(skip_body) if node.tag in HEADINGS), None)
    if head is None:
        return ''
    return normalize(head.text(lambda node: node.tag == 'svg' or skip_body(node)))


def fallback_key(section):
    kind = (section.attrs.get('data-template') or section.attrs.get('data-type')
            or next((c for c in section.classes if not c.startswith('pg-')), 'section'))
    return f'{kind}:{page_title(section) or "(无标题)"}'


def page_key(section):
    page_classes = [c for c in section.classes if c.startswith('pg-')]
    return section.attrs.get('id') or (page_classes[-1] if page_classes else fallback_key(section))
