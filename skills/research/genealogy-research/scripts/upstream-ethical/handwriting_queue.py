#!/usr/bin/env python3
"""Word-level uncertain-handwriting human verification queue (stdlib Python 3.10+).

Prevents vision/LLM models from silently filling in plausible village names,
phonetic 19th-century parish surnames, or local abbreviations when transcribing
hard-to-read cursive scans:

  - Enforces explicit inline uncertainty markup in every flagged line:
      [?Kampen]         single uncertain guess
      [Miller|Muller]   competing candidate readings
      [illegible]       unreadable ink / torn paper / blot
  - Stores the queue in the research workspace under tool-state/handwriting-queue/.
    Adapted from starl3xx/ethical-genealogy-agent-kit at 30c3b2107a5716f774829b099ccde2a21cf7419a
    (tools/handwriting_queue.py). MIT License; see references/upstream-ethical/LICENSE.
  - Optionally auto-crops a tight word zoom (`U001-word.png`) plus a full-line
    scribe-comparison strip (`U001-line.png`) when `--box x,y,w,h` is given.
  - Builds a zero-server, self-contained HTML Human Verification Sheet with
    embedded crops and one-click copy commands to record human verdicts.
"""
from __future__ import annotations

import argparse
import base64
import contextlib
import html
import json
import os
import re
import shlex
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True
from research_io import add_workspace_arg, workspace, crop, encode_png, load_image, safe_path, state_dir, write_new

try:
    import fcntl
except ImportError:
    fcntl = None  # type: ignore[assignment]

UNCERTAIN_TOKEN_RE = re.compile(
    r"\[(?:\?[^\]\r\n]+|[^\]\r\n]+\?|[^\]\r\n]+\|[^\]\r\n]+|[^\]\r\n]+ / [^\]\r\n]+|illegible(?::[^\]\r\n]+)?)\]",
    re.IGNORECASE,
)


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


_ARGS = None


def coord_dir(start: Path | None = None) -> Path:
    return state_dir(_ARGS, "handwriting-queue", getattr(_ARGS, "queue_dir", None))


def queue_path(start: Path | None = None) -> Path:
    return coord_dir(start) / "uncertain-handwriting.json"


def crops_dir(start: Path | None = None) -> Path:
    d = coord_dir(start) / "uncertain-crops"
    d.mkdir(parents=True, exist_ok=True)
    return d


