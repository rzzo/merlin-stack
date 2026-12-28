#!/usr/bin/env python3
"""Search Harvard AmericanStories and Library of Congress Sanborn and Internet Archive mirrors.

Adapted from starl3xx/ethical-genealogy-agent-kit at 30c3b2107a5716f774829b099ccde2a21cf7419a
(skills/library-of-congress-ethical-access/scripts/loc_archive_cli.py). MIT License; see references/upstream-ethical/LICENSE.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sys
import tarfile
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True
from research_io import add_workspace_arg, new_file, safe_path, state_dir, write_new

VERSION = "1.0.0"


DEFAULT_UA = (
    f"LoCArchiveEthicalCLI/{VERSION} "
    "(+https://github.com/starl3xx/ethical-genealogy-agent-kit; non-commercial research)"
)


SANBORN_S3_BASE = "https://loc-sanborn-maps.s3.us-west-2.amazonaws.com"


IA_ADV_SEARCH = "https://archive.org/advancedsearch.php"


IA_FTS_SEARCH = "https://ia800100.us.archive.org/fulltext/inside.php"


HF_AMERICAN_STORIES_API = (
    "https://huggingface.co/api/datasets/dell-research-harvard/AmericanStories/tree/main"
)


HF_AMERICAN_STORIES_RESOLVE = (
    "https://huggingface.co/datasets/dell-research-harvard/AmericanStories/resolve/main"
)


MIN_HOST_GAP_SECONDS: dict[str, float] = {
    "www.loc.gov": 5.0,
    "loc.gov": 5.0,
    "tile.loc.gov": 2.0,
    "lx2.loc.gov": 1.5,
    "id.loc.gov": 1.0,
    "data.labs.loc.gov": 1.0,
    "api.dp.la": 1.0,
    "archive.org": 1.5,
    "huggingface.co": 1.0,
}


BREAKER_COOLDOWN_SECONDS = 3600  # 1 hour, matching LoC documented lockout window


class EthicalAccessError(RuntimeError):
    """Raised when an ethical guardrail or Cloudflare circuit breaker blocks a request."""


class CircuitBreakerOpenError(EthicalAccessError):
    """Raised when a host has tripped a Cloudflare/WAF/429 circuit breaker."""


class PoliteHttpClient:
    """Rate-limited stdlib HTTP client with a Cloudflare/429 circuit breaker."""

    def __init__(
        self,
        cache_dir: Path,
        default_ua: str = DEFAULT_UA,
        loc_user_agent: str | None = None,
        min_gap_override: float | None = None,
        sleep_fn=time.sleep,
        now_fn=time.time,
        opener=urllib.request.urlopen,
    ) -> None:
        self.cache_dir = cache_dir
        self.state_path = cache_dir / "rate_state.json"
        self.default_ua = default_ua
        self.loc_user_agent = loc_user_agent
        self.min_gap_override = min_gap_override
        self._sleep = sleep_fn
        self._now = now_fn
        self._opener = opener

    def _load_state(self) -> dict[str, Any]:
        if not self.state_path.is_file():
            return {"hosts": {}}
        try:
            data = json.loads(self.state_path.read_text(encoding="utf-8"))
            if isinstance(data, dict) and isinstance(data.get("hosts"), dict):
                return data
        except Exception:
            pass
        return {"hosts": {}}

    def _save_state(self, state: dict[str, Any]) -> None:
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        tmp = self.state_path.with_suffix(".tmp")
        tmp.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        tmp.replace(self.state_path)

    def host_status(self) -> dict[str, Any]:
        state = self._load_state()
        now = self._now()
        out: dict[str, Any] = {}
        for host, info in sorted(state.get("hosts", {}).items()):
            until = float(info.get("breaker_until", 0) or 0)
            out[host] = {
                "status": "BREAKER_OPEN" if until > now else "open",
                "cooldown_remaining_s": max(0, int(until - now)),
                "reason": info.get("breaker_reason") if until > now else None,
                "last_request_ts": info.get("last_ts"),
            }
        return out

    def clear_breaker(self, host: str) -> None:
        state = self._load_state()
        if host in state.get("hosts", {}):
            state["hosts"][host]["breaker_until"] = 0
            state["hosts"][host]["breaker_reason"] = None
            self._save_state(state)

    def _trip_breaker(self, host: str, reason: str, cooldown_s: int = BREAKER_COOLDOWN_SECONDS) -> None:
        state = self._load_state()
        hosts = state.setdefault("hosts", {})
        entry = hosts.setdefault(host, {})
        entry["breaker_until"] = self._now() + cooldown_s
        entry["breaker_reason"] = reason
        entry["last_ts"] = self._now()
        self._save_state(state)

    def _check_and_pace(self, host: str) -> None:
        state = self._load_state()
        hosts = state.setdefault("hosts", {})
        entry = hosts.setdefault(host, {})
        now = self._now()
        until = float(entry.get("breaker_until", 0) or 0)
        if until > now:
            rem = int(until - now)
            reason = entry.get("breaker_reason") or "Cloudflare/rate-limit challenge"
            raise CircuitBreakerOpenError(
                f"Circuit breaker OPEN for {host} ({rem}s remaining): {reason}. "
                "Do not attempt to bypass Cloudflare/WAF challenges. "
                "Use official open endpoints (sanborn, ia-loc, american-stories) "
                "or wait until cooldown expires."
            )

        gap = self.min_gap_override
        if gap is None:
            gap = MIN_HOST_GAP_SECONDS.get(host, 1.0)
        last_ts = float(entry.get("last_ts", 0) or 0)
        wait_s = (last_ts + gap) - now
        if wait_s > 0:
            self._sleep(wait_s)
        entry["last_ts"] = self._now()
        self._save_state(state)

    @staticmethod
    def is_cloudflare_challenge(status: int, headers: dict[str, str], body_snippet: bytes) -> bool:
        h_lower = {k.lower(): v for k, v in headers.items()}
        if h_lower.get("cf-mitigated", "").lower() == "challenge":
            return True
        if status in (403, 503):
            text = body_snippet[:2048].decode("utf-8", errors="ignore").lower()
            markers = (
                "<title>just a moment...</title>",
                "cf-turnstile",
                "challenge-platform",
                "enable javascript and cookies to continue",
                "checking your browser",
            )
            if any(m in text for m in markers):
                return True
        return False

    def fetch(
        self,
        url: str,
        *,
        headers: dict[str, str] | None = None,
        timeout: int = 30,
        use_loc_ua: bool = False,
        max_bytes: int | None = None,
    ) -> tuple[int, dict[str, str], bytes]:
        parsed = urllib.parse.urlparse(url)
        host = (parsed.hostname or "").lower()
        if not host:
            raise ValueError(f"Invalid URL: {url}")

        if host in ("www.loc.gov", "loc.gov"):
            if not self.loc_user_agent:
                raise EthicalAccessError(
                    "Direct www.loc.gov requests are disabled until LOC_USER_AGENT is set "
                    "in your environment or .env file after receiving a Library of Congress "
                    "User-Agent allowlist exception via https://ask.loc.gov/dataservices. "
                    "In the meantime, use open zero-Cloudflare subcommands: "
                    "sanborn, ia-loc, american-stories."
                )
            use_loc_ua = True

        self._check_and_pace(host)

        req_headers = {"User-Agent": self.loc_user_agent if (use_loc_ua and self.loc_user_agent) else self.default_ua}
        if headers:
            req_headers.update(headers)

        req = urllib.request.Request(url, headers=req_headers)
        for attempt in range(2):
            try:
                with self._opener(req, timeout=timeout) as resp:
                    status = getattr(resp, "status", 200)
                    resp_headers = dict(resp.headers.items())
                    body = resp.read(max_bytes) if max_bytes is not None else resp.read()
                    if self.is_cloudflare_challenge(status, resp_headers, body):
                        self._trip_breaker(host, f"Cloudflare challenge (HTTP {status})")
                        raise CircuitBreakerOpenError(
                            f"Cloudflare challenge encountered on {host} (HTTP {status}). "
                            "Tripped 1-hour circuit breaker; stopping cleanly."
                        )
                    return status, resp_headers, body
            except urllib.error.HTTPError as e:
                try:
                    resp_headers = dict(e.headers.items()) if e.headers else {}
                    snippet = e.read(4096) if hasattr(e, "read") else b""
                finally:
                    e.close()
                if e.code == 429:
                    retry_after = int(resp_headers.get("Retry-After", BREAKER_COOLDOWN_SECONDS) or BREAKER_COOLDOWN_SECONDS)
                    self._trip_breaker(host, f"HTTP 429 Too Many Requests", max(retry_after, 300))
                    raise CircuitBreakerOpenError(
                        f"HTTP 429 rate-limit received from {host}. Tripped circuit breaker; stopping cleanly."
                    ) from e
                if self.is_cloudflare_challenge(e.code, resp_headers, snippet):
                    self._trip_breaker(host, f"Cloudflare challenge (HTTP {e.code})")
                    raise CircuitBreakerOpenError(
                        f"Cloudflare challenge encountered on {host} (HTTP {e.code}). "
                        "Tripped 1-hour circuit breaker; stopping cleanly. "
                        "If you have not requested a User-Agent exception yet, apply at "
                        "https://ask.loc.gov/dataservices."
                    ) from e
                if e.code == 503 and attempt == 0:
                    delay = 6.0
                    try:
                        ra = resp_headers.get("Retry-After")
                        if ra and str(ra).strip().isdigit():
                            delay = min(max(float(ra), 2.0), 30.0)
                    except ValueError:
                        pass
                    self._sleep(delay)
                    continue
                raise
        raise RuntimeError(f"Unexpected retry loop exit for {url}")

    def download_file(
        self,
        url: str,
        dest: Path,
        *,
        headers: dict[str, str] | None = None,
        timeout: int = 60,
        verify_image: bool = False,
        use_loc_ua: bool = False,
    ) -> dict[str, Any]:
        parsed = urllib.parse.urlparse(url)
        host = (parsed.hostname or "").lower()
        if host in ("www.loc.gov", "loc.gov") and not self.loc_user_agent:
            raise EthicalAccessError("Direct www.loc.gov downloads require LOC_USER_AGENT.")
        self._check_and_pace(host)

        req_headers = {"User-Agent": self.loc_user_agent if (use_loc_ua and self.loc_user_agent) else self.default_ua}
        if headers:
            req_headers.update(headers)

        dest = safe_path(dest)
        if dest.exists() and not dest.is_relative_to(self.cache_dir.resolve()):
            raise ValueError(f"Refusing to overwrite existing file: {dest}")
        dest.parent.mkdir(parents=True, exist_ok=True)
        tmp = dest.with_suffix(dest.suffix + ".part")
        if tmp.exists():
            raise ValueError(f"Partial download already exists: {tmp}")
        req = urllib.request.Request(url, headers=req_headers)
        first_chunk = b""
        total = 0
        try:
            with self._opener(req, timeout=timeout) as resp:
                status = getattr(resp, "status", 200)
                resp_headers = dict(resp.headers.items())
                with open(tmp, "wb") as out_f:
                    while True:
                        chunk = resp.read(65536)
                        if not chunk:
                            break
                        if not first_chunk:
                            first_chunk = chunk[:4096]
                            if self.is_cloudflare_challenge(status, resp_headers, first_chunk):
                                tmp.unlink(missing_ok=True)
                                self._trip_breaker(host, f"Cloudflare challenge (HTTP {status})")
                                raise CircuitBreakerOpenError(
                                    f"Cloudflare challenge encountered on {host} while downloading."
                                )
                        out_f.write(chunk)
                        total += len(chunk)
        except urllib.error.HTTPError as e:
            tmp.unlink(missing_ok=True)
            try:
                resp_headers = dict(e.headers.items()) if e.headers else {}
                snippet = e.read(4096) if hasattr(e, "read") else b""
            finally:
                e.close()
            if e.code == 429 or self.is_cloudflare_challenge(e.code, resp_headers, snippet):
                self._trip_breaker(host, f"HTTP {e.code} challenge/rate-limit")
                raise CircuitBreakerOpenError(
                    f"Challenge or rate limit (HTTP {e.code}) on {host}; tripped circuit breaker."
                ) from e
            raise
        except Exception:
            tmp.unlink(missing_ok=True)
            raise

        if verify_image and not is_valid_image_magic(first_chunk):
            tmp.unlink(missing_ok=True)
            raise RuntimeError(
                f"Downloaded payload from {url} failed image magic-byte check "
                f"(first bytes: {first_chunk[:16]!r}); refused to save corrupt/HTML file."
            )

        tmp.replace(dest)
        return {"path": str(dest), "bytes": total, "url": url}


def is_valid_image_magic(data: bytes) -> bool:
    return (
        data.startswith(b"\xff\xd8\xff")  # JPEG
        or data.startswith(b"\x89PNG\r\n\x1a\n")  # PNG
        or data.startswith((b"GIF87a", b"GIF89a"))  # GIF
        or (data.startswith(b"RIFF") and data[8:12] == b"WEBP")  # WebP
        or data.startswith((b"II*\x00", b"MM\x00*"))  # TIFF
    )


def extract_year(text: str | None) -> int | None:
    if not text:
        return None
    m = re.search(r"\b(1[5-9]\d{2}|20\d{2})\b", str(text))
    return int(m.group(1)) if m else None


def year_in_range(date_text: str | None, y_from: int | None, y_to: int | None) -> bool:
    if y_from is None and y_to is None:
        return True
    y = extract_year(date_text)
    if y is None:
        return False
    if y_from is not None and y < y_from:
        return False
    if y_to is not None and y > y_to:
        return False
    return True


def ensure_cached_csv(
    client: PoliteHttpClient, url: str, cache_name: str, refresh: bool = False
) -> Path:
    dest = client.cache_dir / cache_name
    if dest.is_file() and dest.stat().st_size > 0 and not refresh:
        return dest
    client.download_file(url, dest, timeout=180)
    return dest


def extract_sanborn_id(item_url: str) -> str:
    m = re.search(r"(sanborn[0-9A-Za-z_]+)", item_url or "")
    return m.group(1) if m else ""


def list_sanborn_s3_sheets(client: PoliteHttpClient, state: str, sanborn_id: str) -> list[dict[str, Any]]:
    prefix = f"maps-by-state/{state}/data/{sanborn_id}_"
    qs = urllib.parse.urlencode({"list-type": "2", "prefix": prefix, "max-keys": "1000"})
    url = f"{SANBORN_S3_BASE}/?{qs}"
    _, _, body = client.fetch(url, timeout=20)
    root = ET.fromstring(body)
    ns = {"s3": "http://s3.amazonaws.com/doc/2006-03-01/"}
    sheets: list[dict[str, Any]] = []
    for c in root.findall("s3:Contents", ns):
        key = c.findtext("s3:Key", "", ns)
        size = int(c.findtext("s3:Size", "0", ns) or 0)
        if not key.lower().endswith((".jpg", ".jpeg", ".png")):
            continue
        encoded_key = urllib.parse.quote(key, safe="/")
        sheets.append(
            {
                "key": key,
                "filename": Path(key).name,
                "bytes": size,
                "url": f"{SANBORN_S3_BASE}/{encoded_key}",
            }
        )
    # Sort naturally by trailing sheet number (_1.jpg, _2.jpg, ..., _10.jpg)
    def sort_key(item: dict[str, Any]) -> tuple[int, str]:
        m = re.search(r"_(\d+)\.[a-z]+$", item["filename"].lower())
        return (int(m.group(1)) if m else 999999, item["filename"])

    sheets.sort(key=sort_key)
    return sheets


def cmd_sanborn(args: argparse.Namespace, client: PoliteHttpClient) -> dict[str, Any]:
    if args.list_sheets:
        if not args.state:
            raise ValueError("--list-sheets requires --state (e.g., --state Iowa)")
        sheets = list_sanborn_s3_sheets(client, args.state, args.list_sheets)
        downloaded: list[dict[str, Any]] = []
        if args.download_dir:
            out_dir = Path(args.download_dir).expanduser().resolve()
            targets = sheets[: args.max_sheets] if args.max_sheets else sheets
            for sh in targets:
                res = client.download_file(
                    sh["url"], out_dir / sh["filename"], verify_image=True, timeout=60
                )
                downloaded.append(res)
        return {
            "source": "LoC Sanborn Maps AWS Open Data S3 (s3://loc-sanborn-maps)",
            "sanborn_id": args.list_sheets,
            "state": args.state,
            "sheet_count": len(sheets),
            "sheets": sheets,
            "downloaded": downloaded,
        }

    csv_path = ensure_cached_csv(
        client,
        f"{SANBORN_S3_BASE}/metadata.csv",
        "sanborn_metadata.csv",
        refresh=args.refresh_cache,
    )
    state_q = (args.state or "").strip().lower()
    city_q = (args.city or "").strip().lower()
    county_q = (args.county or "").strip().lower()
    text_q = (args.query or "").strip().lower()

    matches: list[dict[str, Any]] = []
    total_scanned = 0
    with open(csv_path, "r", encoding="utf-8", errors="replace", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            total_scanned += 1
            st_val = (row.get("State_text") or row.get("State_Region") or "").strip()
            ct_val = (row.get("City_text") or "").strip()
            co_val = (row.get("County_text") or row.get("County") or "").strip()
            title = (row.get("Title") or "").strip()
            dt = (row.get("Date") or "").strip()
            if state_q and state_q not in st_val.lower():
                continue
            if city_q and city_q not in ct_val.lower() and city_q not in title.lower():
                continue
            if county_q and county_q not in co_val.lower() and county_q not in title.lower():
                continue
            if not year_in_range(dt, args.year_from, args.year_to):
                continue
            if text_q:
                blob = " ".join(
                    [title, st_val, ct_val, co_val, row.get("Notes") or "", row.get("Location_text") or ""]
                ).lower()
                if text_q not in blob:
                    continue
            sid = extract_sanborn_id(row.get("Id") or "")
            matches.append(
                {
                    "sanborn_id": sid,
                    "title": title,
                    "date": dt,
                    "city": ct_val,
                    "county": co_val,
                    "state": st_val,
                    "sheets": int(float(row["Number_of_files"])) if row.get("Number_of_files") else None,
                    "coordinates": row.get("Coordinates") or None,
                    "loc_url": (row.get("Id") or "").replace("http://", "https://"),
                    "s3_prefix": f"{SANBORN_S3_BASE}/maps-by-state/{st_val}/data/{sid}_" if (sid and st_val) else None,
                    "notes": row.get("Notes") or "",
                }
            )

    matches.sort(key=lambda r: (r["date"] or "9999", r["city"], r["sanborn_id"]))
    return {
        "source": "LoC Sanborn Maps AWS Open Data S3 (s3://loc-sanborn-maps)",
        "cache_path": str(csv_path),
        "total_scanned": total_scanned,
        "total_matches": len(matches),
        "results": matches[: args.limit],
    }


def cmd_ia_loc(args: argparse.Namespace, client: PoliteHttpClient) -> dict[str, Any]:
    if args.fulltext_item:
        if not args.query:
            raise ValueError("--fulltext-item requires --query")
        qs = urllib.parse.urlencode({"item_id": args.fulltext_item, "q": args.query})
        url = f"{IA_FTS_SEARCH}?{qs}"
        _, _, body = client.fetch(url, timeout=25)
        raw = body.decode("utf-8", errors="replace").strip()
        # Handle optional JSONP wrapper
        if raw.startswith("reply(") and raw.endswith(")"):
            raw = raw[6:-1]
        data = json.loads(raw)
        matches = []
        for m in data.get("matches", [])[: args.limit]:
            par = m.get("par", [{}])
            page_num = par[0].get("page") if par else None
            matches.append(
                {
                    "page": page_num,
                    "text": re.sub(r"<[^>]+>", "", m.get("text", "")).strip(),
                    "viewer_url": (
                        f"https://archive.org/details/{args.fulltext_item}/page/n{page_num}/mode/2up"
                        if page_num is not None
                        else f"https://archive.org/details/{args.fulltext_item}"
                    ),
                }
            )
        return {
            "source": "Internet Archive Full-Text Inside-Book Search",
            "identifier": args.fulltext_item,
            "query": args.query,
            "total_matches": len(data.get("matches", [])),
            "matches": matches,
        }

    parts = ["collection:library_of_congress"]
    if args.query:
        parts.append(f"({args.query})")
    if args.mediatype:
        parts.append(f"mediatype:{args.mediatype}")
    if args.year_from or args.year_to:
        yf = args.year_from or 1600
        yt = args.year_to or 2030
        parts.append(f"year:[{yf} TO {yt}]")
    q_expr = " AND ".join(parts)

    params = [
        ("q", q_expr),
        ("fl[]", "identifier"),
        ("fl[]", "title"),
        ("fl[]", "creator"),
        ("fl[]", "year"),
        ("fl[]", "mediatype"),
        ("fl[]", "subject"),
        ("rows", str(args.limit)),
        ("page", str(args.page)),
        ("output", "json"),
    ]
    url = f"{IA_ADV_SEARCH}?{urllib.parse.urlencode(params)}"
    _, _, body = client.fetch(url, timeout=25)
    resp = json.loads(body.decode("utf-8")).get("response", {})
    docs = []
    for d in resp.get("docs", []):
        ident = d.get("identifier", "")
        docs.append(
            {
                "identifier": ident,
                "title": d.get("title"),
                "creator": d.get("creator"),
                "year": d.get("year"),
                "mediatype": d.get("mediatype"),
                "url": f"https://archive.org/details/{ident}" if ident else None,
            }
        )
    return {
        "source": "Internet Archive collection:library_of_congress",
        "query": q_expr,
        "total_found": resp.get("numFound", 0),
        "results": docs,
    }


def american_stories_page_meta(page: dict[str, Any], member_name: str) -> dict[str, Any]:
    """Page metadata from an AmericanStories scan file.

    `lccn` is an object (title, lccn, state), the date sits under `edition`,
    and `page_number` is often "na" (the filename then carries `_p<N>_`).
    """
    info = page.get("lccn")
    if not isinstance(info, dict):
        info = {"lccn": info}
    edition = page.get("edition")
    if not isinstance(edition, dict):
        edition = {"edition": edition}
    page_no = page.get("page_number")
    if page_no in (None, "", "na"):
        m = re.search(r"_p(\d+)_", member_name)
        page_no = int(m.group(1)) if m else None
    return {
        "date": edition.get("date") or page.get("date"),
        "newspaper": str(page.get("newspaper_name") or info.get("title") or info.get("lccn") or ""),
        "lccn": info.get("lccn"),
        "page": page_no,
        "edition": edition.get("edition"),
    }


def cmd_american_stories(
    args: argparse.Namespace, client: PoliteHttpClient, config: dict[str, str]
) -> dict[str, Any]:
    headers = None
    if args.list_years or not args.year:
        _, _, body = client.fetch(HF_AMERICAN_STORIES_API, headers=headers, timeout=25)
        items = json.loads(body.decode("utf-8"))
        years = []
        for x in items:
            m = re.match(r"^faro_(\d{4})\.tar\.gz$", x.get("path", ""))
            if m:
                yr = int(m.group(1))
                if args.year_from and yr < args.year_from:
                    continue
                if args.year_to and yr > args.year_to:
                    continue
                years.append(
                    {
                        "year": yr,
                        "file": x["path"],
                        "size_mib": round(x.get("size", 0) / (1024 * 1024), 1),
                        "url": f"{HF_AMERICAN_STORIES_RESOLVE}/{x['path']}",
                    }
                )
        years.sort(key=lambda r: r["year"])
        return {
            "source": "Harvard AmericanStories (Hugging Face, CC-BY-4.0, Chronicling America OCR)",
            "count": len(years),
            "years": years,
        }

    fname = f"faro_{args.year}.tar.gz"
    tar_dir = client.cache_dir / "american_stories"
    tar_path = tar_dir / fname
    if not tar_path.is_file():
        if not args.download_year:
            raise ValueError(
                f"{fname} is not cached yet at {tar_path}. "
                "Re-run with --download-year to download this single year tarball "
                "(check size first with `american-stories --list-years`)."
            )
        client.download_file(
            f"{HF_AMERICAN_STORIES_RESOLVE}/{fname}", tar_path, headers=headers, timeout=600
        )

    if not args.query:
        return {
            "source": "Harvard AmericanStories",
            "year": args.year,
            "cached_tarball": str(tar_path),
            "size_mib": round(tar_path.stat().st_size / (1024 * 1024), 1),
        }

    tokens = [t.lower() for t in args.query.split() if t.strip()]
    paper_q = (args.newspaper or "").strip().lower()
    hits: list[dict[str, Any]] = []
    pages_scanned = 0

    with tarfile.open(tar_path, "r:gz") as tf:
        for member in tf:
            if not member.isfile() or not member.name.endswith(".json"):
                continue
            pages_scanned += 1
            fobj = tf.extractfile(member)
            if not fobj:
                continue
            try:
                page = json.loads(fobj.read().decode("utf-8", errors="replace"))
            except Exception:
                continue
            meta = american_stories_page_meta(page, member.name)
            if paper_q and paper_q not in f'{meta["newspaper"]} {meta["lccn"]}'.lower():
                continue
            # The dataset's key is "full articles" (with a space).
            for art in page.get("full articles", []) or []:
                headline = str(art.get("headline") or "")
                body_txt = str(art.get("article") or "")
                combined = (headline + " " + body_txt).lower()
                if all(tok in combined for tok in tokens):
                    hits.append(
                        {
                            **meta,
                            "headline": headline[:180],
                            "snippet": matching_snippet(body_txt, tokens),
                            "article_id": art.get("article_id"),
                        }
                    )
                    if len(hits) >= args.limit:
                        break
            if len(hits) >= args.limit:
                break

    return {
        "source": "Harvard AmericanStories (local cached tarball search)",
        "year": args.year,
        "query": args.query,
        "pages_scanned": pages_scanned,
        "returned": len(hits),
        "hits": hits,
    }


def matching_snippet(text: str, tokens: list[str]) -> str:
    low = text.lower()
    positions = [low.find(t) for t in tokens if low.find(t) >= 0]
    start = max(0, min(positions) - 120) if positions else 0
    return text[start:start + 400]


def cmd_sanborn_ia(args: argparse.Namespace, client: PoliteHttpClient) -> dict[str, Any]:
    terms = ["Sanborn"]
    for value in (args.city, args.state, args.query):
        if value:
            terms.append(value)
    copy = argparse.Namespace(**vars(args))
    copy.query = " ".join(terms)
    copy.fulltext_item = None
    copy.mediatype = None
    return cmd_ia_loc(copy, client)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    add_workspace_arg(p)
    p.add_argument("--cache-dir", help="Override <workspace>/tool-state/loc-mirrors")
    p.add_argument("--output", help="Write JSON to a new file instead of stdout")
    sub = p.add_subparsers(dest="command", required=True)
    sb = sub.add_parser("sanborn", help="Search & download Sanborn Maps from LoC AWS Open Data S3 (zero Cloudflare)")
    sb.add_argument("--state", help="State name (e.g., Iowa, 'New York', Pennsylvania)")
    sb.add_argument("--city", help="City/town substring")
    sb.add_argument("--county", help="County substring")
    sb.add_argument("--query", help="Free-text substring")
    sb.add_argument("--year-from", type=int)
    sb.add_argument("--year-to", type=int)
    sb.add_argument("--limit", type=int, default=20)
    sb.add_argument("--refresh-cache", action="store_true")
    sb.add_argument("--list-sheets", metavar="SANBORN_ID", help="List S3 sheet JPEGs for a sanborn_id (requires --state)")
    sb.add_argument("--download-dir", help="Download listed sheet JPEGs to this folder")
    sb.add_argument("--max-sheets", type=int, help="Cap number of sheets downloaded with --download-dir")
    ia = sub.add_parser("ia-loc", help="Search Internet Archive's Library of Congress mirror (166k+ items)")
    ia.add_argument("--query", help="Search expression or inside-book query")
    ia.add_argument("--mediatype", help="e.g., texts, image, audio")
    ia.add_argument("--year-from", type=int)
    ia.add_argument("--year-to", type=int)
    ia.add_argument("--limit", type=int, default=15)
    ia.add_argument("--page", type=int, default=1)
    ia.add_argument("--fulltext-item", help="Search inside a specific IA identifier via full-text OCR")
    am = sub.add_parser("american-stories", help="Browse/search Harvard AmericanStories (Chronicling America 1770-1964)")
    am.add_argument("--list-years", action="store_true", help="List available yearly tarballs and sizes")
    am.add_argument("--year", type=int, help="Target year (1770-1964)")
    am.add_argument("--year-from", type=int)
    am.add_argument("--year-to", type=int)
    am.add_argument("--download-year", action="store_true", help="Download the requested year tarball into local cache")
    am.add_argument("--query", help="Space-separated keywords to search inside the cached year tarball")
    am.add_argument("--newspaper", help="Optional newspaper name/LCCN substring filter")
    am.add_argument("--limit", type=int, default=20)

    sia = sub.add_parser("sanborn-ia", help="Search Internet Archive's Library of Congress mirror for Sanborn maps")
    sia.add_argument("--city")
    sia.add_argument("--state")
    sia.add_argument("--query")
    sia.add_argument("--year-from", type=int)
    sia.add_argument("--year-to", type=int)
    sia.add_argument("--limit", type=int, default=15)
    sia.add_argument("--page", type=int, default=1)
    return p


def main(argv=None) -> int:
    p = build_parser()
    args = p.parse_args(argv)
    try:
        if getattr(args, "limit", 1) < 1 or (getattr(args, "max_sheets", None) is not None and args.max_sheets < 1):
            raise ValueError("--limit and --max-sheets must be positive")
        if args.command == "sanborn" and args.download_dir and not args.list_sheets:
            raise ValueError("--download-dir requires --list-sheets")
        if args.command == "sanborn-ia" and not any((args.city, args.state, args.query)):
            raise ValueError("Provide --city, --state, or --query")
        output = new_file(args.output) if args.output else None
        csv.field_size_limit(min(sys.maxsize, 10_000_000))
        client = PoliteHttpClient(state_dir(args, "loc-mirrors", args.cache_dir))
        if args.command == "sanborn":
            data = cmd_sanborn(args, client)
        elif args.command == "sanborn-ia":
            data = cmd_sanborn_ia(args, client)
        elif args.command == "ia-loc":
            data = cmd_ia_loc(args, client)
        else:
            data = cmd_american_stories(args, client, {})
        rendered = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
        if output:
            write_new(output, rendered.encode("utf-8"))
        else:
            print(rendered, end="")
        return 0
    except Exception as e:
        print(json.dumps({"ok": False, "error_type": type(e).__name__, "error": str(e)}, indent=2), file=sys.stderr)
        return 2 if isinstance(e, EthicalAccessError) else 1


if __name__ == "__main__":
    sys.exit(main())
