#!/usr/bin/env python3
"""
Parallel multi-worker Playwright + FFmpeg 9:16 vertical renderer (1080x1920 @ 30fps).
Supports:
  --preview  Renders a 5x2 contact sheet across all acts + 1080x1920 cover PNG
  --full     Renders chunked MP4s in parallel and muxes with master audio (+faststart)
"""
import argparse
import json
import math
import multiprocessing as mp
import os
import subprocess
import time
from PIL import Image
from playwright.sync_api import sync_playwright


def render_preview(template_path, timeline_path, out_cover, work_dir, chrome):
    os.makedirs(work_dir, exist_ok=True)
    tl = json.load(open(timeline_path, encoding="utf-8"))
    thumbs = []
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=chrome,
            args=["--no-sandbox", "--disable-dev-shm-usage"],
        )
        page = browser.new_page(viewport={"width": 540, "height": 960}, device_scale_factor=2)
        page.goto(f"file://{os.path.abspath(template_path)}", wait_until="domcontentloaded")
        page.evaluate("tl => window.setTimeline(tl)", tl)

        for ai, act in enumerate(tl["acts"]):
            act_subs = [s for s in tl["subtitles"] if s["act"] == ai]
            sample_t = (
                (act_subs[1]["start"] + act_subs[1]["end"]) * 0.5
                if len(act_subs) >= 2
                else (act["start"] + act["end"]) * 0.5
            )
            page.evaluate(f"window.renderAt({sample_t:.4f})")
            out_png = os.path.join(work_dir, f"act_{ai + 1:02d}.png")
            page.screenshot(path=out_png)
            if ai == 0:
                page.evaluate(f"window.renderAt({act['start'] + 2.8:.4f})")
                page.screenshot(path=out_cover)
            thumbs.append(Image.open(out_png).resize((360, 640), Image.LANCZOS))
        browser.close()

    cols = 5
    rows = (len(thumbs) + cols - 1) // cols
    sheet = Image.new("RGB", (360 * cols, 640 * rows), (6, 10, 12))
    for i, im in enumerate(thumbs):
        sheet.paste(im, ((i % cols) * 360, (i // cols) * 640))
    sheet_path = os.path.join(work_dir, "vertical_contact_sheet.jpg")
    sheet.save(sheet_path, quality=88)
    print(f"PREVIEW_READY sheet={sheet_path} cover={out_cover}")


def render_chunk(args):
    chunk_idx, start_f, end_f, tl, template_path, work_dir, fps, chrome = args
    chunk_mp4 = os.path.join(work_dir, f"chunk_{chunk_idx}.mp4")
    t0 = time.time()
    n_frames = end_f - start_f

    ff = subprocess.Popen(
        [
            "ffmpeg", "-y", "-v", "error",
            "-f", "image2pipe", "-vcodec", "png", "-r", str(fps), "-i", "-",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
            "-pix_fmt", "yuv420p", chunk_mp4,
        ],
        stdin=subprocess.PIPE,
    )

    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=chrome,
            args=["--no-sandbox", "--disable-dev-shm-usage"],
        )
        page = browser.new_page(viewport={"width": 540, "height": 960}, device_scale_factor=2)
        page.goto(f"file://{os.path.abspath(template_path)}", wait_until="domcontentloaded")
        page.evaluate("tl => window.setTimeline(tl)", tl)

        for idx, f_num in enumerate(range(start_f, end_f)):
            sec = f_num / fps
            page.evaluate(f"window.renderAt({sec:.4f})")
            ff.stdin.write(page.screenshot(type="png"))
            if (idx + 1) % 150 == 0 or (idx + 1) == n_frames:
                fps_now = (idx + 1) / max(0.1, time.time() - t0)
                print(f"[chunk {chunk_idx}] {idx + 1}/{n_frames} ({fps_now:.1f} fps)", flush=True)

        browser.close()

    ff.stdin.close()
    rc = ff.wait()
    if rc != 0:
        raise RuntimeError(f"ffmpeg chunk {chunk_idx} failed rc={rc}")
    print(f"[chunk {chunk_idx}] DONE in {time.time() - t0:.1f}s", flush=True)
    return chunk_mp4


def render_full(template_path, timeline_path, audio_path, out_mp4, work_dir, workers, fps, chrome):
    os.makedirs(work_dir, exist_ok=True)
    tl = json.load(open(timeline_path, encoding="utf-8"))
    total_frames = int(math.ceil(tl["duration"] * fps))
    print(f"Starting 1080x1920@{fps}fps render: {total_frames} frames across {workers} workers", flush=True)
    t_all = time.time()

    per = math.ceil(total_frames / workers)
    jobs = []
    for w in range(workers):
        s = w * per
        e = min(total_frames, (w + 1) * per)
        if s < e:
            jobs.append((w, s, e, tl, template_path, work_dir, fps, chrome))

    with mp.Pool(len(jobs)) as pool:
        chunk_paths = pool.map(render_chunk, jobs)

    concat_txt = os.path.join(work_dir, "concat.txt")
    with open(concat_txt, "w", encoding="utf-8") as f:
        for cp in chunk_paths:
            f.write(f"file '{os.path.abspath(cp)}'\n")

    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-f", "concat", "-safe", "0", "-i", concat_txt,
            "-i", audio_path,
            "-c:v", "copy",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            "-movflags", "+faststart", "-shortest",
            out_mp4,
        ],
        check=True,
    )
    mb = os.path.getsize(out_mp4) / (1024 * 1024)
    print(f"MP4_READY path={out_mp4} size={mb:.2f}MB elapsed={time.time() - t_all:.1f}s", flush=True)


def main():
    ap = argparse.ArgumentParser(description="Render 9:16 vertical video from HTML Canvas2D template + timeline.json")
    ap.add_argument("--template", required=True, help="Path to vertical_template.html")
    ap.add_argument("--timeline", required=True, help="Path to timeline.json")
    ap.add_argument("--audio", required=True, help="Path to master_audio.wav")
    ap.add_argument("--out-mp4", required=True, help="Output MP4 path")
    ap.add_argument("--out-cover", required=True, help="Output 1080x1920 cover PNG path")
    ap.add_argument("--work-dir", required=True, help="Working directory for chunks and previews")
    ap.add_argument("--workers", type=int, default=4, help="Parallel Playwright workers (default: 4)")
    ap.add_argument("--fps", type=int, default=30, help="Target FPS (default: 30)")
    ap.add_argument("--chrome", default="/usr/bin/google-chrome", help="Path to Chromium/Chrome executable")
    ap.add_argument("--preview", action="store_true", help="Render 10-act contact sheet and cover PNG")
    ap.add_argument("--full", action="store_true", help="Render full MP4 video")
    a = ap.parse_args()

    if a.preview:
        render_preview(a.template, a.timeline, a.out_cover, a.work_dir, a.chrome)
    if a.full:
        render_full(a.template, a.timeline, a.audio, a.out_mp4, a.work_dir, a.workers, a.fps, a.chrome)


if __name__ == "__main__":
    main()
