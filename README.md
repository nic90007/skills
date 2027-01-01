# Antigravity Skills

Personal collection of reusable Antigravity skills.

## Included Skills

### `academic-pdf-translation`
Faithfully translates academic book PDFs and scholarly monographs between **any source and target languages** (e.g., Japanese, English, German, French, Korean, Classical/Traditional Chinese ↔ Simplified Chinese, English, Japanese, etc.)—including scanned pages, dense tables, lineage diagrams, blockquotes, and multi-hundred endnotes—and renders publication-grade A4 PDFs via HTML/CSS and headless Microsoft Edge. Supports multi-part incremental uploads merged into a seamless full edition.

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

### `interactive-h5-vertical-video`
End-to-end production pipeline that turns any science, technology, AI, or philosophy topic into a standalone 10-act interactive H5 web experience (with 10 custom Canvas2D visualizations), a synchronized `1080×1920 @ 30fps` 9:16 vertical documentary MP4 (with `edge-tts` Chinese voiceover + procedural ambient score), a `1080×1920` cover PNG, and multi-platform release copy with exact chapter timestamps.

#### Structure
```text
interactive-h5-vertical-video/
├── SKILL.md
├── references/
│   └── vertical-template-skeleton.html
└── scripts/
    ├── audit_desktop_h5.py
    ├── build_audio.py
    └── render_video.py
```

#### Installation
Copy `interactive-h5-vertical-video/` into your global Antigravity skills directory (`~/.gemini/config/skills/`) or workspace skills directory (`.agents/skills/`).
