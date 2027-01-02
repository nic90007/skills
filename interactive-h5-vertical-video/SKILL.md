---
name: interactive-h5-vertical-video
description: End-to-end production pipeline that turns any science, technology, AI, or philosophy topic into (1) a standalone 10-act museum-grade interactive H5 web experience with 10 custom Canvas2D visualizations, (2) a synchronized 1080×1920 30fps 9:16 vertical documentary MP4 with Chinese voiceover (edge-tts) and procedural ambient score, (3) a 1080×1920 cover PNG, and (4) multi-platform release copy with exact chapter timestamps. Activate whenever the user asks to "制作交互 H5 与 9:16 发布视频", build a 10-act interactive explainer H5 + vertical short video, or run this editorial H5-to-video pipeline on a given topic.
---

# Interactive H5 & 9:16 Vertical Video Production Pipeline

Given any topic (e.g., *「教育消亡与突触同步：十年寒窗坍缩为一秒」*, *「硅基城邦」*, *「宇宙冬眠计划」*), execute this 7-phase pipeline to deliver a publication-ready interactive H5, a 9:16 MP4 video (`1080×1920 @ 30fps`), a cover PNG, and multi-platform release copy.

## Deliverables

For a topic with slug `<slug>` (snake_case for artifacts, kebab-case for web URLs) and build directory `<BUILD>`:

1. **Standalone 10-Act Interactive H5**: `<ART>/<slug>.html` (`UserFacing: true`, `RequestFeedback: false`)
2. **9:16 Release Video (MP4)**: `<ART>/<slug>_9x16.mp4` + copy at `/home/antigravity/<slug>_9x16.mp4` (`1080×1920`, 30fps, H.264 `yuv420p`, AAC 48kHz stereo, `-movflags +faststart`)
3. **9:16 Cover PNG**: `<ART>/<slug>_cover.png` + copy at `/home/antigravity/<slug>_cover.png` (`1080×1920`)
4. **Multi-Platform Release Copy**: `<ART>/<slug>_release_copy.md` (`UserFacing: true`)

> **Publish Guardrail:** Do **not** push to GitHub Pages until the user explicitly requests “上传发布”. After delivering the 4 outputs, ask whether to publish to the hub.

---

## Phase 1: Editorial Design & 10-Act Narrative Architecture

Design a bespoke visual identity and a tight 10-act narrative arc (~2:30–2:45 total runtime).

### Visual Identity Rules (Museum-Grade Editorial)
- **Dual Polarity**: Acts `01–04` and `06–09` use a custom dark background (e.g., deep obsidian `#060a0c` or `#07090d`); Acts `05` and `10` invert to warm archival paper (`#f4f1ea` / `#f4f2ec`) for pacing relief and climax.
- **Original Palette**: Pick two high-contrast topic-appropriate accents (primary + hot secondary) for both dark and light modes.
- **Strict Anti-Cliché Rules**:
  - **No purple-on-dark** AI clichés.
  - **No biscuit/pill badges** around titles or metrics.
  - **No gradient text fills** on keywords.
  - **No generic background grids**.
- **Typography & CJK Wrap Discipline**:
  - Serif display (`Noto Serif SC` / `Noto Serif CJK SC`), clean sans body (`Noto Sans SC`), monospace telemetry (`JetBrains Mono` with `font-variant-numeric: tabular-nums`).
  - Keep every headline line to **≤ 11–12 CJK characters** using explicit `<br>` breaks so neither desktop (`clamp(31px, 3.4vw, 50px)`) nor vertical (`30px`) produces orphan 1-character wraps.
  - **Never write raw LaTeX** (`$10^{30}$`) in HTML prose—always use Unicode superscripts (`10³⁰`, `10¹⁴`, `10⁻⁶`) or HTML `<sup>`.

### 10-Act Structure
Each act requires:
- `code` (`01`–`10`), `sig` / telemetry metric for the top HUD, `theme` (`dark` or `light` for `05` & `10`)
- `kicker` (uppercase English mono), `title` (1–2 crisp Chinese lines), `en` (English subtitle)
- `lead` (2-sentence Chinese editorial thesis, left-bordered), `m1v`/`m1l` & `m2v`/`m2l` (two contrasting quantitative/conceptual metrics), `note` (concise scientific footnote), `fig` (figure caption), `short` (2–5 char nav label)
- **A unique Canvas2D visualization engine** (`drawAct0(t, f)` through `drawAct9(t, f)`) tailored specifically to that act's mechanism—pure Canvas2D only (never WebGL/SwiftShader, never SVG `feTurbulence` grain).

