"""Step: convert a Quera problem page HTML into the project's README.md format.

Reference output: p3537/README.md

The problem statement lives inside an element with aria-hidden="true" that
contains the time and memory limit list. The title is the page <h1>.
The HTML is converted to markdown verbatim: paragraphs, headings, lists,
code blocks, images, inline/display math (\\(..\\) -> $..$, \\[..\\] -> $$..$$),
tables and links.
"""
from __future__ import annotations

import re
from html.parser import HTMLParser

_DISPLAY_MATH_RE = re.compile(r"\$\$.*?\$\$", re.S)

VOID_TAGS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
}
SKIP_TAGS = {"script", "style", "noscript", "template"}
HEADING_TAGS = {"h1", "h2", "h3", "h4", "h5", "h6"}
BLOCK_CONTAINERS = {
    "div", "section", "article", "main", "header", "footer", "aside",
    "figure", "figcaption", "details", "summary", "center", "body", "html",
}
AUTO_CLOSE = {
    "li": {"li"},
    "p": {"p"},
    "tr": {"tr"},
    "td": {"td", "th"},
    "th": {"td", "th"},
    "option": {"option"},
}

LIMIT_TIME = "محدودیت زمان"
LIMIT_MEMORY = "محدودیت حافظه"
SAMPLE_HEADING_PREFIXES = ("ورودی نمونه", "خروجی نمونه")


class Node:
    __slots__ = ("tag", "attrs", "children")

    def __init__(self, tag: str, attrs: dict[str, str] | None = None):
        self.tag = tag
        self.attrs = attrs or {}
        self.children: list[Node | str] = []

    def text(self) -> str:
        parts: list[str] = []
        for child in self.children:
            parts.append(child if isinstance(child, str) else child.text())
        return "".join(parts)

    def iter(self):
        yield self
        for child in self.children:
            if isinstance(child, Node):
                yield from child.iter()


