"""Render an HTML document to A4 PDF using headless Microsoft Edge."""

import argparse
import subprocess
import sys
from pathlib import Path

DEFAULT_EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"


def render_pdf(html_path: Path, pdf_path: Path, edge_exe: str = DEFAULT_EDGE) -> int:
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        edge_exe,
        "--headless",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path.resolve()}",
        html_path.resolve().as_uri(),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(res.stderr, file=sys.stderr)
    return res.returncode


def main() -> None:
    parser = argparse.ArgumentParser(description="Render HTML to PDF via headless Edge.")
    parser.add_argument("--html", required=True, help="Path to input HTML file")
    parser.add_argument("--out", required=True, help="Path to output PDF file")
    parser.add_argument("--artifact-copy", help="Optional extra destination path (e.g., artifact dir)")
    parser.add_argument("--edge", default=DEFAULT_EDGE, help="Path to msedge.exe")
    args = parser.parse_args()

    html_path = Path(args.html)
    out_path = Path(args.out)
    code = render_pdf(html_path, out_path, args.edge)
    if code != 0:
        sys.exit(code)

    size = out_path.stat().st_size if out_path.exists() else 0
    print(f"Generated {out_path} ({size} bytes)")

    if args.artifact_copy and out_path.exists():
        copy_path = Path(args.artifact_copy)
        copy_path.parent.mkdir(parents=True, exist_ok=True)
        copy_path.write_bytes(out_path.read_bytes())
        print(f"Copied to {copy_path}")


if __name__ == "__main__":
    main()
