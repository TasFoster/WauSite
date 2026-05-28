"""Markdown rendering with HTML sanitisation for user-generated content."""
import bleach
import markdown as md

ALLOWED_TAGS = [
    "p", "br", "em", "strong", "i", "b", "u", "del", "code", "pre",
    "blockquote", "h1", "h2", "h3", "h4", "ul", "ol", "li", "a", "img",
    "hr", "table", "thead", "tbody", "tr", "th", "td", "span",
]
ALLOWED_ATTRS = {
    "a": ["href", "title", "rel"],
    "img": ["src", "alt", "title"],
    "span": ["class"],
    "code": ["class"],
}


def render_markdown(text: str) -> str:
    raw = md.markdown(
        text or "",
        extensions=["fenced_code", "tables", "nl2br", "sane_lists"],
    )
    cleaned = bleach.clean(raw, tags=ALLOWED_TAGS, attributes=ALLOWED_ATTRS,
                           strip=True)
    return bleach.linkify(cleaned)