class _TreeBuilder(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.root = Node("#root")
        self.stack: list[Node] = [self.root]

    def handle_starttag(self, tag, attrs):
        tag = tag.lower()
        attrs_dict = {k.lower(): (v or "") for k, v in attrs}
        closes = AUTO_CLOSE.get(tag)
        if closes and len(self.stack) > 1 and self.stack[-1].tag in closes:
            self.stack.pop()
        node = Node(tag, attrs_dict)
        self.stack[-1].children.append(node)
        if tag not in VOID_TAGS:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        tag = tag.lower()
        node = Node(tag, {k.lower(): (v or "") for k, v in attrs})
        self.stack[-1].children.append(node)

    def handle_endtag(self, tag):
        tag = tag.lower()
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        self.stack[-1].children.append(data)


def parse_html(html: str) -> Node:
    builder = _TreeBuilder()
    builder.feed(html)
    builder.close()
    return builder.root


def convert_math(text: str) -> str:
    """Convert Quera's \\(..\\) / \\[..\\] math delimiters to $..$ / $$..$$."""
    return (
        text.replace("\\(", "$")
        .replace("\\)", "$")
        .replace("\\[", "$$")
        .replace("\\]", "$$")
    )


def extract_title(root: Node) -> str:
    for node in root.iter():
        if node.tag == "h1":
            text = node.text().strip().strip("\u200e\u200f").strip()
            if text:
                return text
    for node in root.iter():
        if node.tag == "title":
            text = node.text().strip()
            for sep in ("‏|", "|", "｜"):
                if sep in text:
                    text = text.split(sep, 1)[0]
                    break
            text = text.strip().strip("\u200e\u200f").strip()
            if text:
                return text
    raise ValueError("Could not find the problem title (<h1> or <title>)")


def find_statement(root: Node) -> Node:
    """Find the aria-hidden block that holds the problem statement."""
    best: Node | None = None
    best_len = -1

    def consider(node: Node) -> None:
        nonlocal best, best_len
        text = node.text()
        if LIMIT_TIME in text and LIMIT_MEMORY in text:
            if best is None or len(text) < best_len:
                best = node
                best_len = len(text)

    for node in root.iter():
        if node.tag in SKIP_TAGS:
            continue
        if node.attrs.get("aria-hidden") == "true":
            consider(node)
    if best is None:
        for node in root.iter():
            if node.tag in SKIP_TAGS:
                continue
            consider(node)
    if best is None:
        raise ValueError(
            "Could not locate the problem statement block "
            "(no element contains both time and memory limits)"
        )
    return best


def _render_inline_code(text: str) -> str:
    fence = "`"
    while fence in text:
        fence += "`"
    pad = ""
    if text.startswith("`") or text.endswith("`") or text.startswith(" ") or text.endswith(" "):
        pad = " "
    return f"{fence}{pad}{text}{pad}{fence}"


def _render_img(node: Node) -> str:
    src = node.attrs.get("src", "")
    alt = node.attrs.get("alt", "")
    if not src:
        return ""
    return f"![{alt}]({src})"


def _render_inline(node: Node | str) -> str:
    if isinstance(node, str):
        return convert_math(node)
    tag = node.tag
    if tag in SKIP_TAGS:
        return ""
    if tag == "br":
        return "\n"
    if tag == "img":
        return _render_img(node)
    if tag == "code":
        return _render_inline_code(node.text())

    inner = "".join(_render_inline(child) for child in node.children)
    if tag in ("strong", "b"):
        return f"**{inner}**" if inner.strip() else inner
    if tag in ("em", "i"):
        return f"*{inner}*" if inner.strip() else inner
    if tag in ("del", "s", "strike"):
        return f"~~{inner}~~" if inner.strip() else inner
    if tag == "a":
        href = node.attrs.get("href", "")
        if href and inner.strip():
            return f"[{inner}]({href})"
        return inner
    return inner


def _render_inline_children(node: Node) -> str:
    return "".join(_render_inline(child) for child in node.children)


def _render_heading(node: Node) -> str:
    text = _render_inline_children(node).strip()
    level = int(node.tag[1])
    if level == 2 and text.startswith(SAMPLE_HEADING_PREFIXES):
        level = 3
    return "#" * min(level, 6) + " " + text


def _render_pre(node: Node) -> str:
    text = node.text()
    body = text if text.endswith("\n") else text + "\n"
    fence = "```"
    while fence in body:
        fence += "`"
    return f"{fence}\n{body}{fence}"


def _render_list(node: Node, ordered: bool = False, depth: int = 0) -> str:
    lines: list[str] = []
    index = 1
    for child in node.children:
        if not isinstance(child, Node) or child.tag != "li":
            continue
        inline_parts: list[str] = []
        nested: list[str] = []
        for item in child.children:
            if isinstance(item, Node) and item.tag in ("ul", "ol"):
                nested.append(_render_list(item, ordered=(item.tag == "ol"), depth=depth + 1))
            elif isinstance(item, Node) and item.tag in BLOCK_CONTAINERS:
                blocks = _render_blocks(item)
                if blocks:
                    inline_parts.append(" ".join(blocks))
            else:
                inline_parts.append(_render_inline(item))
        text = "".join(inline_parts).strip()
        marker = f"{index}. " if ordered else "- "
        indent = "  " * depth
        lines.append(f"{indent}{marker}{text}".rstrip())
        lines.extend(line for line in nested if line)
        index += 1
    return "\n".join(lines)


def _table_rows(node: Node):
    for child in node.children:
        if not isinstance(child, Node):
            continue
        if child.tag == "tr":
            yield child
        elif child.tag in ("thead", "tbody", "tfoot"):
            yield from _table_rows(child)


def _render_table(node: Node) -> str:
    rows: list[list[str]] = []
    for tr in _table_rows(node):
        cells = []
        for cell in tr.children:
            if isinstance(cell, Node) and cell.tag in ("td", "th"):
                text = _render_inline_children(cell).strip()
                text = text.replace("|", "\\|").replace("\n", " ")
                cells.append(text)
        if cells:
            rows.append(cells)
    if not rows:
        return ""
    width = max(len(row) for row in rows)
    rows = [row + [""] * (width - len(row)) for row in rows]
    header = "| " + " | ".join(rows[0]) + " |"
    separator = "| " + " | ".join(["---"] * width) + " |"
    body = ["| " + " | ".join(row) + " |" for row in rows[1:]]
    return "\n".join([header, separator] + body)


def _split_display_math(text: str) -> list[str]:
    """Split text so each $$...$$ display formula becomes its own block."""
    blocks: list[str] = []
    pos = 0
    for match in _DISPLAY_MATH_RE.finditer(text):
        before = text[pos:match.start()].strip()
        if before:
            blocks.append(before)
        blocks.append(match.group(0).strip())
        pos = match.end()
    rest = text[pos:].strip()
    if rest:
        blocks.append(rest)
    return blocks


def _render_block(node: Node) -> str:
    tag = node.tag
    if tag in SKIP_TAGS:
        return ""
    if tag == "hr":
        return "---"
    if tag in HEADING_TAGS:
        return _render_heading(node)
    if tag in ("ul", "ol"):
        return _render_list(node, ordered=(tag == "ol"))
    if tag == "pre":
        return _render_pre(node)
    if tag == "table":
        return _render_table(node)
    if tag == "blockquote":
        inner = "\n\n".join(_render_blocks(node))
        if not inner:
            return ""
        return "\n".join("> " + line if line else ">" for line in inner.split("\n"))
    if tag == "p":
        text = _render_inline_children(node).strip()
        return "\n\n".join(_split_display_math(text)) if text else ""
    if tag in BLOCK_CONTAINERS:
        blocks = _render_blocks(node)
        if blocks:
            return "\n\n".join(blocks)
        return _render_inline_children(node).strip()
    return _render_inline(node).strip()


def _render_blocks(node: Node) -> list[str]:
    blocks: list[str] = []
    for child in node.children:
        if isinstance(child, str):
            text = convert_math(child).strip()
            if text:
                blocks.append(text)
            continue
        rendered = _render_block(child)
        if rendered:
            blocks.append(rendered)
    return blocks


def statement_to_markdown(statement: Node) -> str:
    return "\n\n".join(_render_blocks(statement)).strip()


def html_to_readme(html: str, number: int, url: str) -> str:
    """Convert the Quera problem page HTML into the README.md content."""
    root = parse_html(html)
    title = extract_title(root)
    statement = find_statement(root)
    body = statement_to_markdown(statement)
    return f"# {title}\n\nمنبع: {url}\n\n{body}\n"
