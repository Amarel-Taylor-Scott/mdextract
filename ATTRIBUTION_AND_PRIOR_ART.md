# Attribution and Prior Art

`mdextract` is a clean-room, zero-dependency Python standard-library implementation released under the [MIT License](LICENSE). No third-party Markdown parser or source code is copied or vendored.

## Foundational Specifications and Prior Art

1. **Original Markdown Syntax:**
   John Gruber (with contributions from Aaron Swartz), *Markdown Syntax Specification*, Daring Fireball (2004).
2. **CommonMark Fenced Code Blocks & ATX Headings:**
   John MacFarlane and the CommonMark contributors, *CommonMark Specification* (backtick and tilde fenced code block opening/closing length rules and `#`..`######` ATX heading semantics).
3. **GitHub Flavored Markdown (GFM) Pipe Tables:**
   GitHub, *GitHub Flavored Markdown Spec* (pipe-delimited header, alignment delimiter row, and data-row table extension).
4. **Document Front-Matter Conventions:**
   Triple-dash (`---`) top-of-document metadata block convention popularized by Jekyll and static documentation engines, implemented here as a lightweight flat `key: value` string scanner.

## Clean-Room Implementation Scope

All single-pass fence-line bitmasking (`mdextract/blocks.py`), GFM pipe-table normalization (`mdextract/tables.py`), heading-tree and front-matter scanners (`mdextract/structure.py`), inline link/image extractors (`mdextract/links.py`), CLI entry points (`mdextract/cli.py`), and deterministic test suites (`tests/`) were written from scratch in pure Python standard library.
