---
name: academic-pdf-translation
description: >-
  Faithfully translates foreign-language (e.g., Japanese or English) academic book PDFs—including scanned pages, dense tables, lineage diagrams, blockquotes, and multi-hundred endnotes—into Simplified Chinese and renders publication-grade A4 PDFs via HTML/CSS and headless Microsoft Edge. Use when the user asks to translate an uploaded academic PDF into Chinese and generate a downloadable PDF, including multi-part incremental uploads that must be merged into a seamless full edition.
---

# Academic PDF Translation to Chinese PDF

Use this workflow when translating multi-page academic PDFs (including scanned vertical/horizontal Japanese monographs) into faithful Simplified Chinese and producing downloadable A4 PDFs.

## Workflow

### 1. Inspect Source Scope & Continuity
1. Read the uploaded PDF pages in batches using `read_file` (or verify page range if continuing a previous upload).
2. Identify:
   - Chapter/section hierarchy, original page range (e.g., `pp. 447–536`), and any truncation point at the end of an excerpt.
   - Structural elements: blockquotes, numbered lists, statistical/comparison tables, lineage/tree diagrams, and endnotes (`注`).
   - If continuing a prior part, read the tail of the previous chapter HTML file to check the exact cut-off sentence and truncation marker.

### 2. Translate Faithfully into Modular HTML Fragments
Write each chapter (or large chapter half) as a self-contained HTML fragment (`ch<N>.html` or `ch<N>_part2.html`) inside the working directory (e.g. `<scratch>/<project_name>/`):
- **Fidelity**: Translate every paragraph, quote, table cell, diagram label, and endnote completely—never summarize or omit.
- **Academic Conventions (Japanese → Simplified Chinese)**:
  - Render book/article titles in `《》`, preserve original reign/era years with Western year equivalents in parentheses where helpful, and keep Buddhist/historical terminology accurate.
  - Preserve inline note markers as `<sup>（1）</sup>` (or `※1` for table/list notes).
  - If an excerpt ends mid-chapter or mid-section, append a clear `<p class="continued-note"><em>（注：本次上传PDF原文至第X页/原书第Y页此处截断……）</em></p>` marker so it can be cleanly stripped and merged when the next part arrives.
- **Semantic Markup**:
  - Wrap each chapter in `<section class="chapter" id="chN">`.
  - Use `<div class="lineage-box">` for lineage/genealogy diagrams, `<table class="data-table">` or `<table class="stat-table">` for tables, and `<div class="notes"><ol class="notes-list">` for endnotes.

### 3. Assemble & Merge HTML
1. When continuing a truncated chapter, strip the `.continued-note` marker and closing `</section>` from Part 1, concatenate Part 2, and save `ch<N>_full.html`.
2. Build two HTML documents if continuing an earlier upload:
   - **Standalone Part PDF** covering only the newly uploaded pages.
   - **Combined Full Edition PDF** merging all translated chapters seamlessly with a unified cover and table of contents.
3. Apply [style-template.css](./references/style-template.css). Key layout rules:
   - `@page { size: A4; margin: 22mm 20mm; @bottom-center { content: "— " counter(page) " —"; } }` with `@page :first { @bottom-center { content: none; } }`.
   - Set `padding-left: 2.8em;` on `ol.endnotes, ol.notes-list` so 3-digit endnote numbers (`100.`–`999.`) never clip at the left margin.

### 4. Render PDF via Headless Edge
Run [render_pdf.py](./scripts/render_pdf.py) (or invoke `msedge.exe` directly):
```powershell
python <skill_dir>/scripts/render_pdf.py --html <input.html> --out <output.pdf> [--artifact-copy <artifact_dir/output.pdf>]
```
On Windows, headless Edge (`C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe --headless --disable-gpu --no-pdf-header-footer --print-to-pdf=...`) renders Chinese fonts (`SimSun`, `Microsoft YaHei`, `KaiTi`) and CSS `@page` rules reliably without extra Python PDF dependencies.

### 5. Visual Verification & Delivery
1. Open the generated PDF with `read_file` and inspect:
   - Cover & TOC alignment, table borders, lineage boxes, and page breaks.
   - Endnote pages (especially 3-digit note numbers like `100.`+) for margin clipping or overlap.
2. Copy final PDFs to the conversation artifact directory so the user can download them directly, and reply with clickable `file:///` links using forward slashes.
