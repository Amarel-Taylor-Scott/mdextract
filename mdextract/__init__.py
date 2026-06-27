"""mdextract — pull structured pieces out of the Markdown an LLM emits.

Stdlib only, no Markdown library: code blocks (by language), GFM tables (as rows
of dicts), the heading outline, lists, links/images, and ``---`` front matter —
all deterministic, and all fence-aware so sample code is never mis-extracted.
"""

from .blocks import CodeBlock, code_blocks, first_code
from .tables import tables, raw_tables
from .structure import headings, outline, lists, front_matter
from .links import links, images

__all__ = [
    "CodeBlock", "code_blocks", "first_code",
    "tables", "raw_tables",
    "headings", "outline", "lists", "front_matter",
    "links", "images",
]
__version__ = "0.1.0"
