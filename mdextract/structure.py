"""Document structure — headings, the heading outline, lists, and front matter.

Each of these scans line by line and skips anything inside a code fence, so a
``#`` or ``- `` that is really sample code is never read as real structure.
"""

from __future__ import annotations

import re

from .blocks import _fenced_lines

# ATX heading: up to 3 spaces of indent, 1-6 #, optional text, optional closing #
_ATX_RE = re.compile(r"^ {0,3}(#{1,6})(?:[ \t]+(.*?))?[ \t]*$")
_ATX_CLOSE = re.compile(r"\s+#+\s*$")
# a list item: bullet (-, *, +) or ordered (1. / 1)) followed by text
_BULLET_RE = re.compile(r"^\s*[-*+][ \t]+(.*\S)\s*$")
_ORDERED_RE = re.compile(r"^\s*\d+[.)][ \t]+(.*\S)\s*$")


def headings(md: str) -> list[dict]:
    """Return ATX headings as ``{"level", "text", "line"}`` (1-based lines)."""
    fenced = _fenced_lines(md)
    out = []
    for idx, line in enumerate(md.split("\n")):
        if idx in fenced:
            continue
        m = _ATX_RE.match(line)
        if not m:
            continue
        text = _ATX_CLOSE.sub("", (m.group(2) or "").strip()).strip()
        out.append({"level": len(m.group(1)), "text": text, "line": idx + 1})
    return out


def outline(md: str) -> list[dict]:
    """Nest :func:`headings` into a tree, each node gaining a ``children`` list."""
    roots = []
    stack = []  # ancestor nodes whose subtree is still open
    for h in headings(md):
        node = dict(h, children=[])
        while stack and stack[-1]["level"] >= node["level"]:
            stack.pop()
        (stack[-1]["children"] if stack else roots).append(node)
        stack.append(node)
    return roots


def _list_item(line: str) -> str | None:
    """Return the text of a bullet/ordered list item, or ``None``."""
    m = _BULLET_RE.match(line) or _ORDERED_RE.match(line)
    return m.group(1) if m else None


def lists(md: str) -> list[list[str]]:
    """Group consecutive list items into lists of their item texts."""
    fenced = _fenced_lines(md)
    groups = []
    current = []
    for idx, line in enumerate(md.split("\n")):
        item = None if idx in fenced else _list_item(line)
        if item is not None:
            current.append(item)
        elif current:  # any non-item line closes the current run
            groups.append(current)
            current = []
    if current:
        groups.append(current)
    return groups


def _unquote(v: str) -> str:
    """Strip one layer of matching single/double quotes."""
    if len(v) >= 2 and v[0] == v[-1] and v[0] in ("'", '"'):
        return v[1:-1]
    return v


def front_matter(md: str) -> tuple[dict, str]:
    """Split a leading ``---`` block into ``(metadata, body)``.

    Only simple ``key: value`` lines are read — values stay strings (quotes
    stripped), this is deliberately *not* full YAML. With no leading front
    matter (or an unterminated one), returns ``({}, md)`` unchanged.
    """
    lines = md.split("\n")
    if not lines or lines[0].strip() != "---":
        return {}, md
    end = next((j for j in range(1, len(lines))
                if lines[j].strip() in ("---", "...")), None)
    if end is None:
        return {}, md  # an opening --- with no close is not front matter
    meta = {}
    for line in lines[1:end]:
        s = line.strip()
        if not s or s.startswith("#") or ":" not in line:
            continue
        key, _, val = line.partition(":")
        meta[key.strip()] = _unquote(val.strip())
    body = "\n".join(lines[end + 1:]).lstrip("\n")
    return meta, body
