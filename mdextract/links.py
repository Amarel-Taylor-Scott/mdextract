"""Inline links and images, pulled straight out of the prose.

Matches ``[text](url)`` and ``![alt](url)`` (an optional ``"title"`` after the
URL is dropped, as are ``<...>`` angle brackets). Anything inside a code fence
is ignored.
"""

from __future__ import annotations

import re

from .blocks import _fenced_lines

# [text](url) but NOT an image — the (?<!!) rejects the ![..](..) form
_LINK_RE = re.compile(r"(?<!!)\[([^\]\n]*)\]\(([^)\n]*)\)")
_IMAGE_RE = re.compile(r"!\[([^\]\n]*)\]\(([^)\n]*)\)")
# a trailing  "title"  or  'title'  sitting after the URL
_TITLE_RE = re.compile(r"""\s+["'].*["']$""")


def _without_fences(md: str) -> str:
    """Return ``md`` with every fenced-code line removed."""
    fenced = _fenced_lines(md)
    return "\n".join(ln for i, ln in enumerate(md.split("\n")) if i not in fenced)


def _clean_url(raw: str) -> str:
    """Drop a link title and angle brackets: ``<url> "title"`` → ``url``."""
    raw = _TITLE_RE.sub("", raw.strip()).strip()
    if raw.startswith("<") and raw.endswith(">"):
        raw = raw[1:-1]
    return raw


def links(md: str) -> list[dict]:
    """Return inline links as ``{"text", "url"}`` (images excluded)."""
    text = _without_fences(md)
    return [{"text": t, "url": _clean_url(u)} for t, u in _LINK_RE.findall(text)]


def images(md: str) -> list[dict]:
    """Return inline images as ``{"alt", "url"}``."""
    text = _without_fences(md)
    return [{"alt": a, "url": _clean_url(u)} for a, u in _IMAGE_RE.findall(text)]
