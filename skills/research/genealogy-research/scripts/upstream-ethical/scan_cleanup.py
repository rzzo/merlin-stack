#!/usr/bin/env python3
"""Create separate, deterministic viewing copies of archival scans.

Adapted from starl3xx/ethical-genealogy-agent-kit at 30c3b2107a5716f774829b099ccde2a21cf7419a
(skills/archival-document-restore). MIT License; see references/upstream-ethical/LICENSE.
This implementation provides simpler deterministic grayscale derivatives, not the
upstream guide's full restoration or super-resolution pipelines.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
from research_io import add_workspace_arg, encode_png, load_image, new_file, sha256, state_dir, write_new


def percentile(hist, total, fraction):
    target = total * fraction
    count = 0
    for value, n in enumerate(hist):
        count += n
        if count >= target and n:
            return value
    return 255


def enhance(w, h, rgb, preset):
    # Favor blue for faded brown iron-gall ink; otherwise use standard luminance.
    if preset == "manuscript":
        gray = bytes((r * 2 + g * 3 + b * 5) // 10 for r, g, b in zip(rgb[0::3], rgb[1::3], rgb[2::3]))
    else:
        gray = bytes((r * 299 + g * 587 + b * 114) // 1000 for r, g, b in zip(rgb[0::3], rgb[1::3], rgb[2::3]))

    if preset == "photo":
        hist = [0] * 256
        for v in gray:
            hist[v] += 1
        lo, hi = percentile(hist, len(gray), 0.005), percentile(hist, len(gray), 0.995)
        if hi <= lo:
            lo, hi = 0, 255
        out = bytes(max(0, min(255, round((v - lo) * 255 / (hi - lo)))) for v in gray)
    else:
        # Estimate a smooth background from the bright end of each grid tile.
        tile = max(16, min(128, max(w, h) // 16))
        cols, rows = (w + tile - 1) // tile, (h + tile - 1) // tile
        grid = []
        step = max(1, tile // 16)
        for ty in range(rows):
            line = []
            for tx in range(cols):
                hist = [0] * 256
                total = 0
                for y in range(ty * tile, min(h, (ty + 1) * tile), step):
                    for x in range(tx * tile, min(w, (tx + 1) * tile), step):
                        hist[gray[y * w + x]] += 1
                        total += 1
                line.append(percentile(hist, total, 0.85))
            grid.append(line)
        out = bytearray(w * h)
        for y in range(h):
            fy = min(rows - 1, max(0, (y + 0.5) / tile - 0.5))
            y0 = int(fy)
            y1 = min(rows - 1, y0 + 1)
            wy = fy - y0
            bgrow = [grid[y0][c] * (1 - wy) + grid[y1][c] * wy for c in range(cols)]
            for x in range(w):
                fx = min(cols - 1, max(0, (x + 0.5) / tile - 0.5))
                x0 = int(fx)
                x1 = min(cols - 1, x0 + 1)
                bg = bgrow[x0] + (bgrow[x1] - bgrow[x0]) * (fx - x0)
                v = gray[y * w + x]
                if bg < 45:
                    out[y * w + x] = v  # preserve dark scanner margins
                else:
                    norm = min(1.0, v / max(bg, 1))
                    gamma = 1.25 if preset == "manuscript" else 1.4
                    out[y * w + x] = round(255 * (norm ** gamma))
        out = bytes(out)
    result = bytearray(w * h * 3)
    result[0::3] = out
    result[1::3] = out
    result[2::3] = out
    return bytes(result)


def destinations(args, suffix):
    src = Path(args.input).expanduser().resolve()
    if not src.is_file():
        raise ValueError(f"Input not found: {src}")
    if args.output:
        out = new_file(args.output)
    else:
        out = new_file(state_dir(args, "scan-derivatives", create=False) / (src.stem + suffix))
    if out.suffix.lower() != (".pdf" if args.command == "ocr-pdf" else ".png"):
        raise ValueError("Output must be a new " + ("PDF" if args.command == "ocr-pdf" else "PNG"))
    sidecar = new_file(str(out) + ".json")
    return src, out, sidecar


def run(args):
    src, out, sidecar = destinations(args, "-ocr.pdf" if args.command == "ocr-pdf" else "-enhanced.png")
    before = sha256(src)
    meta = {"original": str(src), "original_sha256": before, "derivative": str(out),
            "generative_ai": False, "role": "supplementary viewing aid; cite the original"}
    if args.command == "ocr-pdf":
        with open(src, "rb") as f:
            if f.read(4) != b"%PDF":
                raise ValueError("OCR input must be a PDF")
        if args.dry_run:
            print(json.dumps({**meta, "dry_run": True, "ocrmypdf_available": bool(shutil.which("ocrmypdf"))}, indent=2))
            return 0
        if not shutil.which("ocrmypdf"):
            raise ValueError("PDF OCR requires optional local ocrmypdf and tesseract")
        out.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=out.parent) as td:
            tmp = Path(td) / "ocr.pdf"
            cmd = ["ocrmypdf", "--skip-text", "--language", args.lang, "--optimize", "1",
                   "--output-type", "pdf"]
            if args.deskew:
                cmd.append("--deskew")
            subprocess.run(cmd + [str(src), str(tmp)], check=True)
            if args.max_mb and tmp.stat().st_size > args.max_mb * 1024 * 1024:
                raise ValueError("OCR output exceeds --max-mb; no derivative saved")
            if sha256(src) != before:
                raise ValueError("Original changed during processing")
            write_new(out, tmp.read_bytes())
        meta.update({"operation": "ocr-pdf", "deskew": args.deskew, "language": args.lang})
    else:
        w, h, rgb = load_image(src, args.page)
        data = encode_png(w, h, enhance(w, h, rgb, args.preset))
        if sha256(src) != before:
            raise ValueError("Original changed during processing")
        write_new(out, data)
        meta.update({"operation": "enhance", "preset": args.preset, "page": args.page,
                     "width": w, "height": h, "coordinates": "unchanged"})
    meta["derivative_sha256"] = sha256(out)
    write_new(sidecar, (json.dumps(meta, indent=2) + "\n").encode())
    print(json.dumps(meta, indent=2))
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    add_workspace_arg(p)
    sub = p.add_subparsers(dest="command", required=True)
    a = sub.add_parser("enhance", help="Write a separate enhanced PNG and a checksum sidecar")
    a.add_argument("input")
    a.add_argument("--output", help="New PNG path (default: <workspace>/tool-state/scan-derivatives/)")
    a.add_argument("--preset", choices=["manuscript", "clipping", "photo"], default="manuscript")
    a.add_argument("--page", type=int, default=1, help="1-based PDF page (PDF input only)")
    a = sub.add_parser("ocr-pdf", help="Write a separate searchable PDF using optional ocrmypdf")
    a.add_argument("input")
    a.add_argument("--output", help="New PDF path")
    a.add_argument("--lang", default="eng")
    a.add_argument("--deskew", action="store_true", help="Deskew the derivative only; normalized coordinates may change")
    a.add_argument("--max-mb", type=float, default=25.0, help="Maximum output size; 0 disables the limit")
    a.add_argument("--dry-run", action="store_true")
    args = p.parse_args(argv)
    try:
        if getattr(args, "page", 1) < 1 or getattr(args, "max_mb", 0) < 0:
            raise ValueError("Invalid page or size limit")
        return run(args)
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
