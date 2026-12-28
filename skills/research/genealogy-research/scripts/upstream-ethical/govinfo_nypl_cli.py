#!/usr/bin/env python3
"""Search GovInfo and NYPL Digital Collections.

Adapted from starl3xx/ethical-genealogy-agent-kit at 30c3b2107a5716f774829b099ccde2a21cf7419a
(tools/archive_apis.py). MIT License; see references/upstream-ethical/LICENSE.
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


DEFAULT_UA = f"EthicalGenealogyArchiveAPIs/{VERSION} (non-commercial research; stdlib-python)"


MIN_HOST_GAP: dict[str, float] = {
    "catalog.archives.gov": 2.0,
    "api.govinfo.gov": 1.5,
    "api.repo.nypl.org": 1.5,
    "api.europeana.eu": 1.5,
}


BREAKER_COOLDOWN_SECONDS = 3600


class ArchiveApiError(RuntimeError):
    """Raised on ethical guardrails, missing keys, or circuit-breaker trips."""


class CircuitBreakerOpenError(ArchiveApiError):
    """Raised when a host is cooling down after HTTP 403/429."""


def parse_dotenv_file(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not path.is_file():
        return values
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return values
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[7:].strip()
        if "=" not in line:
            continue
        key, val = line.split("=", 1)
        key, val = key.strip(), val.strip()
        if not key or not re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", key):
            continue
        if len(val) >= 2 and val[0] == val[-1] and val[0] in ("'", '"'):
            val = val[1:-1]
        values[key] = val
    return values


def redact_url(url: str) -> str:
    """Strip sensitive query params (wskey, api_key, token) from any logged URL."""
    parts = urllib.parse.urlsplit(url)
    if not parts.query:
        return url
    pairs = urllib.parse.parse_qsl(parts.query, keep_blank_values=True)
    safe = [
        (k, "REDACTED" if k.lower() in ("wskey", "api_key", "apikey", "token", "key") else v)
        for k, v in pairs
    ]
    return urllib.parse.urlunsplit(
        (parts.scheme, parts.netloc, parts.path, urllib.parse.urlencode(safe), parts.fragment)
    )


class PoliteApiClient:
    """Rate-limited, circuit-breaker-guarded stdlib HTTP JSON client."""

    def __init__(
        self,
        cache_dir: Path,
        transport: Any = None,
        clock: Any = None,
        sleeper: Any = None,
        cwd: Path | None = None,
    ) -> None:
        self.cache_dir = cache_dir
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.state_file = self.cache_dir / "host_state.json"
        self.transport = transport
        self.clock = clock or time.time
        self.sleeper = sleeper or time.sleep
        self.cwd = cwd or Path.cwd()

    def _read_state(self) -> dict[str, Any]:
        if not self.state_file.is_file():
            return {}
        try:
            data = json.loads(self.state_file.read_text(encoding="utf-8"))
            return data if isinstance(data, dict) else {}
        except (OSError, json.JSONDecodeError):
            return {}

    def _write_state(self, state: dict[str, Any]) -> None:
        tmp = self.state_file.with_suffix(".tmp")
        tmp.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
        tmp.replace(self.state_file)

    def check_breakers(self, host: str) -> None:
        state = self._read_state().get(host, {})
        blocked_until = float(state.get("blocked_until", 0) or 0)
        now = float(self.clock())
        if blocked_until > now:
            rem = int(blocked_until - now)
            reason = state.get("reason", "rate limit or access restriction")
            raise CircuitBreakerOpenError(
                f"Circuit breaker open for {host} ({rem}s left: {reason}). "
                f"Wait for cooldown or clear {self.state_file}."
            )

    def _pace(self, host: str) -> None:
        min_gap = MIN_HOST_GAP.get(host, 1.0)
        state = self._read_state()
        last = float(state.get(host, {}).get("last_request", 0) or 0)
        now = float(self.clock())
        wait = (last + min_gap) - now
        if wait > 0:
            self.sleeper(wait)
        state.setdefault(host, {})["last_request"] = float(self.clock())
        self._write_state(state)

    def _trip(self, host: str, reason: str, cooldown: int = BREAKER_COOLDOWN_SECONDS) -> None:
        state = self._read_state()
        entry = state.setdefault(host, {})
        entry["blocked_until"] = float(self.clock()) + cooldown
        entry["reason"] = reason
        self._write_state(state)

    def request_json(
        self,
        url: str,
        *,
        method: str = "GET",
        headers: dict[str, str] | None = None,
        json_body: dict[str, Any] | None = None,
        timeout: int = 30,
    ) -> dict[str, Any]:
        host = urllib.parse.urlsplit(url).hostname or ""
        self.check_breakers(host)
        self._pace(host)

        req_headers = {
            "User-Agent": DEFAULT_UA,
            "Accept": "application/json",
            **(headers or {}),
        }
        payload: bytes | None = None
        if json_body is not None:
            payload = json.dumps(json_body).encode("utf-8")
            req_headers.setdefault("Content-Type", "application/json")

        if self.transport is not None:
            status, resp_headers, body_bytes = self.transport(
                url, method=method, headers=req_headers, body=payload, timeout=timeout
            )
            return self._handle_response(host, url, status, resp_headers, body_bytes)

        req = urllib.request.Request(url, data=payload, headers=req_headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                status = getattr(resp, "status", 200)
                hdrs = {k.lower(): v for k, v in resp.headers.items()}
                body = resp.read()
                return self._handle_response(host, url, status, hdrs, body)
        except urllib.error.HTTPError as err:
            hdrs = {k.lower(): v for k, v in (err.headers.items() if err.headers else [])}
            body = err.read() if hasattr(err, "read") else b""
            return self._handle_response(host, url, err.code, hdrs, body)
        except urllib.error.URLError as err:
            raise ArchiveApiError(f"Network error contacting {host}: {err.reason}") from err

    def _handle_response(
        self,
        host: str,
        url: str,
        status: int,
        headers: dict[str, str],
        body: bytes,
    ) -> dict[str, Any]:
        norm_headers = {k.lower(): v for k, v in headers.items()}
        safe_url = redact_url(url)
        if status in (403, 429):
            cf = norm_headers.get("cf-mitigated", "")
            reason = (
                f"HTTP {status} ({cf or 'rate-limit/WAF'}) on {safe_url}"
            )
            retry_after = norm_headers.get("retry-after", "")
            cooldown = int(retry_after) if retry_after.isdigit() else BREAKER_COOLDOWN_SECONDS
            self._trip(host, reason, cooldown=max(60, cooldown))
            raise CircuitBreakerOpenError(
                f"{reason}. Tripped circuit breaker; never bypass challenges or limits."
            )
        if status == 401:
            raise ArchiveApiError(
                f"HTTP 401 Unauthorized on {safe_url}. Check your API key/token."
            )
        if status >= 400:
            snippet = body.decode("utf-8", errors="replace")[:220].strip()
            raise ArchiveApiError(f"HTTP {status} from {host} ({safe_url}): {snippet}")
        try:
            data = json.loads(body.decode("utf-8"))
        except json.JSONDecodeError as err:
            raise ArchiveApiError(f"Non-JSON response from {host} ({safe_url})") from err
        return data if isinstance(data, dict) else {"items": data}


def get_govinfo_key(config: dict[str, str], demo: bool = False) -> str:
    key = (config.get("GOVINFO_API_KEY") or config.get("DATA_GOV_API_KEY") or "").strip()
    if key:
        return key
    if demo:
        return "DEMO_KEY"
    raise ArchiveApiError(
        "GOVINFO_API_KEY (or DATA_GOV_API_KEY) is not set in the environment or the explicit --env-file. "
        "Get an instant free 40-char key at https://api.data.gov/signup/ "
        "(or pass --demo to test with the throttled DEMO_KEY)."
    )


def cmd_govinfo(args: argparse.Namespace, client: PoliteApiClient, config: dict[str, str]) -> dict[str, Any]:
    key = get_govinfo_key(config, demo=args.demo)
    query_parts = []
    if args.collection:
        query_parts.append(f"collection:{args.collection.upper()}")
    if args.query:
        query_parts.append(args.query)
    full_query = " ".join(query_parts).strip()
    if not full_query:
        raise ArchiveApiError("Provide --query (and optionally --collection PLAW|SERIALSET|STATUTE|CREC).")

    body = {
        "query": full_query,
        "pageSize": max(1, min(args.limit, 100)),
        "offsetMark": "*",
    }
    data = client.request_json(
        "https://api.govinfo.gov/search",
        method="POST",
        headers={"X-Api-Key": key},
        json_body=body,
    )
    items = []
    for r in data.get("results", []):
        if not isinstance(r, dict):
            continue
        items.append(
            {
                "packageId": r.get("packageId"),
                "granuleId": r.get("granuleId"),
                "title": r.get("title"),
                "collection": r.get("collectionCode"),
                "dateIssued": r.get("dateIssued"),
                "resultLink": r.get("resultLink"),
                "download": r.get("download"),
            }
        )
    return {
        "ok": True,
        "archive": "GovInfo",
        "using_demo_key": key == "DEMO_KEY",
        "query": full_query,
        "total": data.get("count"),
        "returned": len(items),
        "results": items,
    }


def cmd_govinfo_package(args: argparse.Namespace, client: PoliteApiClient, config: dict[str, str]) -> dict[str, Any]:
    key = get_govinfo_key(config, demo=args.demo)
    pkg = urllib.parse.quote(args.package_id.strip(), safe="")
    url = f"https://api.govinfo.gov/packages/{pkg}/summary"
    data = client.request_json(url, headers={"X-Api-Key": key})
    return {
        "ok": True,
        "archive": "GovInfo",
        "packageId": data.get("packageId", args.package_id),
        "title": data.get("title"),
        "collectionCode": data.get("collectionCode"),
        "dateIssued": data.get("dateIssued"),
        "pages": data.get("pages"),
        "download": data.get("download"),
        "detailsLink": data.get("detailsLink"),
    }


def cmd_nypl(args: argparse.Namespace, client: PoliteApiClient, config: dict[str, str]) -> dict[str, Any]:
    token = config.get("NYPL_API_TOKEN", "").strip()
    if not token:
        raise ArchiveApiError(
            "NYPL_API_TOKEN is not set in the environment or the explicit --env-file. Register for a free NYPL Digital "
            "Collections API token at https://api.repo.nypl.org/sign_up."
        )
    params: dict[str, Any] = {
        "q": args.query,
        "per_page": max(1, min(args.limit, 100)),
        "page": max(1, args.page),
    }
    if args.field:
        params["field"] = args.field
    qs = urllib.parse.urlencode(params)
    url = f"https://api.repo.nypl.org/api/v2/items/search?{qs}"
    data = client.request_json(url, headers={"Authorization": f'Token token="{token}"'})
    resp = data.get("nyplAPI", {}).get("response", {})
    raw_items = resp.get("result", [])
    if isinstance(raw_items, dict):
        raw_items = [raw_items]
    results = []
    for r in raw_items:
        if not isinstance(r, dict):
            continue
        uuid = r.get("uuid")
        results.append(
            {
                "uuid": uuid,
                "title": r.get("title"),
                "dateDigitized": r.get("dateDigitized"),
                "typeOfResource": r.get("typeOfResource"),
                "imageID": r.get("imageID"),
                "itemLink": r.get("itemLink")
                or (f"https://digitalcollections.nypl.org/items/{uuid}" if uuid else None),
            }
        )
    return {
        "ok": True,
        "archive": "NYPL Digital Collections",
        "query": args.query,
        "total": int(resp["numResults"]) if str(resp.get("numResults", "")).isdigit() else resp.get("numResults"),
        "returned": len(results),
        "results": results,
    }


def load_config(env_file=None):
    config = {}
    if env_file:
        path = Path(env_file).expanduser()
        if not path.is_file():
            raise ValueError(f"Environment file not found: {path}")
        config.update(parse_dotenv_file(path))
    for key in ("GOVINFO_API_KEY", "DATA_GOV_API_KEY", "NYPL_API_TOKEN"):
        if os.environ.get(key):
            config[key] = os.environ[key]
    return config


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    add_workspace_arg(p)
    p.add_argument("--env-file", help="Explicit private file containing API keys; process environment takes precedence")
    p.add_argument("--cache-dir", help="Override <workspace>/tool-state/govinfo-nypl")
    p.add_argument("--output", help="Write JSON to a new file instead of stdout")
    sub = p.add_subparsers(dest="command", required=True)
    a = sub.add_parser("govinfo", help="search GovInfo Private Laws (PLAW) & Congressional Serial Set")
    a.add_argument("--query", "-q", required=True, help="search terms (e.g. '\"John Doe\"' or 'pension relief')")
    a.add_argument("--collection", help="collection code: PLAW, SERIALSET, STATUTE, CREC, BILLS")
    a.add_argument("--limit", type=int, default=10)
    a.add_argument("--demo", action="store_true", help="use throttled DEMO_KEY if GOVINFO_API_KEY is unset")
    a = sub.add_parser("govinfo-package", help="fetch metadata & PDF/XML links for a GovInfo packageId")
    a.add_argument("package_id", help="e.g. STATUTE-60 or PLAW-109publ1")
    a.add_argument("--demo", action="store_true", help="use throttled DEMO_KEY if GOVINFO_API_KEY is unset")
    a = sub.add_parser("nypl", help="search NYPL Digital Collections API v2 (NYC directories, maps, photos)")
    a.add_argument("--query", "-q", required=True, help="search terms (e.g. 'Brooklyn city directory 1890')")
    a.add_argument("--field", help="optional metadata field filter (e.g. title, place, topic)")
    a.add_argument("--page", type=int, default=1)
    a.add_argument("--limit", type=int, default=10)
    return p


def main(argv=None, *, transport=None) -> int:
    args = build_parser().parse_args(argv)
    config = {}
    try:
        output = new_file(args.output) if args.output else None
        config = load_config(args.env_file)
        client = PoliteApiClient(state_dir(args, "govinfo-nypl", args.cache_dir), transport=transport)
        handlers = {"govinfo": cmd_govinfo, "govinfo-package": cmd_govinfo_package, "nypl": cmd_nypl}
        data = handlers[args.command](args, client, config)
        rendered = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
        if output:
            write_new(output, rendered.encode("utf-8"))
        else:
            print(rendered, end="")
        return 0
    except Exception as e:
        message = str(e)
        for key in ("GOVINFO_API_KEY", "DATA_GOV_API_KEY", "NYPL_API_TOKEN"):
            if config.get(key):
                message = message.replace(config[key], "REDACTED")
        print(json.dumps({"ok": False, "error_type": type(e).__name__, "error": message}, indent=2), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
