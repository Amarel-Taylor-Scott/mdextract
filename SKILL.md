---
name: mdextract
description: Pure-stdlib deterministic DocGraph Markdown extractor for fenced code blocks by language, GFM pipe tables as dicts, ATX heading hierarchies, front matter, lists, and inline links/images.
---

# mdextract

Deterministically extract structured **DocGraph** elements (fenced code blocks, GitHub Flavored Markdown pipe tables, nested ATX heading outlines, lists, inline links/images, and `---` front matter) from Markdown documents and LLM responses using pure Python standard library scanners that never misparse fenced code interiors.

## Python & CLI Quickstart

```python
from mdextract import code_blocks, front_matter, headings, links, outline, tables

meta, body = front_matter(markdown_text)
py_blocks = code_blocks(body, lang="python")
dict_tables = tables(body)
doc_tree = outline(body)
doc_links = links(body)
```

```bash
mdextract spec.md --tables
mdextract spec.md --headings
mdextract spec.md --code --lang python
mdextract spec.md --links
```

## CodeGraph + DocGraph -> org-brain-generator v0.8.0 Multi-Silo Pipeline

- `mdextract` powers deterministic **DocGraph** ingestion alongside **CodeGraph** indexers (`TaedriCodeGraph`, `codemap`, `hybrid-graph-mapper`) feeding `org-brain-generator` `v0.8.0` Multi-Silo Org Brain workspaces and bidirectional Markdown/Obsidian vault sync.
- Extracted heading trees, GFM specification tables, front-matter attributes, and cross-document links become provenance-anchored context signals scored across continuous `0-100%` (`0-100`) Analog Confidence, Signal Strength, and Contention scales.
- Multi-Silo Org Brain retrieval applies **`70%` (`70/100`) Default Usable Confidence** (`default_usable_confidence_0_100 = 70`), surfacing grounded signals at or above `70%` by default while retaining sub-`70%` draft or high-contention notes in the analog manifold with their exact `0-100` score instead of applying binary exclusions.

## Guardrails

- Keep runtime strictly zero-dependency Python standard library (`re`, `json`, `argparse`, `collections`).
- Always route new structural extractors through the shared single-pass fence scanner (`mdextract/blocks.py`) so fenced code examples are never mistaken for document headings, tables, or links.
