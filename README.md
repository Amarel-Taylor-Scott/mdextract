# mdextract

> Pull the **structured pieces out of LLM Markdown** - code blocks (by language),
> GFM tables (as rows of dicts), the heading outline, lists, links/images, and
> `---` front matter - **deterministically, stdlib only.** No markdown library,
> no dependencies, no network.

```python
from mdextract import code_blocks, tables, headings, links, front_matter

md = open("reply.md").read()

code_blocks(md, lang="python")   # [CodeBlock(lang='python', code='...'), ...]
tables(md)                       # [[{'Name': 'Bob', 'Age': '3'}, ...]]
headings(md)                     # [{'level': 1, 'text': 'Title', 'line': 1}, ...]
links(md)                        # [{'text': 'docs', 'url': 'https://...'}]
meta, body = front_matter(md)    # ({'title': 'Hello'}, '# Body\n...')
```

LLMs love Markdown. The useful bits - the code they wrote, the table they built,
the outline of what they said - are buried in it. `mdextract` digs them out with
a handful of small, string-aware scanners. Crucially, anything inside a
` ``` ` fence is **never** mis-read as a heading, table, list, or link.

## The problem

You asked the model for an answer and got back prose wrapped around three code
blocks, a comparison table, and a bulleted list. You want the *data*, not a
rendered document - and you'd rather not pull in a CommonMark parser (and its
HTML model) to get it.

## API

```python
from mdextract import (
    code_blocks, first_code,      # fenced code
    tables, raw_tables,           # GFM pipe tables
    headings, outline, lists,     # document structure
    front_matter,                 # --- key: value --- header
    links, images,                # inline [t](u) / ![a](u)
)
```

### Code blocks

```python
code_blocks(md)                  # every block: [CodeBlock(lang, code), ...]
code_blocks(md, lang="python")   # only python blocks (case-insensitive)
first_code(md)                   # the first block's code, or None
first_code(md, lang="sql")       # first sql block's code, or None
```

`CodeBlock` is a `namedtuple(lang, code)`. Both ` ``` ` and `~~~` fences are
understood; a block closes on the matching fence character at the same-or-longer
length, and the inner text is returned exactly as written.

### Tables

```python
tables(md)
# [[{"Name": "Bob", "Age": "3"}, {"Name": "Sue", "Age": "14"}]]

raw_tables(md)
# [{"header": ["Name", "Age"], "rows": [["Bob", "3"], ["Sue", "14"]]}]
```

GFM pipe tables (header row, `| --- | :--: |` delimiter, data rows). Missing
trailing cells become `""`; cells past the header are dropped.

### Structure

```python
headings(md)   # [{"level": 1, "text": "Title", "line": 1}, ...]   (ATX # .. ######)
outline(md)    # the same headings nested into a tree of {..., "children": [...]}
lists(md)      # [["one", "two"], ["first", "second"]]  - runs of -/*/+ or 1. items
```

### Front matter

```python
meta, body = front_matter(md)
```

If the document opens with a `---` fence, the simple `key: value` lines inside
become a dict (values stay strings, surrounding quotes stripped - *not* full
YAML) and `body` is everything after. No front matter → `({}, md)`.

### Links & images

```python
links(md)    # [{"text": "the docs", "url": "https://ex.com/docs"}]
images(md)   # [{"alt": "logo", "url": "img/logo.png"}]
```

Inline `[text](url)` and `![alt](url)`; an optional `"title"` after the URL is
dropped, and images are never returned as links.

## CLI

```bash
mdextract reply.md --code --lang python   # python blocks, blank-line separated
cat reply.md | mdextract --code           # all code blocks (also the default)
mdextract reply.md --tables               # GFM tables as JSON
mdextract reply.md --headings             # the outline, indented by level
mdextract reply.md --links                # one "text -> url" per line
mdextract reply.md --front-matter         # parsed front matter as JSON
```

Reads a file argument or stdin. The mode flags are mutually exclusive; with no
flag it prints the code blocks.

## How it works

A single fence scanner walks the document once and records which lines live
inside a code block. Every other extractor - headings, tables, lists, links -
consults that record and skips fenced lines, so example Markdown a model put
*inside* a code block is returned as code, never mistaken for real structure.
The rest is a few focused regexes over the remaining lines. All deterministic,
all `re` and string ops - no parser, no AST, no network.

## Layout

```
mdextract/
  blocks.py     fenced code blocks (+ the shared fence scanner)
  tables.py     GFM pipe tables → rows of dicts
  structure.py  headings / outline / lists / front matter
  links.py      inline links & images
  cli.py        the `mdextract` command
```

MIT. Stdlib only - no dependencies, no network, no API keys.

See [ATTRIBUTION_AND_PRIOR_ART.md](ATTRIBUTION_AND_PRIOR_ART.md) for Markdown, CommonMark, and GFM prior-art references and clean-room implementation notes.

## Multi-Silo Analog 0-100 Org Brain Pipeline & Ecosystem

`mdextract` provides the deterministic **DocGraph** extraction layer in the **CodeGraph + DocGraph -> `org-brain-generator` `v0.8.0` Multi-Silo Org Brain pipeline**, turning Markdown headings, GFM tables, fenced code blocks, front matter, and links into structured signals scored across continuous `0-100%` (`0-100`) Analog Confidence, Signal Strength, and Contention levels with **`70%` (`70/100`) Default Usable Confidence** (retaining sub-`70%` draft signals in the manifold with their exact `0-100` score).

- [org-brain-generator](https://github.com/Amarel-Taylor-Scott/org-brain-generator) - MIT pure-stdlib `v0.8.0` Multi-Silo Analog `0-100` Epistemic Org Brain generator (`37+` CLI subcommands, Obsidian vault sync, STDIO + HTTP `/mcp/v1` MCP server).
- [Interactive Playgrounds](https://amarel-taylor-scott.github.io/playgrounds/) - Browser-based continuous `0-100%` Analog Confidence, Signal Strength, and Contention playgrounds.
- [0-100 Analog Confidence & Contention Grader](https://teleionlabs.com/grader) - Calibrate organizational context signals across continuous `0-100` epistemic levels (`70%` Default Usable Confidence).
- [Teleion Labs](https://teleionlabs.com/): Your Org Brain is a combined graph and vector database that supercharges your bots and agents. [One price.](https://teleionlabs.com/pricing) $49 a month. Customer support. 30-day refund, no questions asked. That's it.