### Epistemic Discipline, Counter-Perspectives & Humanistic Grounding (MANDATORY)
Never write deterministic tech-utopian narration that reduces human beings to machines, software, or replaceable hardware. Every 10-act script MUST follow three editorial rules:
1. **Explicit Fact vs. Speculation Boundary**: Clearly distinguish peer-reviewed scientific/historical findings (citing real researchers, papers, or experiments in the `note` footnote) from speculative hypotheses, engineering metaphors, or philosophical thought experiments (use conditional framing such as “假说认为 / 如果推向极致 / 思想实验追问”, never “必然发生”).
2. **Dedicated Counter-Perspective & Anti-Reductionism Acts (Acts 06–09)**: At least 2–3 acts must directly challenge the core technological premise—questioning mechanistic reductionism (“人不是机器”), highlighting biological/social complexity (embodiment, irreducibility, systemic side effects, inequality, loss of agency), and surfacing the strongest scientific or ethical objections.
3. **Humanistic Grounding (Act 10 & Throughout)**: Anchor the finale in what cannot be digitized, patched, or automated—lived experience, vulnerability, finite presence, dignity, empathy, and the human capacity to question rather than merely optimize.

---

## Phase 2: Build the Standalone 10-Act Interactive H5

Write `<ART>/<slug>.html` as a single self-contained HTML file with:
- Full-bleed `<canvas id="stage">` behind a clean left editorial column (`width: min(565px, 46vw)` on desktop) and focal visual center at `bx = W * 0.71, by = H * 0.47, R = min(W * 0.225, H * 0.31)` (responsive mobile fallback stacks visual on top, panel on bottom).
- Top HUD: brand mark, dynamic telemetry readout (`hudBandwidth` / `hudMode`), `SOUND`, `AUTO`, and `INDEX [10]` buttons.
- Bottom HUD: `ACT XX / 10`, 10 clickable timeline ticks with hover labels, `← PREV` / `NEXT →`.
- Keyboard (`ArrowLeft`, `ArrowRight`, `Space`, `PageUp`, `PageDown`, `Escape`), scroll wheel (throttled ~420ms), touch swipe, optional Web Audio ambient drone + act transition chime, and 10-card overview modal.
- Expose `window.goToSlide(idx)` for automated Playwright auditing.

---

## Phase 3: Desktop Syntax & Visual Audit

Run the bundled audit script:

```bash
python3 <SKILL_DIR>/scripts/audit_desktop_h5.py \
  --html "<ART>/<slug>.html" \
  --out-dir "<BUILD>"
```

It extracts `<script>` blocks for `node --check`, opens the H5 in headless Chrome at `1440×900`, steps through all 10 acts via `window.goToSlide(i)`, counts console/page errors, and builds `<BUILD>/desk_contact_sheet.jpg` (5×2 grid).

**Mandatory check:** Open `<BUILD>/desk_contact_sheet.jpg` with `view_file` and verify:
- `errors=0`
- Zero text overlap with Canvas2D visuals
- Zero orphan wraps in headlines or metrics
- Both light acts (`05`, `10`) have clean contrast

Fix any visual/wrapping issue before proceeding.

---

## Phase 4: Chinese Voiceover & Procedural Ambient Score

Write a JSON spec `<BUILD>/audio_spec.json` defining the 10 acts (2 punchy Chinese voiceover sentences per act, ~25–42 CJK chars per line, natural documentary cadence) plus optional harmonic `roots` (10 bass frequencies in Hz), `pulse_period`, `pulse_freq`, and `chime_dark` / `chime_light`.

Run the bundled audio builder:

```bash
python3 <SKILL_DIR>/scripts/build_audio.py \
  --spec "<BUILD>/audio_spec.json" \
  --out-dir "<BUILD>"
```

This synthesizes all 20 lines in parallel via `edge-tts` (`zh-CN-YunjianNeural`, rate `+6%`), trims leading/trailing silence with FFmpeg, composes a stereo procedural ambient pad + rhythmic pulse + act-transition chimes with voiceover sidechain ducking, and outputs:
- `<BUILD>/master_audio.wav` (48kHz stereo 16-bit PCM)
- `<BUILD>/timeline.json` (exact `duration`, per-act `start`/`end`, and per-line `subtitles` timestamps)

---

## Phase 5: 9:16 Vertical Render Template & Preview Audit

