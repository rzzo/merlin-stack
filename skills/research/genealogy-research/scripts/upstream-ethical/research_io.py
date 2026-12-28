#!/usr/bin/env python3
"""Local image helpers. PNG and binary PNM use only the Python standard library.
Other formats use optional Pillow, ffmpeg, or Poppler decoders."""
from __future__ import annotations

import hashlib
import os
import shutil
import struct
import subprocess
import tempfile
import zlib
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[2]
PNG_SIG = b"\x89PNG\r\n\x1a\n"


def workspace(override: str | None = None) -> Path:
    value = override or os.environ.get("GENEALOGY_WORKSPACE", "").strip()
    if value:
        return Path(value).expanduser().resolve()
    return (Path.cwd() / "genealogy-workspace").resolve()


def add_workspace_arg(parser) -> None:
    parser.add_argument(
        "--workspace",
        help="Private research workspace (default: GENEALOGY_WORKSPACE, "
        "else ./genealogy-workspace)",
    )


def safe_path(path: str | Path) -> Path:
    p = Path(path).expanduser().resolve()
    if p == SKILL_ROOT or SKILL_ROOT in p.parents:
        raise ValueError(f"Write research output outside the skill folder: {p}")
    return p


def state_dir(args, sub: str, override: str | None = None, create: bool = True) -> Path:
    p = safe_path(override) if override else safe_path(workspace(getattr(args, "workspace", None)) / "tool-state" / sub)
    if create:
        p.mkdir(parents=True, exist_ok=True)
    return p


def new_file(path: str | Path) -> Path:
    p = safe_path(path)
    if p.exists():
        raise ValueError(f"Refusing to overwrite existing file: {p}")
    return p


def write_new(path: str | Path, data: bytes) -> Path:
    p = new_file(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "xb") as f:
        f.write(data)
    return p


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def _chunk(kind: bytes, data: bytes) -> bytes:
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)


def encode_png(w: int, h: int, rgb: bytes) -> bytes:
    stride = w * 3
    raw = b"".join(b"\x00" + rgb[y * stride:(y + 1) * stride] for y in range(h))
    return (PNG_SIG + _chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + _chunk(b"IDAT", zlib.compress(raw, 6)) + _chunk(b"IEND", b""))


def _paeth(a: int, b: int, c: int) -> int:
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    return b if pb <= pc else c


