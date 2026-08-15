"""UNG node adapters for mdextract — pure, JSON-in/JSON-out wrappers.

Each function wraps a documented mdextract API with JSON-serializable inputs
and outputs only (dict/list/str/int/float/bool/None); namedtuples become
dicts. Single-output nodes return the output value directly; multi-output
nodes (front-matter) return a dict keyed by output name. No I/O, no network,
no filesystem access.
"""

from __future__ import annotations

from typing import Optional

from .blocks import code_blocks as _code_blocks, first_code as _first_code
from .links import images as _images, links as _links
from .structure import (
    front_matter as _front_matter,
    headings as _headings,
    lists as _lists,
    outline as _outline,
)
from .tables import raw_tables as _raw_tables, tables as _tables


def extract_code_blocks(md: str, lang: Optional[str] = None) -> list:
    """Return every fenced code block as {"lang", "code"}, optionally filtered."""
    return [{"lang": b.lang, "code": b.code} for b in _code_blocks(md, lang=lang)]


def extract_first_code(md: str, lang: Optional[str] = None) -> Optional[str]:
    """Return the first fenced code block's code (optionally by language)."""
    return _first_code(md, lang=lang)


def extract_tables(md: str) -> list:
    """Return every GFM pipe table as a list of {header: cell} row dicts."""
    return _tables(md)


def extract_raw_tables(md: str) -> list:
    """Return every GFM pipe table as {"header": [...], "rows": [[...], ...]}."""
    return _raw_tables(md)


def extract_headings(md: str) -> list:
    """Return every ATX heading as {"level", "text", "line"}."""
    return _headings(md)


def extract_outline(md: str) -> list:
    """Return the headings nested into a tree of {..., "children": [...]}."""
    return _outline(md)


def extract_lists(md: str) -> list:
    """Return each bullet/numbered list run as a list of item strings."""
    return _lists(md)


def extract_front_matter(md: str) -> dict:
    """Split leading --- front matter into {"meta": {...}, "body": "..."}."""
    meta, body = _front_matter(md)
    return {"meta": meta, "body": body}


def extract_links(md: str) -> list:
    """Return every inline [text](url) link as {"text", "url"}."""
    return _links(md)


def extract_images(md: str) -> list:
    """Return every inline ![alt](url) image as {"alt", "url"}."""
    return _images(md)


_TAGS = ["license.mit", "runtime.python", "dependency-free"]


def _node(fn, action, caps, summary, outputs, parameters=None):
    return {
        "fn": fn,
        "id": "amarel.mdextract." + action,
        "capabilities": caps,
        "summary": summary,
        "inputs": [
            {"name": "md", "type_id": "amarel.types.text",
             "description": "The Markdown document to extract from."},
        ],
        "outputs": outputs,
        "parameters": parameters or [],
        "effects": [],
        "determinism": "deterministic",
        "idempotency": "idempotent",
        "tags": _TAGS,
    }


_LANG_PARAM = [{"name": "lang", "value_type": "string", "default": None,
                "required": False}]

NODES = [
    _node(extract_code_blocks, "code-blocks", ["markdown.extract-code"],
          "Extract every fenced code block (``` or ~~~) from Markdown, "
          "optionally filtered by language.",
          [{"name": "blocks", "type_id": "amarel.types.records",
            "description": "Each block as {lang, code}."}],
          _LANG_PARAM),
    _node(extract_first_code, "first-code", ["markdown.extract-code"],
          "Extract the first fenced code block's code from Markdown, or null.",
          [{"name": "code", "type_id": "amarel.types.text",
            "description": "The first matching block's code, or null."}],
          _LANG_PARAM),
    _node(extract_tables, "tables", ["markdown.extract-tables"],
          "Extract every GFM pipe table as rows of {header: cell} dicts.",
          [{"name": "tables", "type_id": "amarel.types.json-value",
            "description": "One list of row dicts per table."}]),
    _node(extract_raw_tables, "raw-tables", ["markdown.extract-tables"],
          "Extract every GFM pipe table as raw {header, rows} lists.",
          [{"name": "tables", "type_id": "amarel.types.records",
            "description": "Each table as {header: [...], rows: [[...], ...]}."}]),
    _node(extract_headings, "headings", ["markdown.extract-structure"],
          "Extract every ATX heading with its level and 1-based line number.",
          [{"name": "headings", "type_id": "amarel.types.records",
            "description": "Each heading as {level, text, line}."}]),
    _node(extract_outline, "outline", ["markdown.extract-structure"],
          "Extract the heading outline as a nested tree of children.",
          [{"name": "outline", "type_id": "amarel.types.json-value",
            "description": "Headings nested into {level, text, line, children}."}]),
    _node(extract_lists, "lists", ["markdown.extract-structure"],
          "Extract each bullet or numbered list run as its item strings.",
          [{"name": "lists", "type_id": "amarel.types.json-value",
            "description": "One list of item strings per list run."}]),
    _node(extract_front_matter, "front-matter", ["markdown.extract-front-matter"],
          "Split a leading --- front-matter fence into a key/value dict and "
          "the remaining body.",
          [{"name": "meta", "type_id": "amarel.types.json-value",
            "description": "The front-matter keys (values stay strings)."},
           {"name": "body", "type_id": "amarel.types.text",
            "description": "The document after the front matter."}]),
    _node(extract_links, "links", ["markdown.extract-links"],
          "Extract every inline [text](url) link outside code fences.",
          [{"name": "links", "type_id": "amarel.types.records",
            "description": "Each link as {text, url}."}]),
    _node(extract_images, "images", ["markdown.extract-links"],
          "Extract every inline ![alt](url) image outside code fences.",
          [{"name": "images", "type_id": "amarel.types.records",
            "description": "Each image as {alt, url}."}]),
]
