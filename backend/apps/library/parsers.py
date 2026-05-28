"""Book file parsing: metadata extraction + HTML conversion for the reader.

EPUB and PDF are rendered client-side (epub.js / pdf.js) from the raw file,
so for those we only extract metadata. FB2 and TXT are converted to sanitised
HTML on the server and cached on the BookFile.
"""
import html
import re

import bleach
from lxml import etree

FB2_NS = {
    "fb": "http://www.gribuser.ru/xml/fictionbook/2.0",
    "l": "http://www.w3.org/1999/xlink",
}

ALLOWED_TAGS = [
    "p", "br", "em", "strong", "i", "b", "u", "h1", "h2", "h3", "h4",
    "blockquote", "cite", "section", "div", "span", "sub", "sup",
    "ul", "ol", "li", "hr", "a", "img",
]
ALLOWED_ATTRS = {"a": ["href"], "img": ["src", "alt"], "span": ["class"],
                 "div": ["class"], "section": ["id"]}


def detect_format(filename: str) -> str | None:
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    return ext if ext in {"epub", "fb2", "pdf", "txt"} else None


def sanitize(html_str: str) -> str:
    return bleach.clean(html_str, tags=ALLOWED_TAGS, attributes=ALLOWED_ATTRS,
                        strip=True)


# --------------------------------------------------------------------------- #
# EPUB
# --------------------------------------------------------------------------- #
def parse_epub(path: str) -> dict:
    from ebooklib import epub

    book = epub.read_epub(path)
    meta = {"title": "", "authors": [], "description": "", "language": "",
            "cover_bytes": None}

    titles = book.get_metadata("DC", "title")
    if titles:
        meta["title"] = titles[0][0]
    creators = book.get_metadata("DC", "creator")
    meta["authors"] = [c[0] for c in creators if c[0]]
    desc = book.get_metadata("DC", "description")
    if desc:
        meta["description"] = sanitize(desc[0][0])
    langs = book.get_metadata("DC", "language")
    if langs:
        meta["language"] = langs[0][0][:10]

    try:
        for item in book.get_items():
            name = (item.get_name() or "").lower()
            if "cover" in name and item.get_type() == 1:  # ITEM_IMAGE
                meta["cover_bytes"] = item.get_content()
                break
    except Exception:
        pass
    return meta


# --------------------------------------------------------------------------- #
# FB2
# --------------------------------------------------------------------------- #
def _fb2_node_to_html(node) -> str:
    tag = etree.QName(node).localname
    inner = "".join(_fb2_node_to_html(c) for c in node)
    text = html.escape(node.text or "")
    tail = html.escape(node.tail or "")
    mapping = {
        "p": f"<p>{text}{inner}</p>",
        "emphasis": f"<em>{text}{inner}</em>",
        "strong": f"<strong>{text}{inner}</strong>",
        "title": f"<h2>{text}{inner}</h2>",
        "subtitle": f"<h3>{text}{inner}</h3>",
        "epigraph": f"<blockquote>{text}{inner}</blockquote>",
        "cite": f"<blockquote>{text}{inner}</blockquote>",
        "stanza": f"<div class='stanza'>{text}{inner}</div>",
        "v": f"<div>{text}{inner}</div>",
        "empty-line": "<br/>",
    }
    return mapping.get(tag, f"{text}{inner}") + tail


def parse_fb2(path: str) -> dict:
    parser = etree.XMLParser(recover=True, huge_tree=True)
    tree = etree.parse(path, parser)
    root = tree.getroot()

    def x(expr):
        return root.xpath(expr, namespaces=FB2_NS)

    meta = {"title": "", "authors": [], "description": "", "language": "",
            "cover_bytes": None, "html": ""}

    title = x("//fb:title-info/fb:book-title/text()")
    if title:
        meta["title"] = title[0].strip()
    for author in x("//fb:title-info/fb:author"):
        first = author.xpath("fb:first-name/text()", namespaces=FB2_NS)
        last = author.xpath("fb:last-name/text()", namespaces=FB2_NS)
        name = " ".join(p[0].strip() for p in (first, last) if p)
        if name:
            meta["authors"].append(name)
    lang = x("//fb:title-info/fb:lang/text()")
    if lang:
        meta["language"] = lang[0].strip()[:10]
    annotation = x("//fb:title-info/fb:annotation")
    if annotation:
        meta["description"] = sanitize(
            "".join(_fb2_node_to_html(c) for c in annotation[0])
        )

    bodies = x("//fb:body")
    parts = []
    for body in bodies:
        for child in body:
            parts.append(_fb2_node_to_html(child))
    meta["html"] = sanitize("".join(parts)) or "<p>(пустой документ)</p>"
    return meta


# --------------------------------------------------------------------------- #
# TXT
# --------------------------------------------------------------------------- #
def parse_txt(path: str) -> dict:
    with open(path, "rb") as fh:
        raw = fh.read()
    for enc in ("utf-8", "cp1251", "latin-1"):
        try:
            text = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    else:
        text = raw.decode("utf-8", errors="replace")

    paragraphs = re.split(r"\n\s*\n", text.strip())
    body = "".join(f"<p>{html.escape(p.strip())}</p>"
                   for p in paragraphs if p.strip())
    return {"title": "", "authors": [], "description": "", "language": "",
            "cover_bytes": None, "html": body or "<p></p>"}


def parse_book_file(path: str, fmt: str) -> dict:
    if fmt == "epub":
        return parse_epub(path)
    if fmt == "fb2":
        return parse_fb2(path)
    if fmt == "txt":
        return parse_txt(path)
    # PDF: rendered client-side; no server-side metadata extraction here.
    return {"title": "", "authors": [], "description": "", "language": "",
            "cover_bytes": None}
