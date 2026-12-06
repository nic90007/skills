---
name: academic-pdf-translation
description: >-
  Faithfully translates academic book PDFs and scholarly monographs between any source and target languages (e.g., Japanese, English, German, French, Korean, Classical/Traditional Chinese <-> Simplified Chinese, English, Japanese, etc.)—including scanned pages, dense tables, lineage diagrams, blockquotes, and multi-hundred endnotes—and renders publication-grade A4 PDFs via HTML/CSS and headless Microsoft Edge. Supports multi-part incremental uploads merged into a seamless full edition.
---

# Multilingual Academic PDF Translation

Use this workflow when translating multi-page academic PDFs (scanned or text-based, vertical or horizontal layout) between any source and target languages and producing publication-grade A4 PDFs.

## Workflow

### 1. Determine Language Pair & Inspect Source Scope
1. Identify the **source language(s)** (including embedded Classical Chinese, Sanskrit/Pāli, Latin, or Romanized terms) and the **target language** requested by the user (if the user asks in Chinese without specifying a target, default to Simplified Chinese `zh-CN`; if in English without specifying, default to English `en`).
2. Read the uploaded PDF pages in batches using `read_file` (or verify the page range if continuing a prior upload).
3. Map out:
   - Chapter/section hierarchy, original page range (e.g., `pp. 447–536`), and any mid-sentence truncation at the end of an excerpt.
   - Structural elements: blockquotes, numbered lists, statistical/comparison tables, lineage/tree diagrams, and endnotes/footnotes.
   - If continuing a prior part, read the tail of the previous chapter HTML file to align the exact cut-off point and truncation marker.

### 2. Translate Faithfully into Modular HTML Fragments
Write each chapter (or large chapter section) as a self-contained HTML fragment (`ch<N>.html` or `ch<N>_part2.html`) inside the working directory (e.g., `<scratch>/<project_name>/`):
- **Fidelity**: Translate every paragraph, blockquote, table cell, diagram label, and endnote completely—never summarize, skip, or paraphrase away scholarly details.
- **Target-Language Academic Conventions**:
  - **CJK Targets (`zh-CN`, `zh-TW`, `ja`, `ko`)**:
    - Use `《》` (Chinese) or `『』` (Japanese) for book/journal titles; preserve reign/era years with Western year equivalents in parentheses where helpful; keep disciplinary terminology consistent across chapters.
    - Keep inline note markers as `<sup>（1）</sup>` (or `※1` for table/list notes).
  - **Latin/European Targets (`en`, `fr`, `de`, `es`, etc.)**:
    - Use italics (`<em>...</em>`) for book/journal titles and foreign terms, `"..."` for article titles and quotations, and standard superscript note markers (`<sup>1</sup>`).
    - Transliterate or retain original CJK/non-Latin terms/names in parentheses on first occurrence when helpful for scholarly precision (e.g., *Five Lamps* (*Wudeng huiyuan* 五燈會元)).
  - **Mixed-Script / Classical Quotations**: Preserve the original scholarly register—render Classical Chinese quotes either in faithful target-language translation or alongside brief original-script glosses where ambiguity would otherwise arise.
- **Truncation Marker (for multi-part uploads)**:
  - If an excerpt ends mid-chapter or mid-section, append `<p class="continued-note"><em>(...)</em></p>` in the target language so it can be cleanly stripped and merged when the next part arrives.
- **Semantic Markup**:
  - Wrap each chapter in `<section class="chapter" id="chN">`.
  - Use `<div class="lineage-box">` for lineage/genealogy diagrams, `<table class="data-table">` or `<table class="stat-table">` for tables, and `<div class="notes"><ol class="notes-list">` for endnotes.

### 3. Assemble, Style & Merge HTML
1. Set `<html lang="<bcp47>">` and apply the matching body class from [style-template.css](./references/style-template.css):
   - `class="lang-zh"` (Simplified/Traditional Chinese: SimSun / Microsoft YaHei / KaiTi, `text-indent: 2em`)
   - `class="lang-ja"` (Japanese: Yu Mincho / MS Mincho / Yu Gothic, `text-indent: 1em`)
   - `class="lang-ko"` (Korean: Batang / Malgun Gothic, `text-indent: 1em`)
   - `class="lang-latin"` (English / French / German / Spanish, etc.: Georgia / Times New Roman / Segoe UI, `text-indent: 0`, `hyphens: auto`)
2. When continuing a truncated chapter, strip the `.continued-note` marker and closing `</section>` from Part 1, concatenate Part 2, and save `ch<N>_full.html`.
3. Build both outputs when continuing an earlier upload:
   - **Standalone Part PDF** covering only the newly uploaded pages.
   - **Combined Full Edition PDF** merging all translated chapters seamlessly with a localized cover and table of contents.
4. Keep `ol.endnotes, ol.notes-list { padding-left: 2.8em; }` so 3-digit note numbers (`100.`–`999.`) never clip at the left margin.

### 4. Render PDF via Headless Edge
Run [render_pdf.py](./scripts/render_pdf.py):
```powershell
python <skill_dir>/scripts/render_pdf.py --html <input.html> --out <output.pdf> [--artifact-copy <artifact_dir/output.pdf>]
```
Headless Microsoft Edge (`msedge.exe --headless --disable-gpu --no-pdf-header-footer --print-to-pdf=...`) renders CJK and Latin fonts and CSS `@page` rules reliably with zero extra PDF dependencies.

### 5. Visual Verification & Delivery
1. Open the generated PDF with `read_file` and inspect cover/TOC alignment, table borders, lineage boxes, page breaks, and 3-digit endnote margins.
2. Copy final PDFs to the conversation artifact directory and reply with clickable `file:///` links using forward slashes.
