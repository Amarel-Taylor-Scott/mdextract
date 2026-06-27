"""``mdextract`` CLI — pull pieces out of Markdown from the shell.

    mdextract reply.md --code --lang python   # just the python blocks
    cat reply.md | mdextract --tables          # GFM tables as JSON
    mdextract reply.md --headings              # the outline, indented
"""

from __future__ import annotations

import argparse
import json
import sys

from .blocks import code_blocks
from .tables import tables
from .structure import headings, front_matter
from .links import links


def main(argv=None) -> int:
    p = argparse.ArgumentParser(
        prog="mdextract",
        description="Extract code blocks, tables, headings, links & front "
                    "matter from LLM Markdown (stdlib only).",
    )
    p.add_argument("file", nargs="?", help="input file (default: stdin)")
    g = p.add_mutually_exclusive_group()
    g.add_argument("--code", action="store_true",
                   help="print fenced code blocks (the default), blank-line separated")
    g.add_argument("--tables", action="store_true",
                   help="print GFM tables as JSON")
    g.add_argument("--headings", action="store_true",
                   help="print the heading outline, indented by level")
    g.add_argument("--links", action="store_true",
                   help="print inline links as 'text -> url'")
    g.add_argument("--front-matter", action="store_true",
                   help="print parsed --- front matter as JSON")
    p.add_argument("--lang", help="with --code, keep only blocks in this language")
    a = p.parse_args(argv)

    try:
        text = open(a.file, encoding="utf-8").read() if a.file else sys.stdin.read()
        if a.tables:
            print(json.dumps(tables(text), ensure_ascii=False, indent=2))
        elif a.headings:
            for h in headings(text):
                print("  " * h["level"] + h["text"])
        elif a.links:
            for ln in links(text):
                print("%s -> %s" % (ln["text"], ln["url"]))
        elif a.front_matter:
            meta, _body = front_matter(text)
            print(json.dumps(meta, ensure_ascii=False, indent=2))
        else:  # --code, or no mode flag at all
            print("\n\n".join(b.code for b in code_blocks(text, a.lang)))
    except Exception as e:  # noqa: BLE001 — CLI boundary
        sys.stderr.write("mdextract: %s\n" % e)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
