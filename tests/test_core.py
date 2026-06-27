"""Offline tests for mdextract — deterministic Markdown extraction, no network."""

import contextlib
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mdextract import (  # noqa: E402
    code_blocks, first_code, tables, raw_tables,
    headings, outline, lists, front_matter, links, images,
)


def test_code_blocks_and_lang_filter():
    md = (
        "Intro\n"
        "```python\n"
        "x = 1\n"
        "y = 2\n"
        "```\n"
        "between\n"
        "```js\n"
        "console.log(1)\n"
        "```\n"
    )
    blocks = code_blocks(md)
    assert len(blocks) == 2
    assert blocks[0].lang == "python"
    assert blocks[0].code == "x = 1\ny = 2"
    assert blocks[1].lang == "js"
    only_py = code_blocks(md, "PYTHON")          # filter is case-insensitive
    assert len(only_py) == 1 and only_py[0].code == "x = 1\ny = 2"
    assert first_code(md, "js") == "console.log(1)"
    assert first_code("no code here") is None


def test_tilde_fence():
    md = "~~~ruby\nputs 1\n~~~\n"
    blocks = code_blocks(md)
    assert len(blocks) == 1
    assert blocks[0].lang == "ruby"
    assert blocks[0].code == "puts 1"


def test_pipe_table_to_dicts():
    md = (
        "| Name | Age |\n"
        "| ---- | --: |\n"
        "| Bob  | 3   |\n"
        "| Sue  | 14  |\n"
    )
    assert tables(md) == [[{"Name": "Bob", "Age": "3"},
                           {"Name": "Sue", "Age": "14"}]]
    raw = raw_tables(md)
    assert raw[0]["header"] == ["Name", "Age"]
    assert raw[0]["rows"][0] == ["Bob", "3"]


def test_table_ragged_rows():
    md = (
        "| a | b | c |\n"
        "|---|---|---|\n"
        "| 1 | 2 |\n"
        "| 4 | 5 | 6 | 7 |\n"
    )
    rows = tables(md)[0]
    assert rows[0] == {"a": "1", "b": "2", "c": ""}    # missing cell -> ""
    assert rows[1] == {"a": "4", "b": "5", "c": "6"}   # extra cell dropped


def test_headings_levels_and_fence_ignored():
    md = (
        "# Title\n"
        "## Section\n"
        "```\n"
        "# not a heading\n"
        "```\n"
        "### Sub\n"
    )
    hs = headings(md)
    assert [(h["level"], h["text"]) for h in hs] == [
        (1, "Title"), (2, "Section"), (3, "Sub")]
    assert hs[0]["line"] == 1


def test_outline_nesting():
    md = "# A\n## B\n## C\n### D\n# E\n"
    tree = outline(md)
    assert [n["text"] for n in tree] == ["A", "E"]
    assert [c["text"] for c in tree[0]["children"]] == ["B", "C"]
    assert [d["text"] for d in tree[0]["children"][1]["children"]] == ["D"]


def test_lists_grouping():
    md = (
        "Intro\n"
        "- one\n"
        "- two\n"
        "* three\n"
        "\n"
        "1. first\n"
        "2. second\n"
        "done\n"
    )
    assert lists(md) == [["one", "two", "three"], ["first", "second"]]


def test_front_matter():
    md = (
        "---\n"
        "title: Hello World\n"
        "tags: \"a, b\"\n"
        "draft: true\n"
        "---\n"
        "\n"
        "# Body\n"
        "Text.\n"
    )
    meta, body = front_matter(md)
    assert meta == {"title": "Hello World", "tags": "a, b", "draft": "true"}
    assert body == "# Body\nText.\n"
    assert front_matter("# no front matter") == ({}, "# no front matter")
    unclosed = "---\nkey: v\n# H\n"
    assert front_matter(unclosed) == ({}, unclosed)   # no closing --- -> ignored


def test_links_and_images():
    md = (
        "See [the docs](https://ex.com/docs) and [home](/).\n"
        "![logo](img/logo.png) here.\n"
        "A titled [link](https://ex.com \"Title\") too.\n"
    )
    ls = links(md)
    assert {"text": "the docs", "url": "https://ex.com/docs"} in ls
    assert {"text": "home", "url": "/"} in ls
    assert {"text": "link", "url": "https://ex.com"} in ls    # title stripped
    assert all(lk["url"] != "img/logo.png" for lk in ls)      # image isn't a link
    assert images(md) == [{"alt": "logo", "url": "img/logo.png"}]


def test_fenced_content_not_misparsed():
    md = (
        "```md\n"
        "# Fake heading\n"
        "| a | b |\n"
        "| - | - |\n"
        "| 1 | 2 |\n"
        "[fake](http://no) and ![x](y.png)\n"
        "- fake item\n"
        "```\n"
        "# Real heading\n"
    )
    assert [h["text"] for h in headings(md)] == ["Real heading"]
    assert tables(md) == []
    assert links(md) == []
    assert images(md) == []
    assert lists(md) == []
    cb = code_blocks(md)
    assert len(cb) == 1 and cb[0].lang == "md"
    assert "# Fake heading" in cb[0].code and "| a | b |" in cb[0].code


def test_cli_code_from_stdin():
    from mdextract.cli import main
    md = "```py\nprint(1)\n```\n"
    out = io.StringIO()
    saved = sys.stdin
    sys.stdin = io.StringIO(md)
    try:
        with contextlib.redirect_stdout(out):
            rc = main([])
    finally:
        sys.stdin = saved
    assert rc == 0
    assert "print(1)" in out.getvalue()


if __name__ == "__main__":
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for fn in fns:
        fn()
        print("ok", fn.__name__)
    print("\n%d passed" % len(fns))