Create `<BUILD>/vertical_template.html` following `references/vertical-template-skeleton.html`:
- Viewport `540×960` at `device_scale_factor=2` → crisp `1080×1920` output.
- Top 10-segment progress bar (`4px`), compact top HUD, `476×404` logical Canvas2D stage (`952×808` backing pixels, `CX=238, CY=196, R=148`), kicker, `30px` serif headline, mono English subtitle, 2-column metrics, balanced subtitle box (`min-height: 92px`, `text-wrap: balance`), and footer timecode.
- Port all 10 `drawActN(t)` engines cleanly to `(CX, CY, R)` and implement `window.setTimeline(tl)` and `window.renderAt(sec)`.

Render the 10-act preview contact sheet and cover PNG:

```bash
python3 <SKILL_DIR>/scripts/render_video.py \
  --template "<BUILD>/vertical_template.html" \
  --timeline "<BUILD>/timeline.json" \
  --audio "<BUILD>/master_audio.wav" \
  --out-mp4 "<ART>/<slug>_9x16.mp4" \
  --out-cover "<ART>/<slug>_cover.png" \
  --work-dir "<BUILD>" \
  --preview
```

**Mandatory check:** Inspect `<BUILD>/vertical_contact_sheet.jpg` and `<ART>/<slug>_cover.png` with `view_file`. Fix any clipped labels, awkward breaks, or off-center graphics before launching the full render.

---

## Phase 6: Parallel 4-Worker MP4 Render & Verification

Launch the full 1080×1920 30fps render (typically ~260–320s for a ~160s video; set command `NotificationTimeoutSeconds: 420`):

```bash
python3 <SKILL_DIR>/scripts/render_video.py \
  --template "<BUILD>/vertical_template.html" \
  --timeline "<BUILD>/timeline.json" \
  --audio "<BUILD>/master_audio.wav" \
  --out-mp4 "<ART>/<slug>_9x16.mp4" \
  --out-cover "<ART>/<slug>_cover.png" \
  --work-dir "<BUILD>" \
  --full --workers 4 --fps 30
```

After completion, verify streams and copy deliverables to `/home/antigravity/`:

```bash
ffprobe -v error -show_entries format=duration,size,bit_rate \
  -show_entries stream=codec_type,codec_name,width,height,r_frame_rate,pix_fmt,sample_rate,channels \
  -of compact "<ART>/<slug>_9x16.mp4"
cp "<ART>/<slug>_9x16.mp4" "/home/antigravity/<slug>_9x16.mp4"
cp "<ART>/<slug>_cover.png" "/home/antigravity/<slug>_cover.png"
```

---

## Phase 7: Multi-Platform Release Copy & Optional Hub Publish

While the full render runs (or right after), write `<ART>/<slug>_release_copy.md` containing:
1. **4 candidate titles** (mark `#1` as `【主推】`)
2. **视频号 / 抖音** high-retention short copy + hashtags
3. **小红书** structured notes copy + interactive question + hashtags
4. **B站** description + **exact `MM:SS` 10-act chapter timestamps** derived directly from `<BUILD>/timeline.json`
5. **2 pinned comment hooks**

Deliver a concise Chinese summary with clickable `file://` links to all 4 deliverables, highlight the recommended `#1` title, and ask if the user wants to upload/publish.

### Optional Hub Publish (Only when user says “上传发布”)
In the hub repo (`/home/antigravity/nic90007-hub`, `nic90007/nic90007.github.io`):
1. `git pull --ff-only origin main`
2. Copy MP4 → `videos/<kebab-slug>.mp4`
3. Resize cover PNG to `540×960` JPEG (`quality=86, optimize=True`) → `assets/video_<snake_slug>.jpg`
4. Run `python3 scripts/add_entry.py video --id <kebab-slug> ...`
5. `git add`, `git commit -m "feat(video): add <English Title> 9:16 video"`, `git push origin main`

---

## Hard-Won Pitfalls & Constraints

- **Never use WebGL or SVG `feTurbulence` grain**: Headless SwiftShader WebGL or SVG noise filters drop frame render speed from ~4.5 fps/worker to ~0.1 fps/worker. Pure Canvas2D renders a 160s 1080×1920 video in ~4.5 minutes across 4 workers.
- **Always launch Chrome with** `["--no-sandbox", "--disable-dev-shm-usage"]` and `wait_until="domcontentloaded"` (never `"networkidle"`, which stalls on offline/font requests).
- **Keep MP4 under ~25–30 MB** (CRF 18 `veryfast` on flat editorial Canvas2D typically yields 10–22 MB, well below GitHub's 50 MB warning threshold).
- **Check `timeline.json` for exact timestamps**: Never guess B站 chapter timestamps.