@contextlib.contextmanager
def queue_lock(write: bool = False, start: Path | None = None):
    d = coord_dir(start)
    qfile = d / "uncertain-handwriting.json"
    lfile = d / "uncertain-handwriting.lock"
    with open(lfile, "a+", encoding="utf-8") as lf:
        if fcntl is not None:
            fcntl.flock(lf.fileno(), fcntl.LOCK_EX if write else fcntl.LOCK_SH)
        try:
            if qfile.is_file():
                try:
                    data = json.loads(qfile.read_text(encoding="utf-8"))
                    items = data if isinstance(data, list) else []
                except (OSError, json.JSONDecodeError) as err:
                    raise ValueError(f"Cannot read existing handwriting queue: {qfile}") from err
                if not isinstance(data, list):
                    raise ValueError(f"Invalid handwriting queue: {qfile}")
            else:
                items = []
            yield items
            if write:
                tmp = qfile.with_suffix(".json.tmp")
                tmp.write_text(json.dumps(items, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
                tmp.replace(qfile)
        finally:
            if fcntl is not None:
                fcntl.flock(lf.fileno(), fcntl.LOCK_UN)


def extract_uncertain_tokens(line: str) -> list[str]:
    return UNCERTAIN_TOKEN_RE.findall(line or "")


def parse_box(box_str: str) -> tuple[float, float, float, float]:
    parts = [p.strip() for p in box_str.split(",") if p.strip()]
    if len(parts) != 4:
        raise ValueError("--box must be four comma-separated numbers: x,y,w,h (0..1 normalized or pixels)")
    vals = tuple(float(p) for p in parts)
    x, y, w, h = vals
    if x < 0 or y < 0 or w <= 0 or h <= 0:
        raise ValueError("--box requires x>=0, y>=0, w>0, h>0")
    return x, y, w, h


def _clamp(v: int, lo: int, hi: int) -> int:
    return max(lo, min(hi, v))


def crop_word_and_line(
    image_path: Path,
    box: tuple[float, float, float, float],
    word_out: Path,
    line_out: Path,
) -> tuple[bool, str]:
    """Generate tight word crop and horizontal line-context strip.

    Uses Pillow if installed; falls back cleanly to ImageMagick `magick` if present.
    Never modifies the original scan.
    """
    if not image_path.is_file():
        return False, f"Image not found: {image_path}"
    x, y, w, h = box
    normalized = x <= 1.0 and y <= 1.0 and w <= 1.0 and h <= 1.0

    try:
        iw, ih, rgb = load_image(image_path)
        px = int(round(x * iw)) if normalized else int(round(x))
        py = int(round(y * ih)) if normalized else int(round(y))
        pw = max(8, int(round(w * iw)) if normalized else int(round(w)))
        ph = max(8, int(round(h * iw)) if normalized else int(round(h)))
        if px >= iw or py >= ih:
            raise ValueError("--box starts outside the image")
        wx0 = _clamp(px - int(pw * 0.25), 0, iw - 1)
        wy0 = _clamp(py - int(ph * 0.45), 0, ih - 1)
        wx1 = _clamp(px + pw + int(pw * 0.25), wx0 + 1, iw)
        wy1 = _clamp(py + ph + int(ph * 0.45), wy0 + 1, ih)
        ly0 = _clamp(py - int(ph * 0.85), 0, ih - 1)
        ly1 = _clamp(py + ph + int(ph * 0.85), ly0 + 1, ih)
        word = encode_png(*crop(iw, ih, rgb, (wx0, wy0, wx1, wy1)))
        line = encode_png(*crop(iw, ih, rgb, (0, ly0, iw, ly1)))
        write_new(word_out, word)
        write_new(line_out, line)
        return True, "neutral PNG"
    except Exception as err:
        return False, f"Crop failed: {err}"


def list_items(status: str = "open", start: Path | None = None) -> list[dict[str, Any]]:
    with queue_lock(write=False, start=start) as items:
        if status == "all":
            return list(items)
        return [x for x in items if x.get("status", "open") == status]


def cmd_add(args: argparse.Namespace) -> int:
    tokens = extract_uncertain_tokens(args.line)
    if not tokens:
        print(
            "ERROR: --line must contain explicit uncertainty markup such as "
            "[?Kampen], [Miller|Muller], or [illegible] (never silently guess).",
            file=sys.stderr,
        )
        return 2

    readings = [r.strip() for r in (args.readings or "").split("|") if r.strip()]
    if not readings:
        # Derive initial candidate readings from bracketed tokens
        for tok in tokens:
            inner = tok[1:-1].lstrip("?").rstrip("?").strip()
            for part in re.split(r"\|| / ", inner):
                if part.strip() and part.strip() not in readings:
                    readings.append(part.strip())

    box_tuple: tuple[float, float, float, float] | None = None
    if args.box:
        try:
            box_tuple = parse_box(args.box)
        except ValueError as err:
            print(f"ERROR: {err}", file=sys.stderr)
            return 2

    raw_path = args.path.strip()
    img_path = Path(raw_path)
    root = workspace(args.workspace)
    img_path = img_path.expanduser()
    resolved_img = img_path if img_path.is_absolute() else (Path.cwd() / img_path)
    if not resolved_img.is_file() and not img_path.is_absolute() and (root / img_path).is_file():
        resolved_img = root / img_path
    if not resolved_img.is_file():
        print(f"ERROR: Image not found: {raw_path}", file=sys.stderr)
        return 2
    resolved_img = resolved_img.resolve()
    try:
        rel_display = str(resolved_img.relative_to(root))
    except ValueError:
        rel_display = str(resolved_img)

    with queue_lock(write=True) as items:
        uid = f"U{len(items) + 1:03d}"
        word_crop = ""
        line_crop = ""
        crop_note = ""
        if box_tuple is not None:
            cdir = crops_dir()
            w_out = cdir / f"{uid}-word.png"
            l_out = cdir / f"{uid}-line.png"
            ok, msg = crop_word_and_line(resolved_img, box_tuple, w_out, l_out)
            if ok:
                word_crop = w_out.name
                line_crop = l_out.name
            else:
                print(f"ERROR: {msg}", file=sys.stderr)
                return 2

        entry = {
            "id": uid,
            "source_id": args.source_id.strip(),
            "path": rel_display,
            "line": args.line.strip(),
            "tokens": tokens,
            "readings": readings,
            "box": list(box_tuple) if box_tuple else None,
            "word_crop": word_crop,
            "line_crop": line_crop,
            "note": (args.note or "").strip(),
            "who": args.who or os.environ.get("WHO") or "agent",
            "status": "open",
            "created_at": now_iso(),
            "verified_reading": "",
            "verdict": "",
            "verified_by": "",
            "resolved_at": "",
            "resolution_note": "",
        }
        items.append(entry)

    extra = f" (cropped {word_crop} + {line_crop})" if word_crop else (f" ({crop_note})" if crop_note else "")
    print(f"Queued uncertain handwriting [{uid}] on {entry['source_id']} ({', '.join(tokens)}){extra}")
    return 0


def cmd_list(args: argparse.Namespace) -> int:
    items = list_items(status=args.status)
    if args.json:
        print(json.dumps(items, indent=2, ensure_ascii=False))
        return 0
    if not items:
        print(f"No {args.status} uncertain-handwriting items.")
        return 0
    for it in items:
        st = it.get("status", "open")
        cands = " | ".join(it.get("readings") or [])
        if st == "resolved":
            print(
                f"[{it['id']}] RESOLVED ({it.get('verdict')}) {it['source_id']} -> "
                f"{it.get('verified_reading')!r} (by {it.get('verified_by')})"
            )
        else:
            crops = " [cropped]" if it.get("word_crop") else ""
            print(
                f"[{it['id']}] OPEN {it['source_id']} ({it['path']}){crops}: "
                f"{it['line']}  (candidates: {cands})"
            )
    return 0


def cmd_resolve(args: argparse.Namespace) -> int:
    target = args.item_id.strip().lower()
    with queue_lock(write=True) as items:
        for it in items:
            if it.get("id", "").lower() == target:
                it["status"] = "resolved"
                it["verified_reading"] = args.reading.strip()
                it["verdict"] = args.verdict
                it["verified_by"] = args.by.strip()
                it["resolution_note"] = (args.note or "").strip()
                it["resolved_at"] = now_iso()
                print(
                    f"Resolved [{it['id']}] {it['source_id']} -> {it['verified_reading']!r} "
                    f"({it['verdict']}, by {it['verified_by']})"
                )
                return 0
    print(f"Uncertain item '{args.item_id}' not found.", file=sys.stderr)
    return 1


def _highlight_line(line: str) -> str:
    parts: list[str] = []
    last = 0
    for m in UNCERTAIN_TOKEN_RE.finditer(line):
        parts.append(html.escape(line[last : m.start()]))
        parts.append(f'<mark class="tok">{html.escape(m.group(0))}</mark>')
        last = m.end()
    parts.append(html.escape(line[last:]))
    return "".join(parts)


def _inline_png(path: Path) -> str:
    if not path.is_file():
        return ""
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{b64}"


def render_verification_html(items: list[dict[str, Any]], cdir: Path) -> str:
    cards: list[str] = []
    for it in items:
        uid = html.escape(it["id"])
        src_id = html.escape(it["source_id"])
        rel = html.escape(it["path"])
        line_html = _highlight_line(it.get("line", ""))
        cands = "".join(f'<span class="cand">{html.escape(r)}</span>' for r in (it.get("readings") or []))
        note_html = f'<p class="note">{html.escape(it["note"])}</p>' if it.get("note") else ""
        w_uri = _inline_png(cdir / it["word_crop"]) if it.get("word_crop") else ""
        l_uri = _inline_png(cdir / it["line_crop"]) if it.get("line_crop") else ""
        imgs = ""
        if w_uri or l_uri:
            imgs = '<div class="crops">'
            if w_uri:
                imgs += f'<figure><figcaption>Zoomed uncertain word</figcaption><img src="{w_uri}" alt="Zoomed uncertain word for {src_id}"></figure>'
            if l_uri:
                imgs += f'<figure><figcaption>Full line context (compare scribe letterforms)</figcaption><img src="{l_uri}" alt="Line strip for {src_id}"></figure>'
            imgs += "</div>"
    
        cmd = (f"python3 scripts/upstream-ethical/handwriting_queue.py --queue-dir {shlex.quote(str(coord_dir()))} "
           f"resolve {shlex.quote(str(it['id']))} --reading VERIFIED_READING --by owner")
        cards.append(
            f'<article class="card">'
            f'<header><span class="uid">{uid}</span><strong>{src_id}</strong>'
            f'<span class="meta">{rel} · flagged by {html.escape(it.get("who", "agent"))}</span></header>'
            f'<div class="line">{line_html}</div>'
            f'<div class="cands"><span class="lbl">Competing readings:</span>{cands}</div>'
            f"{note_html}{imgs}"
            f'<div class="cmd"><code>{html.escape(cmd)}</code></div>'
            f"</article>"
        )

    body = "\n".join(cards) if cards else '<p class="empty">Zero open uncertain-handwriting items. Every flagged word is verified.</p>'
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Human Handwriting Verification Sheet</title>
<style>
  :root {{
    color-scheme: light dark;
    --bg: #f6f5ef; --card: #fffefb; --ink: #14342d; --muted: #52625a;
    --line: #dbdacd; --tok-bg: #faebd2; --tok-ink: #7a3e0d; --code: #ecebe2;
  }}
  @media (prefers-color-scheme: dark) {{
    :root {{
      --bg: #111816; --card: #18221f; --ink: #eee9dc; --muted: #9aa8a0;
      --line: #2a3a35; --tok-bg: #3b2a17; --tok-ink: #f3c485; --code: #202d29;
    }}
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; padding: 28px 18px 48px; background: var(--bg); color: var(--ink); font: 400 15px/1.5 system-ui, -apple-system, sans-serif; }}
  main {{ max-width: 920px; margin: 0 auto; display: flex; flex-direction: column; gap: 16px; }}
  h1 {{ margin: 0; font: 500 28px/1.15 "Iowan Old Style", Georgia, serif; }}
  .sub {{ margin: 4px 0 8px; color: var(--muted); font-size: 14px; }}
  .card {{ background: var(--card); border: 1px solid var(--line); border-radius: 14px; padding: 16px 18px; display: flex; flex-direction: column; gap: 10px; }}
  .card header {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: baseline; }}
  .uid {{ font: 600 12px/1 ui-monospace, monospace; padding: 4px 7px; border-radius: 6px; background: var(--code); }}
  .meta {{ color: var(--muted); font-size: 13px; }}
  .line {{ font: 400 18px/1.45 "Iowan Old Style", Georgia, serif; padding: 8px 12px; border-radius: 9px; background: var(--bg); border: 1px solid var(--line); }}
  mark.tok {{ background: var(--tok-bg); color: var(--tok-ink); padding: 1px 6px; border-radius: 5px; font-weight: 600; }}
  .cands {{ display: flex; flex-wrap: wrap; gap: 6px; align-items: center; font-size: 13px; }}
  .cands .lbl {{ color: var(--muted); }}
  .cand {{ padding: 3px 9px; border-radius: 99px; border: 1px solid var(--line); background: var(--bg); font-weight: 500; }}
  .note {{ margin: 0; font-size: 13.5px; color: var(--muted); }}
  .crops {{ display: flex; flex-direction: column; gap: 10px; }}
  figure {{ margin: 0; border: 1px solid var(--line); border-radius: 10px; padding: 10px; background: var(--bg); }}
  figcaption {{ font-size: 12px; color: var(--muted); margin-bottom: 6px; }}
  figure img {{ max-width: 100%; height: auto; display: block; border-radius: 4px; }}
  .cmd {{ font: 12px/1.4 ui-monospace, monospace; background: var(--code); padding: 8px 10px; border-radius: 8px; overflow-x: auto; }}
  .empty {{ padding: 28px; text-align: center; color: var(--muted); border: 1px dashed var(--line); border-radius: 12px; }}
</style>
</head>
<body>
<main>
  <div>
    <h1>Human Handwriting Verification Sheet</h1>
    <p class="sub">Inspect the raw ink strokes first before favoring any suggested place or surname. Compare uncertain letters against known words on the same handwritten line.</p>
  </div>
  {body}
</main>
</body>
</html>
"""


def cmd_sheet(args: argparse.Namespace) -> int:
    items = list_items(status=args.status)
    cdir = crops_dir()
    out_path = safe_path(args.out) if args.out else safe_path(coord_dir() / "uncertain-review.html")
    write_new(out_path, render_verification_html(items, cdir).encode("utf-8"))
    print(f"Wrote verification sheet ({len(items)} items) -> {out_path}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    add_workspace_arg(p)
    p.add_argument("--queue-dir", help="Override <workspace>/tool-state/handwriting-queue")
    sub = p.add_subparsers(dest="action", required=True)

    a = sub.add_parser("add", help="flag an uncertain handwritten word/place for human verification")
    a.add_argument("source_id", help="source/scan ID (e.g. VR12)")
    a.add_argument("path", help="path to the scan image (absolute, relative to cwd, or relative to workspace)")
    a.add_argument("--line", required=True, help="transcribed line containing [?word], [a|b], or [illegible]")
    a.add_argument("--readings", help="pipe-separated competing readings, e.g. 'Kampen|Kemp'")
    a.add_argument("--box", help="optional crop box 'x,y,w,h' (normalized 0..1 or pixels) to auto-crop word + line")
    a.add_argument("--note", help="context on the ink ambiguity or local abbreviation")
    a.add_argument("--who", help="agent/thread identifier")

    a = sub.add_parser("list", help="list flagged uncertain-handwriting items")
    a.add_argument("--status", choices=["open", "resolved", "all"], default="open")
    a.add_argument("--json", action="store_true")

    a = sub.add_parser("resolve", help="record the human-verified reading for a flagged item")
    a.add_argument("item_id", help="queue ID (e.g. U001)")
    a.add_argument("--reading", required=True, help="verified reading (or '[illegible]' if unreadable)")
    a.add_argument("--verdict", choices=["confirmed", "alternate", "still-illegible"], default="confirmed")
    a.add_argument("--by", default="owner", help="human verifier label")
    a.add_argument("--note", help="paleographic notes")

    a = sub.add_parser("sheet", help="generate a self-contained HTML review sheet with cropped word + line images")
    a.add_argument("--status", choices=["open", "resolved", "all"], default="open")
    a.add_argument("--out", help="output HTML path (defaults to <queue-dir>/uncertain-review.html)")

    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    global _ARGS
    args = parser.parse_args(argv)
    _ARGS = args
    handlers = {
        "add": cmd_add,
        "list": cmd_list,
        "resolve": cmd_resolve,
        "sheet": cmd_sheet,
    }
    try:
        return handlers[args.action](args)
    except (OSError, ValueError) as err:
        print(f"ERROR: {err}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
