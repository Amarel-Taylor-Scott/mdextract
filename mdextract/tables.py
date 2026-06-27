"""GFM pipe tables → rows of dicts, without a Markdown library.

A table is a header row, a delimiter row (``| --- | :--: |``), then data rows::

    | Name | Age |
    | ---- | --: |
    | Bob  | 3   |

:func:`tables` keys each data row by the header cells; :func:`raw_tables` hands
back the unkeyed header/rows if you'd rather shape them yourself. Pipes inside a
fenced code block are ignored.
"""

from __future__ import annotations

import re

from .blocks import _fenced_lines

# a delimiter cell is a run of dashes with optional leading/trailing colons
_SEP_CELL = re.compile(r"^\s*:?-+:?\s*$")
# split a row on pipes that are not backslash-escaped
_PIPE = re.compile(r"(?<!\\)\|")


def _split_row(line: str) -> list[str]:
    """Split one ``| a | b |`` row into stripped, unescaped cell strings."""
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):  # a real, not escaped, trailing pipe
        s = s[:-1]
    return [c.strip().replace("\\|", "|") for c in _PIPE.split(s)]


def _is_separator(line: str) -> bool:
    """True if ``line`` is a GFM delimiter row (every cell is dashes/colons)."""
    cells = _split_row(line)
    return bool(cells) and all(_SEP_CELL.match(c) for c in cells)


def raw_tables(md: str) -> list[dict]:
    """Return each table as ``{"header": [...], "rows": [[...], ...]}``."""
    fenced = _fenced_lines(md)
    lines = md.split("\n")
    out = []
    i, n = 0, len(lines)
    while i < n:
        # a table is a header row sitting directly above a delimiter row
        if (i in fenced or "|" not in lines[i] or i + 1 >= n
                or i + 1 in fenced or not _is_separator(lines[i + 1])):
            i += 1
            continue
        header = _split_row(lines[i])
        if len(_split_row(lines[i + 1])) != len(header):
            i += 1  # header and delimiter must agree on the column count
            continue
        i += 2
        rows = []
        while i < n and i not in fenced and lines[i].strip() and "|" in lines[i]:
            rows.append(_split_row(lines[i]))
            i += 1
        out.append({"header": header, "rows": rows})
    return out


def tables(md: str) -> list[list[dict]]:
    """Return each table as a list of dicts keyed by its header cells.

    Missing trailing cells become ``""``; cells beyond the header are dropped.
    """
    out = []
    for t in raw_tables(md):
        header = t["header"]
        out.append([
            {key: (row[j] if j < len(row) else "") for j, key in enumerate(header)}
            for row in t["rows"]
        ])
    return out