def decode_png(raw: bytes) -> tuple[int, int, bytes]:
    if not raw.startswith(PNG_SIG):
        raise ValueError("Not a PNG image")
    pos = 8
    idat = bytearray()
    palette = b""
    ended = False
    header = None
    while pos + 12 <= len(raw):
        n = struct.unpack(">I", raw[pos:pos + 4])[0]
        kind = raw[pos + 4:pos + 8]
        end = pos + 12 + n
        if end > len(raw):
            raise ValueError("Truncated PNG")
        data = raw[pos + 8:pos + 8 + n]
        crc = struct.unpack(">I", raw[pos + 8 + n:end])[0]
        if zlib.crc32(kind + data) & 0xFFFFFFFF != crc:
            raise ValueError("Corrupt PNG chunk")
        if kind == b"IHDR":
            header = struct.unpack(">IIBBBBB", data)
        elif kind == b"PLTE":
            palette = data
        elif kind == b"IDAT":
            idat.extend(data)
        elif kind == b"IEND":
            ended = True
            break
        pos = end
    if not header or not ended:
        raise ValueError("Incomplete PNG")
    w, h, depth, color, _, _, interlace = header
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}.get(color)
    if not channels or depth not in (1, 2, 4, 8, 16) or interlace:
        raise ValueError("Unsupported PNG encoding; convert to a non-interlaced PNG")
    if w * h > 60_000_000:
        raise ValueError("Image is too large")
    data = zlib.decompress(bytes(idat))
    bits = channels * depth
    bpp = max(1, (bits + 7) // 8)
    stride = (w * bits + 7) // 8
    if len(data) < h * (stride + 1):
        raise ValueError("Truncated PNG pixel data")
    out = bytearray()
    prev = bytearray(stride)
    for y in range(h):
        off = y * (stride + 1)
        ft = data[off]
        row = bytearray(data[off + 1:off + 1 + stride])
        if ft == 1:
            for i in range(bpp, stride):
                row[i] = (row[i] + row[i - bpp]) & 255
        elif ft == 2:
            row = bytearray((row[i] + prev[i]) & 255 for i in range(stride))
        elif ft == 3:
            for i in range(stride):
                left = row[i - bpp] if i >= bpp else 0
                row[i] = (row[i] + ((left + prev[i]) >> 1)) & 255
        elif ft == 4:
            for i in range(stride):
                left = row[i - bpp] if i >= bpp else 0
                upper_left = prev[i - bpp] if i >= bpp else 0
                row[i] = (row[i] + _paeth(left, prev[i], upper_left)) & 255
        elif ft != 0:
            raise ValueError(f"Invalid PNG filter: {ft}")
        prev = row
        if color == 2 and depth == 8:
            out.extend(row)
            continue
        if depth == 8:
            samples = row
        elif depth == 16:
            samples = row[::2]
        else:
            mask = (1 << depth) - 1
            samples = [(row[(i * depth) // 8] >> (8 - depth - ((i * depth) % 8))) & mask for i in range(w)]
        for x in range(w):
            px = samples[x * channels:(x + 1) * channels]
            if color == 0:
                g = px[0] if depth >= 8 else round(px[0] * 255 / ((1 << depth) - 1))
                out.extend((g, g, g))
            elif color == 2:
                out.extend(px)
            elif color == 3:
                idx = px[0] * 3
                out.extend(palette[idx:idx + 3])
            else:
                alpha = px[-1]
                base = (px[0], px[0], px[0]) if color == 4 else px[:3]
                out.extend((v * alpha + 255 * (255 - alpha) + 127) // 255 for v in base)
    return w, h, bytes(out)


def decode_ppm(raw: bytes) -> tuple[int, int, bytes]:
    pos = 0
    tokens = []
    while len(tokens) < 4:
        while pos < len(raw) and raw[pos] in b" \t\r\n":
            pos += 1
        if pos < len(raw) and raw[pos] == 35:
            while pos < len(raw) and raw[pos] not in b"\r\n":
                pos += 1
            continue
        start = pos
        while pos < len(raw) and raw[pos] not in b" \t\r\n":
            pos += 1
        if start == pos:
            raise ValueError("Invalid PNM header")
        tokens.append(raw[start:pos])
    pos += 1
    magic, ws, hs, ms = tokens
    w, h, maximum = int(ws), int(hs), int(ms)
    if magic not in (b"P5", b"P6") or maximum != 255:
        raise ValueError("Only 8-bit binary P5/P6 PNM images are supported without Pillow")
    channels = 1 if magic == b"P5" else 3
    data = raw[pos:pos + w * h * channels]
    if len(data) != w * h * channels:
        raise ValueError("Truncated PNM image")
    if channels == 1:
        out = bytearray(w * h * 3)
        out[0::3] = data
        out[1::3] = data
        out[2::3] = data
        data = bytes(out)
    return w, h, data


def load_image(path: str | Path, page: int = 1) -> tuple[int, int, bytes]:
    p = Path(path).expanduser()
    raw = p.read_bytes()
    if raw.startswith(b"%PDF"):
        if not shutil.which("pdftoppm"):
            raise ValueError("PDF input requires the local pdftoppm command")
        with tempfile.TemporaryDirectory() as td:
            prefix = str(Path(td) / "page")
            subprocess.run(["pdftoppm", "-f", str(page), "-l", str(page), "-r", "200",
                            "-png", "-singlefile", str(p), prefix], check=True, capture_output=True)
            return load_image(prefix + ".png")
    if page != 1:
        raise ValueError("--page applies only to PDF input")
    try:
        from PIL import Image, ImageOps  # optional accelerator
    except ImportError:
        Image = None
    if Image is not None:
        import io
        with Image.open(io.BytesIO(raw)) as im:
            im = ImageOps.exif_transpose(im)
            if im.mode in ("RGBA", "LA") or "transparency" in im.info:
                rgba = im.convert("RGBA")
                bg = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
                im = Image.alpha_composite(bg, rgba)
            im = im.convert("RGB")
            return im.width, im.height, im.tobytes()
    if raw.startswith(PNG_SIG):
        return decode_png(raw)
    if raw[:2] in (b"P5", b"P6"):
        return decode_ppm(raw)
    if shutil.which("ffmpeg"):
        with tempfile.TemporaryDirectory() as td:
            dest = Path(td) / "decoded.ppm"
            subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-frames:v", "1",
                            "-pix_fmt", "rgb24", str(dest)], check=True, capture_output=True)
            return decode_ppm(dest.read_bytes())
    raise ValueError("Unsupported image format; convert to PNG or install Pillow or ffmpeg")


def crop(w: int, h: int, rgb: bytes, box: tuple[int, int, int, int]) -> tuple[int, int, bytes]:
    x0, y0, x1, y1 = box
    if not (0 <= x0 < x1 <= w and 0 <= y0 < y1 <= h):
        raise ValueError("Crop is outside the image")
    return x1 - x0, y1 - y0, b"".join(rgb[(y * w + x0) * 3:(y * w + x1) * 3] for y in range(y0, y1))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
