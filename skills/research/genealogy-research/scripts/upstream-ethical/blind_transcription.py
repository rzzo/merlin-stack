#!/usr/bin/env python3
"""Prepare and compare independent, metadata-stripped transcription passes.

Adapted from starl3xx/ethical-genealogy-agent-kit at 30c3b2107a5716f774829b099ccde2a21cf7419a
(tools/coord.py blind-review workflow). MIT License; see references/upstream-ethical/LICENSE.
"""
from __future__ import annotations

import argparse
import difflib
import json
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

sys.dont_write_bytecode = True
from research_io import add_workspace_arg, encode_png, load_image, new_file, safe_path, sha256, state_dir, write_new


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def save(path, data):
    write_new(path, (json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))


def prepare(args):
    src = Path(args.image).expanduser().resolve()
    if not src.is_file():
        raise ValueError(f"Image not found: {src}")
    bid = "B" + uuid.uuid4().hex[:10]
    root = state_dir(args, "blind-transcription", args.state_dir)
    review = safe_path(args.out_dir) if args.out_dir else safe_path(root / "review" / bid)
    key = new_file(args.key) if args.key else new_file(root / "private" / f"{bid}-key.json")
    if key == review or review in key.parents:
        raise ValueError("Keep the private key outside the reviewer directory")
    if review.exists() and (not review.is_dir() or any(review.iterdir())):
        raise ValueError(f"Reviewer directory must be new or empty: {review}")
    first = ""
    if args.first_pass:
        first = Path(args.first_pass).expanduser().read_text(encoding="utf-8")
    original_hash = sha256(src)
    # Re-encode pixels only: removes EXIF, comments, text chunks, and trailing data.
    pixels = load_image(src, args.page)
    data = encode_png(*pixels)
    if sha256(src) != original_hash:
        raise ValueError("Source changed during preparation")
    review.mkdir(parents=True, exist_ok=True)
    neutral = write_new(review / "01.png", data)
    prompt = write_new(review / "instructions.txt", (
        "Transcribe only what is visible in 01.png. Preserve original spelling and line breaks.\n"
        "Mark uncertainty as [word?], [a / b], or [illegible]. Do not infer missing text.\n"
    ).encode("utf-8"))
    save(key, {
        "id": bid, "source_id": args.source_id, "original_image": str(src),
        "original_sha256": original_hash, "page": args.page,
        "review_image": str(neutral), "review_sha256": sha256(neutral),
        "first_pass": first, "first_reader": args.first_reader or "",
        "created_at": now(),
    })
    print(json.dumps({"id": bid, "review_image": str(neutral), "instructions": str(prompt),
                      "private_key": str(key)}, indent=2))
    return 0


def compare(args):
    key_path = Path(args.key).expanduser().resolve()
    key = json.loads(key_path.read_text(encoding="utf-8"))
    second = Path(args.second_pass).expanduser().read_text(encoding="utf-8")
    if not second.strip():
        raise ValueError("Second-pass transcription is empty")
    review = Path(key["review_image"])
    if sha256(review) != key["review_sha256"]:
        raise ValueError("Review image changed after preparation")
    original = Path(key["original_image"])
    if not original.is_file() or sha256(original) != key["original_sha256"]:
        raise ValueError("Original image is missing or changed after preparation")
    if key.get("first_reader") and args.reviewer.strip().casefold() == key["first_reader"].strip().casefold():
        raise ValueError("Use an independent reviewer, different from the first reader")
    first = key.get("first_pass", "")
    a, b = first.split(), second.split()
    differences = []
    for tag, i, j, k, l in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag != "equal":
            differences.append({"change": tag, "first_pass": " ".join(a[i:j]), "second_pass": " ".join(b[k:l])})
    if not first.strip():
        status = "no_first_pass"
    else:
        status = "identical_words" if not differences else "differences"
    result = {
        "id": key["id"], "source_id": key["source_id"], "reviewer": args.reviewer,
        "status": status, "verdict": args.verdict, "notes": args.notes or "",
        "first_pass": first, "second_pass": second, "differences": differences,
        "recorded_at": now(),
        "note": "Agreement on a transcription does not by itself raise the grade of a genealogical link.",
    }
    out = Path(args.output) if args.output else key_path.with_name(f"{key['id']}-result.json")
    out = safe_path(out)
    if out == review.parent or review.parent in out.parents:
        raise ValueError("Keep comparison results outside the reviewer directory")
    save(out, result)
    print(json.dumps({"output": str(out), "status": status, "differences": len(differences)}, indent=2))
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    add_workspace_arg(p)
    p.add_argument("--state-dir", help="Override <workspace>/tool-state/blind-transcription")
    sub = p.add_subparsers(dest="command", required=True)
    a = sub.add_parser("prepare", help="Create a neutral, metadata-free image for an independent reader")
    a.add_argument("image")
    a.add_argument("--source-id", required=True)
    a.add_argument("--first-pass", help="Text file containing the first transcription; stored only in the private key")
    a.add_argument("--first-reader", help="Label of the first reader")
    a.add_argument("--page", type=int, default=1, help="1-based PDF page (PDF input only)")
    a.add_argument("--out-dir", help="New or empty directory to give to the independent reviewer")
    a.add_argument("--key", help="Private mapping file, outside the reviewer directory")
    a = sub.add_parser("compare", help="Compare a frozen second transcription with the first pass")
    a.add_argument("--key", required=True)
    a.add_argument("--second-pass", required=True, help="Text file containing the independent transcription")
    a.add_argument("--reviewer", required=True)
    a.add_argument("--verdict", choices=["pending", "agreed", "disagreed", "inconclusive"], default="pending")
    a.add_argument("--notes")
    a.add_argument("--output", help="New result file (default: beside the private key)")
    args = p.parse_args(argv)
    try:
        if args.command == "prepare" and args.page < 1:
            raise ValueError("--page must be at least 1")
        return prepare(args) if args.command == "prepare" else compare(args)
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
