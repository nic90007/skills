# Antigravity Skills

Personal collection of reusable Antigravity skills.

## Included Skills

### `academic-pdf-translation`
Faithfully translates foreign-language (e.g., Japanese or English) academic book PDFs—including scanned pages, dense tables, lineage diagrams, blockquotes, and multi-hundred endnotes—into Simplified Chinese and renders publication-grade A4 PDFs via HTML/CSS and headless Microsoft Edge. Supports multi-part incremental uploads merged into a seamless full edition.

#### Structure
```text
academic-pdf-translation/
├── SKILL.md
├── references/
│   └── style-template.css
└── scripts/
    └── render_pdf.py
```

#### Installation
Copy `academic-pdf-translation/` into your global Antigravity skills directory (`~/.gemini/config/skills/`) or workspace skills directory (`.agents/skills/`).
