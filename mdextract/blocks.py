"""Fenced code blocks — the headline thing you want out of LLM Markdown.

A fence is a run of at least three backticks (```) or tildes (~~~); the *info
string* on the opening line names the language, and the block closes on the
first line that is the **same** fence character, at least as long. Everything
in between is returned verbatim.

The fence scanner here is also the single source of truth for "which lines live
inside a code block", which :mod:`mdextract.tables`, :mod:`mdextract.structure`
and :mod:`mdextract.links` all consult so they never mis-parse fenced content.
"""

from __future__ import annotations

import re
from collections import namedtuple

CodeBlock = namedtuple("CodeBlock", ["lang", "code"])

# an opening fence: optional indent, >=3 of one fence char, then an info string
_FENCE_RE = re.compile(r"^(\s*)(`{3,}|~{3,})(.*)$")
# a closing fence: only fence chars (plus surrounding space) on the line
_CLOSE_RE = re.compile(r"^\s*(`{3,}|~{3,})\s*$")


def _scan_fences(md: str):
    """Yield ``(lang, code, start, end)`` for every fenced block in ``md``.

    ``start`` / ``end`` are the line indices of the opening and closing fence;
    ``end`` is ``len(lines)`` when the block is never closed (truncated output).
    The close must use the same fence char and be at least as long as the open.
    """
    lines = md.split("\n")
    i, n = 0, len(lines)
    while i < n:
        m = _FENCE_RE.match(lines[i])
        if not m:
            i += 1
            continue
        fence, info = m.group(2), m.group(3)
        ch = fence[0]
        if ch == "`" and "`" in info:  # a backtick info string can't hold a backtick
            i += 1
            continue
        parts = info.split()
        lang = parts[0] if parts else ""
        start = i
        i += 1
        body = []
        while i < n:
            c = _CLOSE_RE.match(lines[i])
            if c and c.group(1)[0] == ch and len(c.group(1)) >= len(fence):
                break
            body.append(lines[i])
            i += 1
        yield lang, "\n".join(body), start, i
        i += 1  # step past the closing fence (a no-op once past EOF)


def _fenced_lines(md: str) -> set:
    """Return the set of line indices that fall inside (or delimit) any fence.

    Shared with the other extractors so Markdown that is really *inside* a code
    block is never read as a heading, table, list, or link.
    """
    marked = set()
    for _lang, _code, start, end in _scan_fences(md):
        marked.update(range(start, end + 1))
    return marked


def code_blocks(md: str, lang: str | None = None) -> list[CodeBlock]:
    """Return every fenced code block, optionally filtered by ``lang``.

    The language match is case-insensitive; inner text is preserved verbatim.
    """
    want = lang.lower() if lang is not None else None
    out = []
    for blang, code, _start, _end in _scan_fences(md):
        if want is not None and blang.lower() != want:
            continue
        out.append(CodeBlock(blang, code))
    return out


def first_code(md: str, lang: str | None = None) -> str | None:
    """Return the code of the first matching block, or ``None`` if there is none."""
    blocks = code_blocks(md, lang)
    return blocks[0].code if blocks else None
