#!/usr/bin/env python3
"""
Syntax + 10-act Playwright desktop visual auditor (1440x900) for standalone interactive H5 files.
Checks extracted JS via `node --check`, captures all 10 acts via `window.goToSlide(i)`,
reports console/page errors, and writes a 5x2 contact sheet (`desk_contact_sheet.jpg`).
"""
import argparse
import os
import re
import subprocess
from PIL import Image
from playwright.sync_api import sync_playwright


def main():
    ap = argparse.ArgumentParser(description="Audit 10-act interactive H5 on 1440x900 desktop viewport.")
    ap.add_argument("--html", required=True, help="Absolute path to the interactive H5 file")
    ap.add_argument("--out-dir", required=True, help="Directory for temporary screenshots and contact sheet")
    ap.add_argument("--acts", type=int, default=10, help="Number of acts (default: 10)")
    ap.add_argument("--chrome", default="/usr/bin/google-chrome", help="Path to Chromium/Chrome executable")
    args = ap.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    html_text = open(args.html, encoding="utf-8").read()
    scripts = re.findall(r"<script[^>]*>(.*?)</script>", html_text, re.S)
    js_tmp = os.path.join(args.out_dir, "audit_check.js")
    with open(js_tmp, "w", encoding="utf-8") as f:
        f.write("\n".join(scripts))
    subprocess.run(["node", "--check", js_tmp], check=True)
    print("NODE_SYNTAX_OK")

    errors = []
    thumbs = []
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=args.chrome,
            args=["--no-sandbox", "--disable-dev-shm-usage"],
        )
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.goto(f"file://{os.path.abspath(args.html)}", wait_until="domcontentloaded")
        page.wait_for_timeout(500)

        for i in range(args.acts):
            page.evaluate(f"window.goToSlide({i})")
            page.wait_for_timeout(320)
            out_png = os.path.join(args.out_dir, f"desk_{i + 1:02d}.png")
            page.screenshot(path=out_png)
            thumbs.append(Image.open(out_png).resize((576, 360), Image.LANCZOS))
        browser.close()

    cols = 5
    rows = (len(thumbs) + cols - 1) // cols
    sheet = Image.new("RGB", (576 * cols, 360 * rows), (6, 10, 12))
    for i, im in enumerate(thumbs):
        sheet.paste(im, ((i % cols) * 576, (i // cols) * 360))
    sheet_path = os.path.join(args.out_dir, "desk_contact_sheet.jpg")
    sheet.save(sheet_path, quality=88)
    print(f"DESK_AUDIT_DONE errors={len(errors)} sheet={sheet_path}")
    if errors:
        print("ERRORS:", errors)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
