#!/usr/bin/env python3
# Copyright 2026 Jacob Cuthbertson (@ItsCuthulhu)
# Licensed under the Apache License, Version 2.0 (see LICENSE and NOTICE).
#
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Stdlib-only CLI for All-Ireland 32-County & Irish Catholic Genealogy.

Live HTTP-200 API subcommands (cross-process fcntl 1 req/s rate-limited):
  historicgraves         Query HistoricGraves.com Irish headstone surveys & epitaphs
  uk-gazette-ireland     Query Official UK Gazettes (London/Edinburgh/Belfast) for
                         Irish probate, estate, Land Commission, RIC & military notices
  ia-irish               Query Internet Archive for Irish parish registers, county
                         histories, Boston Pilot Missing Friends, Griffith's & ESB guides
  wikidata-irish-places  Resolve Irish townlands, parishes, baronies & counties in
                         Irish (ga) & English (en) + P625 coords + P5097 Logainm ID

Deterministic offline forensic, hierarchy, naming & routing subcommands:
  decode-irish-hierarchy Deep analyzer of Ireland's 6-level jurisdiction system across
                         all 32 counties (RoI 26 vs NI 6, Dioceses, Revision Books,
                         Civil Parish != Catholic Parish != Poor Law Union)
  expand-irish-names     Irish surname (O'/Mc/Mac/Fitz-/de/prefix-dropping) & 40-cluster
                         given-name interchangeability expander + naming pattern &
                         Latin Catholic register formula glossary
  route-all32            Archival router for NLI parishes, IrishGenealogy.ie civil,
                         1922 fire substitutes, Famine diaspora bridges, 1908 OAP
                         1841/1851 census search forms & NI 6 vs RoI 26 splits
"""

from __future__ import annotations

import argparse
import fcntl
import html as html_lib
import json
import os
import re
import sys
import time
import unicodedata
from typing import Any
from urllib import error as urllib_error
from urllib import parse as urllib_parse
from urllib import request as urllib_request

LOCK_FILE = '/tmp/irish_all32_ratelimit.lock'
MIN_INTERVAL = 1.0
USER_AGENT = (
    'Mozilla/5.0 (compatible; GenealogyIrishAll32CLI/1.0; '
    '+https://github.com/ItIsCuthNotCup/genealogy-agent-skills)'
)

HISTORICGRAVES_SEARCH_URL = 'https://historicgraves.com/search/node/'
GAZETTE_SEARCH_URL = 'https://www.thegazette.co.uk/all-notices/notice/data.json'
IA_SEARCH_URL = 'https://archive.org/advancedsearch.php'
WIKIDATA_API_URL = 'https://www.wikidata.org/w/api.php'


def strip_accents(text: str) -> str:
    nfkd = unicodedata.normalize('NFKD', text)
    return ''.join(ch for ch in nfkd if not unicodedata.combining(ch))


def strip_tags(raw_html: str | None) -> str:
    if not raw_html:
        return ''
    text = re.sub(r'<br\s*/?>', '\n', str(raw_html), flags=re.I)
    text = re.sub(r'</p\s*>', '\n', text, flags=re.I)
    text = re.sub(r'<[^>]+>', ' ', text)
    text = html_lib.unescape(text)
    lines = [re.sub(r'[ \t]+', ' ', ln).strip() for ln in text.splitlines()]
    return '\n'.join(ln for ln in lines if ln)


def strip_html_inline(raw_html: str | None) -> str:
    if not raw_html:
        return ''
    cleaned = re.sub(r'<[^>]+>', ' ', str(raw_html))
    cleaned = html_lib.unescape(cleaned)
    return re.sub(r'\s+', ' ', cleaned).strip()


# =============================================================================
# Cross-Process Rate-Limited HTTP Client (1 req/s via fcntl)
# =============================================================================
class RateLimitError(Exception):
    """Raised when an upstream API persistently returns HTTP 429."""


def _acquire_rate_limit_slot() -> None:
    lock_dir = os.path.dirname(LOCK_FILE)
    if lock_dir:
        os.makedirs(lock_dir, exist_ok=True)
    with open(LOCK_FILE, 'a+', encoding='utf-8') as lf:
        fcntl.flock(lf.fileno(), fcntl.LOCK_EX)
        try:
            lf.seek(0)
            raw = lf.read().strip()
            last_ts = float(raw) if raw else 0.0
            now = time.monotonic()
            if last_ts > now:
                last_ts = 0.0
            wait = MIN_INTERVAL - (now - last_ts)
            if wait > 0:
                time.sleep(wait)
            lf.seek(0)
            lf.truncate()
            lf.write(f'{time.monotonic():.6f}')
            lf.flush()
        finally:
            fcntl.flock(lf, fcntl.LOCK_UN)


def rate_limited_get_text(
    url: str,
    accept: str = 'application/json, text/html',
    timeout: int = 25,
    retries: int = 3,
) -> str:
    for attempt in range(retries):
        _acquire_rate_limit_slot()
        req = urllib_request.Request(
            url,
            headers={'User-Agent': USER_AGENT, 'Accept': accept},
            method='GET',
        )
        try:
            with urllib_request.urlopen(req, timeout=timeout) as resp:
                return resp.read().decode('utf-8', errors='replace')
        except urllib_error.HTTPError as exc:
            if exc.code in (429, 500, 502, 503, 504) and attempt < retries - 1:
                time.sleep(2 ** attempt)
                continue
            err_body = ''
            try:
                err_body = exc.read(500).decode('utf-8', errors='replace')
            except OSError:
                err_body = str(exc.reason)
            if exc.code == 429:
                raise RateLimitError(f'HTTP 429 from {url}: {err_body[:250]}') from exc
            raise RuntimeError(f'HTTP {exc.code} from {url}: {err_body[:250]}') from exc
        except urllib_error.URLError as exc:
            if attempt == retries - 1:
                raise RuntimeError(f'Network error reaching {url}: {exc.reason}') from exc
            time.sleep(2 ** attempt)
    raise RuntimeError(f'Exhausted retries for {url}')


def rate_limited_get_json(url: str, timeout: int = 25, retries: int = 3) -> dict[str, Any] | list[Any]:
    payload = rate_limited_get_text(url, accept='application/json', timeout=timeout, retries=retries)
    return json.loads(payload)


# =============================================================================
# 1. historicgraves (HistoricGraves.com Irish Headstone Surveys)
# =============================================================================
def _parse_historicgraves_detail(grave_url: str) -> dict[str, Any]:
    html = rate_limited_get_text(grave_url, accept='text/html', timeout=25)

    def _extract_field(field_slug: str) -> str:
        pat = (
            rf'field-name-field-{re.escape(field_slug)}[^>]*>.*?'
            r'<div class="field-item[^"]*">(.*?)</div>'
        )
        m = re.search(pat, html, re.S | re.I)
        return strip_tags(m.group(1)) if m else ''

    m_h1 = re.search(r'<h1[^>]*>(.*?)</h1>', html, re.S | re.I)
    m_gy = re.search(r'href="(/graveyard/[^"]+)"[^>]*>(.*?)</a>', html, re.S | re.I)

    lat = _extract_field('gps-gpslatitude')
    lon = _extract_field('gps-gpslongitude')
    if not lat or not lon:
        m_lat = re.search(r'field-name-field-gps-gpslatitude.*?(-?\d+\.\d+)', html, re.S)
        m_lon = re.search(r'field-name-field-gps-gpslongitude.*?(-?\d+\.\d+)', html, re.S)
        lat = m_lat.group(1) if m_lat else lat
        lon = m_lon.group(1) if m_lon else lon

    return {
        'monument_id': strip_tags(m_h1.group(1)) if m_h1 else '',
        'url': grave_url,
        'graveyard': strip_tags(m_gy.group(2)) if m_gy else _extract_field('graveyard-ref'),
        'graveyard_url': urllib_parse.urljoin('https://historicgraves.com/', m_gy.group(1)) if m_gy else '',
        'inscription': _extract_field('inscription'),
        'address': _extract_field('address'),
        'stonemason': _extract_field('stonemason'),
        'monument_type': _extract_field('type'),
        'legible': _extract_field('legible'),
        'notes': _extract_field('notes'),
        'gps': {'latitude': lat or None, 'longitude': lon or None},
    }


def cmd_historicgraves(args: argparse.Namespace) -> dict[str, Any]:
    if args.grave_url:
        detail = _parse_historicgraves_detail(args.grave_url.strip())
        return {
            'status': 'VERIFIED_LIVE_HTTP_200',
            'archive': 'HistoricGraves.com (Community GPS Headstone Surveys — All-Ireland)',
            'mode': 'single_grave',
            'record': detail,
        }

    query = (args.query or '').strip()
    if not query:
        raise ValueError('Provide --query or --grave-url for historicgraves.')

    limit = max(1, min(args.limit, 50))
    page = max(0, args.page)
    search_url = HISTORICGRAVES_SEARCH_URL + urllib_parse.quote(query)
    if page > 0:
        search_url += f'?page={page}'

    html = rate_limited_get_text(search_url, accept='text/html', timeout=25)
    hits: list[dict[str, Any]] = []
    for li in re.findall(r'<li class="search-result">(.*?)</li>', html, re.S):
        m_a = re.search(r'<h3[^>]*class="title"[^>]*>.*?<a href="([^"]+)"[^>]*>(.*?)</a>', li, re.S)
        m_sn = re.search(r'<p class="search-snippet">(.*?)</p>', li, re.S)
        if not m_a:
            continue
        href = urllib_parse.urljoin('https://historicgraves.com/', m_a.group(1))
        entry_type = (
            'grave_monument' if href.rstrip('/').endswith('/grave')
            else 'graveyard' if '/graveyard/' in href
            else 'story_or_blog'
        )
        hits.append({
            'title': strip_tags(m_a.group(2)),
            'entry_type': entry_type,
            'url': href,
            'snippet': strip_tags(m_sn.group(1)) if m_sn else '',
        })
        if len(hits) >= limit:
            break

    if args.fetch_details:
        fetched = 0
        for item in hits:
            if item['entry_type'] == 'grave_monument' and fetched < args.max_details:
                try:
                    item['grave_details'] = _parse_historicgraves_detail(item['url'])
                    fetched += 1
                except Exception as exc:
                    item['grave_details_error'] = str(exc)

    return {
        'status': 'VERIFIED_LIVE_HTTP_200',
        'archive': 'HistoricGraves.com (Community GPS Headstone Surveys — All-Ireland)',
        'query_url': search_url,
        'query': query,
        'page': page,
        'returned': len(hits),
        'results': hits,
    }


# =============================================================================
# 2. uk-gazette-ireland (Official London, Edinburgh & Belfast Gazette JSON API)
# =============================================================================
GAZETTE_TOPICS: dict[str, str] = {
    'all': '',
    'probate-estate': 'deceased',
    'land-commission': 'Land Commission',
    'ric-constabulary': 'Royal Irish Constabulary',
    'military-irish': 'Irish',
}


def cmd_uk_gazette_ireland(args: argparse.Namespace) -> dict[str, Any]:
    raw_query = args.query.strip()
    if not raw_query:
        raise ValueError('Provide --query for uk-gazette-ireland.')

    topic = args.topic
    extra = GAZETTE_TOPICS.get(topic, '')
    if extra and extra.lower() not in raw_query.lower():
        effective_query = f'{raw_query} {extra}'
    else:
        effective_query = raw_query

    edition = (args.edition or 'all').strip().lower()
    ed_val = {
        'all': '',
        'london': 'London',
        'edinburgh': 'Edinburgh',
        'belfast': 'Belfast',
    }.get(edition, '')

    limit = max(1, min(args.limit, 50))
    page = max(1, args.page)

    params: dict[str, str] = {
        'text': effective_query,
        'results-page-size': str(limit),
        'results-page': str(page),
    }
    if args.start_year:
        params['start-publish-date'] = f'{args.start_year}-01-01'
    if args.end_year:
        params['end-publish-date'] = f'{args.end_year}-12-31'

    url = f'{GAZETTE_SEARCH_URL}?{urllib_parse.urlencode(params)}'
    if ed_val:
        url += '&' + urllib_parse.urlencode({'edition': ed_val})

    raw = rate_limited_get_json(url, timeout=25)
    if not isinstance(raw, dict):
        raise RuntimeError('Unexpected non-object response from The Gazette JSON API')

    entries = raw.get('entry') or []
    if isinstance(entries, dict):
        entries = [entries]

    records: list[dict[str, Any]] = []
    for e in entries[:limit]:
        records.append({
            'id': e.get('id'),
            'title': e.get('title'),
            'published': e.get('published'),
            'updated': e.get('updated'),
            'snippet': strip_html_inline(e.get('content'))[:500],
        })

    return {
        'status': 'VERIFIED_LIVE_HTTP_200',
        'api': 'The Gazette Official JSON API (London 1665+, Edinburgh 1699+, Belfast 1921+)',
        'query': raw_query,
        'effective_query': effective_query,
        'topic': topic,
        'edition': edition,
        'page': page,
        'query_url': url,
        'total_found': int(raw.get('f:total', len(records)) or 0),
        'returned': len(records),
        'coverage_note': (
            'Belfast Gazette begins 1921 (post-Partition). Pre-1921 Dublin Castle / All-Ireland '
            'statutory notices appeared in the Dublin Gazette (historical runs on Findmypast/archives, '
            'not thegazette.co.uk), while UK-wide military commissions, RIC medals/pensions, and '
            'London/Scottish-Irish probates appear in the London & Edinburgh Gazettes.'
        ),
        'records': records,
    }


# =============================================================================
# 3. ia-irish (Internet Archive Advanced Search Scoped to Irish Records)
# =============================================================================
IA_SCOPE_CLAUSES: dict[str, str] = {
    'all': (
        '(Ireland OR Irish OR Dublin OR Cork OR Galway OR Kerry OR Tipperary OR '
        'Limerick OR Mayo OR Clare OR Wexford OR Waterford OR Kilkenny OR Donegal OR '
        'Belfast OR "Boston Pilot" OR Griffith)'
    ),
    'parish-county': (
        '(parish OR diocese OR "history of" OR county OR Catholic OR baptism OR registers OR annals) '
        'AND (Ireland OR Irish)'
    ),
    'boston-pilot-famine': (
        '("Boston Pilot" OR "Missing Friends" OR "Famine" OR "Irish emigrants" OR "Emigrant") '
        'AND (Ireland OR Irish)'
    ),
    'griffiths-valuation-land': (
        '("Griffith" OR "Tenement Valuation" OR "Tithe" OR "Townlands" OR '
        '"Registry of Deeds" OR "Land Commission" OR "Ordnance Survey") AND (Ireland OR Irish)'
    ),
    'emigrant-bank-diaspora': (
        '("Emigrant Savings Bank" OR "Emigrant Industrial" OR "Irish in America" OR '
        '"Irish immigrants" OR "New York" OR "passenger") AND (Ireland OR Irish)'
    ),
    'irish-gazetteers-directories': (
        '("Thom\'s" OR "Lewis" OR "Topographical Dictionary" OR "Gazetteer" OR '
        '"Directory" OR "Slater" OR "Parliamentary Gazetteer") AND (Ireland OR Irish)'
    ),
}


def cmd_ia_irish(args: argparse.Namespace) -> dict[str, Any]:
    limit = max(1, min(50, args.limit))
    page = max(1, args.page)
    user_q = args.query.strip()
    if not user_q:
        raise ValueError('Provide --query for ia-irish.')

    scope_clause = IA_SCOPE_CLAUSES[args.scope]
    full_q = f'({user_q}) AND {scope_clause} AND mediatype:texts'

    params: list[tuple[str, str]] = [
        ('q', full_q),
        ('fl[]', 'identifier'),
        ('fl[]', 'title'),
        ('fl[]', 'creator'),
        ('fl[]', 'year'),
        ('fl[]', 'date'),
        ('fl[]', 'language'),
        ('fl[]', 'subject'),
        ('rows', str(limit)),
        ('page', str(page)),
        ('output', 'json'),
    ]
    if args.sort == 'downloads':
        params.append(('sort[]', 'downloads desc'))
    elif args.sort == 'date':
        params.append(('sort[]', 'date asc'))

    url = f'{IA_SEARCH_URL}?{urllib_parse.urlencode(params)}'
    raw = rate_limited_get_json(url, timeout=25)
    resp = raw.get('response', {}) if isinstance(raw, dict) else {}
    docs = resp.get('docs', [])

    items_out: list[dict[str, Any]] = []
    for d in docs:
        ident = d.get('identifier')
        items_out.append({
            'identifier': ident,
            'title': d.get('title'),
            'creator': d.get('creator'),
            'year': d.get('year') or d.get('date'),
            'language': d.get('language'),
            'subject': d.get('subject'),
            'details_url': f'https://archive.org/details/{ident}' if ident else None,
            'inside_text_search_url': (
                f'https://archive.org/details/{ident}?q={urllib_parse.quote(user_q)}'
                if ident else None
            ),
        })

    return {
        'status': 'VERIFIED_LIVE_HTTP_200',
        'api': 'Internet Archive Advanced Search (archive.org/advancedsearch.php)',
        'query': user_q,
        'scope': args.scope,
        'sort': args.sort,
        'page': page,
        'query_url': url,
        'num_found': resp.get('numFound'),
        'returned': len(items_out),
        'items': items_out,
    }


# =============================================================================
# 4. wikidata-irish-places (Wikidata MediaWiki Action API, NOT SPARQL)
# =============================================================================
WIKIDATA_LANGS = ('en', 'ga', 'gd', 'sco', 'la', 'fr')
IRELAND_STATE_QIDS = {'Q27', 'Q26'}  # Ireland (RoI), Northern Ireland
UK_QIDS = {'Q145', 'Q174193'}  # UK, UK of GB & Ireland


def _extract_claim_qids(claims: dict[str, Any], prop: str) -> list[str]:
    out: list[str] = []
    for c in claims.get(prop, []):
        dv = c.get('mainsnak', {}).get('datavalue', {})
        if dv.get('type') == 'wikibase-entityid':
            qid = dv.get('value', {}).get('id')
            if qid:
                out.append(str(qid))
    return out


def _extract_claim_strings(claims: dict[str, Any], prop: str) -> list[str]:
    out: list[str] = []
    for c in claims.get(prop, []):
        dv = c.get('mainsnak', {}).get('datavalue', {})
        if dv.get('type') == 'string' and isinstance(dv.get('value'), str):
            out.append(dv['value'])
    return out


def _extract_coord(claims: dict[str, Any]) -> dict[str, float] | None:
    for c in claims.get('P625', []):
        dv = c.get('mainsnak', {}).get('datavalue', {})
        if dv.get('type') == 'globecoordinate':
            val = dv.get('value', {})
            lat = val.get('latitude')
            lon = val.get('longitude')
            if lat is not None and lon is not None:
                return {'latitude': float(lat), 'longitude': float(lon)}
    return None


def _in_ireland_bbox(coords: dict[str, float] | None) -> bool:
    if not coords:
        return False
    lat = coords['latitude']
    lon = coords['longitude']
    return 51.2 <= lat <= 55.6 and -10.8 <= lon <= -5.2


def _pick_label(entity: dict[str, Any], langs: tuple[str, ...]) -> str | None:
    labels = entity.get('labels', {})
    for lang in langs:
        if lang in labels and labels[lang].get('value'):
            return str(labels[lang]['value'])
    for val in labels.values():
        if isinstance(val, dict) and val.get('value'):
            return str(val['value'])
    return None


def _pick_desc(entity: dict[str, Any], langs: tuple[str, ...]) -> str | None:
    descs = entity.get('descriptions', {})
    for lang in langs:
        if lang in descs and descs[lang].get('value'):
            return str(descs[lang]['value'])
    for val in descs.values():
        if isinstance(val, dict) and val.get('value'):
            return str(val['value'])
    return None


def cmd_wikidata_irish_places(args: argparse.Namespace) -> dict[str, Any]:
    lang = (args.language or 'en').strip() or 'en'
    limit = max(1, min(15, args.limit))
    search_limit = min(25, max(limit * 4, 15))
    query = args.query.strip()
    if not query:
        raise ValueError('Provide --query for wikidata-irish-places.')

    search_params = urllib_parse.urlencode({
        'action': 'wbsearchentities',
        'search': query,
        'language': lang,
        'uselang': lang,
        'type': 'item',
        'format': 'json',
        'limit': str(search_limit),
    })
    search_url = f'{WIKIDATA_API_URL}?{search_params}'
    search_data = rate_limited_get_json(search_url)
    hits = search_data.get('search', []) if isinstance(search_data, dict) else []
    qids = [str(h['id']) for h in hits if isinstance(h, dict) and 'id' in h]

    if not qids:
        return {
            'status': 'VERIFIED_LIVE_HTTP_200',
            'api': 'Wikidata MediaWiki Action API (wbsearchentities + wbgetentities)',
            'query': query,
            'language': lang,
            'query_urls': [search_url],
            'returned': 0,
            'results': [],
        }

    lang_list = '|'.join(dict.fromkeys((lang,) + WIKIDATA_LANGS))
    ent_params = urllib_parse.urlencode({
        'action': 'wbgetentities',
        'ids': '|'.join(qids[:25]),
        'languages': lang_list,
        'props': 'labels|aliases|descriptions|claims|sitelinks',
        'format': 'json',
    })
    ent_url = f'{WIKIDATA_API_URL}?{ent_params}'
    ent_data = rate_limited_get_json(ent_url)
    entities = ent_data.get('entities', {}) if isinstance(ent_data, dict) else {}

    ref_qids: set[str] = set()
    for qid in qids[:25]:
        claims = entities.get(qid, {}).get('claims', {})
        for prop in ('P31', 'P131', 'P17'):
            ref_qids.update(_extract_claim_qids(claims, prop)[:5])

    ref_labels: dict[str, str] = {}
    ref_list = sorted(ref_qids)[:50]
    if ref_list:
        ref_params = urllib_parse.urlencode({
            'action': 'wbgetentities',
            'ids': '|'.join(ref_list),
            'languages': f'{lang}|en|ga',
            'props': 'labels',
            'format': 'json',
        })
        ref_data = rate_limited_get_json(f'{WIKIDATA_API_URL}?{ref_params}')
        ref_ents = ref_data.get('entities', {}) if isinstance(ref_data, dict) else {}
        for r_qid, r_ent in ref_ents.items():
            lbl = _pick_label(r_ent, (lang, 'en', 'ga'))
            if lbl:
                ref_labels[r_qid] = lbl

    def fmt_qids(qs: list[str]) -> list[dict[str, str | None]]:
        return [{'qid': q, 'label': ref_labels.get(q)} for q in qs]

    lang_order = tuple(dict.fromkeys((lang,) + WIKIDATA_LANGS))
    candidates: list[tuple[int, dict[str, Any]]] = []
    for idx, qid in enumerate(qids):
        ent = entities.get(qid, {})
        claims = ent.get('claims', {})
        p31 = _extract_claim_qids(claims, 'P31')
        p17 = _extract_claim_qids(claims, 'P17')
        if 'Q5' in p31:
            continue

        coords = _extract_coord(claims)
        logainm_ids = _extract_claim_strings(claims, 'P5097')
        is_ireland = (
            any(c in IRELAND_STATE_QIDS for c in p17)
            or bool(logainm_ids)
            or (any(c in UK_QIDS for c in p17) and _in_ireland_bbox(coords))
        )
        if args.ireland_only and not is_ireland:
            continue

        labels_dict = ent.get('labels', {})
        multilingual_names = {
            lc: labels_dict[lc]['value']
            for lc in ('en', 'ga', 'gd', 'sco')
            if lc in labels_dict and labels_dict[lc].get('value')
        }
        aliases_dict = ent.get('aliases', {})
        aliases_out: dict[str, list[str]] = {}
        for lc in ('en', 'ga'):
            vals = [a.get('value') for a in aliases_dict.get(lc, []) if a.get('value')]
            if vals:
                aliases_out[lc] = vals[:8]

        sitelinks = ent.get('sitelinks', {})
        wiki_urls: dict[str, str] = {}
        for sk in ('enwiki', 'gawiki'):
            if sk in sitelinks and sitelinks[sk].get('title'):
                wlang = sk.replace('wiki', '')
                t_enc = urllib_parse.quote(sitelinks[sk]['title'].replace(' ', '_'))
                wiki_urls[sk] = f'https://{wlang}.wikipedia.org/wiki/{t_enc}'

        logainm_urls = [
            {
                'logainm_id': lid,
                'en_url': f'https://www.logainm.ie/en/{lid}',
                'ga_url': f'https://www.logainm.ie/ga/{lid}',
            }
            for lid in logainm_ids
        ]

        item_out: dict[str, Any] = {
            'qid': qid,
            'wikidata_url': f'https://www.wikidata.org/wiki/{qid}',
            'label': _pick_label(ent, lang_order),
            'description': _pick_desc(ent, lang_order),
            'is_all_ireland_32_match': is_ireland,
            'names_en_ga': multilingual_names,
            'aliases_en_ga': aliases_out,
            'logainm_id_p5097': logainm_ids,
            'logainm_urls': logainm_urls,
            'coordinates_p625': coords,
            'instance_of_p31': fmt_qids(p31[:6]),
            'country_p17': fmt_qids(p17[:6]),
            'admin_hierarchy_p131': fmt_qids(_extract_claim_qids(claims, 'P131')[:8]),
            'wikipedia_urls': wiki_urls,
        }
        score = (0 if is_ireland else 100) + (0 if logainm_ids else 10) + (0 if coords else 20) + idx
        candidates.append((score, item_out))

    candidates.sort(key=lambda pair: pair[0])
    results = [item for _, item in candidates[:limit]]

    return {
        'status': 'VERIFIED_LIVE_HTTP_200',
        'api': 'Wikidata MediaWiki Action API (wbsearchentities + wbgetentities)',
        'query': query,
        'language': lang,
        'ireland_only': bool(args.ireland_only),
        'query_urls': [search_url, ent_url],
        'returned': len(results),
        'results': results,
    }


# =============================================================================
# 5. decode-irish-hierarchy (All 32 Counties & 6-Level Jurisdiction Analyzer)
# =============================================================================
HIERARCHY_LEVELS: list[dict[str, str]] = [
    {
        'level': '1. Townland (Baile Fearainn)',
        'count': '~60,462 across 32 counties (averaging ~325 acres)',
        'genealogical_role': (
            'THE indispensable Irish genealogical anchor. Two families with the same surname in the '
            'same parish are only linked once you lock their exact townland in parish registers '
            '("de Bally..."), Griffith\'s Valuation, Valuation Revision Books, and deeds.'
        ),
        'critical_trap': (
            'Identical townland names repeat across counties and even within the same county '
            '(e.g., dozens of "Ballybeg", "Kilmore", "Lisheen"). Always verify barony + civil parish + PLU.'
        ),
    },
    {
        'level': '2A. Civil Parish (Paróiste Sibhialta)',
        'count': '~2,508 across Ireland',
        'genealogical_role': (
            'Used by Tithe Applotment Books (1823–1837), Griffith\'s Valuation (1847–1864), '
            'Church of Ireland (established church) parish registers, and Registry of Deeds.'
        ),
        'critical_trap': (
            'NEVER assume Civil Parish == Catholic Parish! Civil parishes are medieval/Tudor church '
            'divisions; a single Catholic parish often combines 2–4 civil parishes (or slices pieces '
            'from neighboring ones) and frequently carries a completely different name.'
        ),
    },
    {
        'level': '2B. Catholic Parish (Paróiste Caitliceach)',
        'count': '~1,087 across 26 Catholic dioceses in 4 ecclesiastical provinces',
        'genealogical_role': (
            'Unit of pre-1864 and post-1864 Roman Catholic baptismal and marriage registers '
            '(microfilmed at registers.nli.ie and transcribed at RootsIreland.ie / IrishGenealogy.ie '
            'for Dublin, Kerry, and Cork & Ross).'
        ),
        'critical_trap': (
            'In rural Ireland, one Catholic parish may serve 2–5 chapels-of-ease; towns often split '
            'into separate urban parishes, and pre-1830 parishes were frequently larger unions that '
            'later subdivided.'
        ),
    },
    {
        'level': '3. Poor Law Union (PLU) / Superintendent Registrar\'s District (SRD)',
        'count': '163 Poor Law Unions (1838–1850) -> 1864+ Civil Registration Districts',
        'genealogical_role': (
            'THE index unit for Irish civil registration (marriages 1845/1864+, births & deaths 1864+), '
            'Workhouse Board of Guardians minute books, and Griffith\'s Valuation publication volumes. '
            'Each PLU divides into smaller District Electoral Divisions (DEDs) / Dispensary Districts '
            '(used as the primary browse hierarchy in the 1901 & 1911 censuses!).'
        ),
        'critical_trap': (
            'PLUs/SRDs ignore county lines! A family living in Co. Tipperary or Co. Roscommon may be '
            'registered under a neighboring county\'s SRD (e.g. Ballinasloe, Athlone, Carrick-on-Suir, '
            'Newry, Dundalk) — searching only by county in civil indexes misses border-parish births.'
        ),
    },
    {
        'level': '4. Barony (Barúntacht)',
        'count': '331 historic baronies across Ireland',
        'genealogical_role': (
            'Grouping unit for Griffith\'s Valuation barony maps, 17th-century Civil Survey / Down Survey, '
            '1659 "Census", Grand Jury presentments, and Registry of Deeds county-barony indexes.'
        ),
        'critical_trap': (
            'Baronies are obsolete for modern civil governance and do not align with Poor Law Unions, '
            'so an 1850 Griffith\'s Valuation search uses Barony + Civil Parish while an 1870 civil birth '
            'uses SRD + Dispensary District.'
        ),
    },
    {
        'level': '5. County (Contae)',
        'count': '32 traditional counties (26 Republic of Ireland, 6 Northern Ireland)',
        'genealogical_role': (
            'Determines Partition jurisdiction (RoI GRO Roscommon vs NI GRONI Belfast), Valuation '
            'Revision Book repository, surviving 1821–1851 census fragments, and county library/heritage centres.'
        ),
        'critical_trap': (
            'County Tipperary split into North & South Ridings in 1838; King\'s County = Offaly; '
            'Queen\'s County = Laois; County Coleraine became Londonderry (Derry); Dublin splits into '
            'Dublin City and County.'
        ),
    },
    {
        'level': '6. Province (Cúige)',
        'count': '4 historical provinces: Munster (6), Leinster (12), Connacht (5), Ulster (9)',
        'genealogical_role': (
            'Frames regional naming, migration ports (Cork/Queenstown/Cobh, Waterford, Limerick, '
            'Dublin, Galway, Derry, Belfast), and Catholic ecclesiastical provinces (Armagh, Dublin, '
            'Cashel & Emly, Tuam — whose boundaries differ slightly from civil provinces!).'
        ),
        'critical_trap': (
            'Ulster has 9 counties, NOT 6! Cavan, Donegal, and Monaghan are in Ulster AND in the '
            'Republic of Ireland (civil records in GRO Roscommon / IrishGenealogy.ie, NOT GRONI Belfast).'
        ),
    },
]


IRISH_COUNTIES_32: dict[str, dict[str, Any]] = {
    'antrim': {
        'county': 'Antrim', 'ga': 'Aontroim', 'province': 'Ulster',
        'jurisdiction': 'Northern Ireland (6 Counties)',
        'civil_repo': 'GRONI Belfast (nidirect.gov.uk) — post-1922; IrishGenealogy.ie holds pre-1922 island-wide index/images where released (check Belfast/Antrim 1864–1921)',
        'valuation_repo': 'PRONI Belfast (VAL/12/B Valuation Revision Books 1860s–1930s)',
        'griffiths_years': '1861–1862',
        'catholic_dioceses': ['Down and Connor', 'Connor/Armagh border (minor)'],
        'census_fragments': '1851 fragments survive for parts of Co. Antrim (Carncastle, Aghagallon, Craigs, Rasharkin, etc.) plus 1851 Old Age Pension forms.',
        'nli_notes': 'Belfast & Antrim Catholic registers on registers.nli.ie (starting ~1798–1840s depending on parish); pair with Ulster Historical Foundation / PRONI.',
    },
    'armagh': {
        'county': 'Armagh', 'ga': 'Ard Mhacha', 'province': 'Ulster',
        'jurisdiction': 'Northern Ireland (6 Counties)',
        'civil_repo': 'GRONI Belfast (nidirect.gov.uk) post-1922; pre-1922 also in Dublin/IrishGenealogy.ie.',
        'valuation_repo': 'PRONI Belfast (VAL/12/B)',
        'griffiths_years': '1864',
        'catholic_dioceses': ['Armagh (cross-border)', 'Dromore (part)'],
        'census_fragments': 'Minimal pre-1901 census fragments (1821/1851 OAP extracts at PRONI).',
        'nli_notes': 'Strong Catholic parish survival in Armagh Archdiocese (registers.nli.ie); Armagh Diocese spans Armagh, Louth, Tyrone & Meath.',
    },
    'carlow': {
        'county': 'Carlow', 'ga': 'Ceatharlach', 'province': 'Leinster',
        'jurisdiction': 'Republic of Ireland (26 Counties)',
        'civil_repo': 'GRO Roscommon / HSE & IrishGenealogy.ie (free births 1864–1924, marriages 1845/1864–1949, deaths 1864–1974)',
        'valuation_repo': 'Valuation Office Dublin (Cancelled / Revision Books)',
        'griffiths_years': '1852–1853',
        'catholic_dioceses': ['Kildare and Leighlin', 'Ferns (minor)', 'Ossory (minor)'],
        'census_fragments': '1821 fragments (none major); check Carlow County Library & RootsIreland.',
        'nli_notes': 'Excellent early Catholic registers on registers.nli.ie (Tullow 1796, Carlow Cathedral 1744, Leighlinbridge 1783).',
    },
    'cavan': {
        'county': 'Cavan', 'ga': 'An Cabhán', 'province': 'Ulster',
        'jurisdiction': 'Republic of Ireland (26 Counties — Ulster RoI!)',
        'civil_repo': 'GRO Roscommon / IrishGenealogy.ie (NOT GRONI Belfast!)',
        'valuation_repo': 'Valuation Office Dublin (NOT PRONI)',
        'griffiths_years': '1856–1857',
        'catholic_dioceses': ['Kilmore (cross-border into Fermanagh)', 'Ardagh and Clonmacnoise (part)', 'Meath (minor)'],
        'census_fragments': 'GOLDMINE: Extensive 1821 Census fragments survive for ~16 Co. Cavan parishes + Killeshandra 1841 Census fragment (census.nationalarchives.ie)!',
        'nli_notes': 'Many Cavan NLI Catholic registers begin 1820s–1830s; Kilmore Diocese crosses into Co. Fermanagh (NI).',
    },
    'clare': {
        'county': 'Clare', 'ga': 'An Clár', 'province': 'Munster',
        'jurisdiction': 'Republic of Ireland (26 Counties)',
        'civil_repo': 'GRO Roscommon / IrishGenealogy.ie',
        'valuation_repo': 'Valuation Office Dublin + Clare County Library local transcriptions',
        'griffiths_years': '1855–1856',
        'catholic_dioceses': ['Killaloe', 'Kilfenora (united with Galway)', 'Limerick (minor)'],
        'census_fragments': 'No major 1821–1851 census returns; check Clare County Library 1855 Griffith\'s & Tithe indexes.',
        'nli_notes': 'Registers on registers.nli.ie (Ennis 1841, Kilrush 1827, Killaloe 1828); strong Famine emigration to Quebec, Australia & US.',
    },
    'cork': {
        'county': 'Cork', 'ga': 'Corcaigh', 'province': 'Munster',
        'jurisdiction': 'Republic of Ireland (26 Counties)',
        'civil_repo': 'GRO Roscommon / IrishGenealogy.ie (also hosts free Catholic/CoI church transcripts for Cork & Ross!)',
        'valuation_repo': 'Valuation Office Dublin',
        'griffiths_years': '1851–1853',
        'catholic_dioceses': ['Cork and Ross', 'Cloyne', 'Kerry (west Cork border e.g. Castletownbere/Eyeries)'],
        'census_fragments': 'Minimal 1821–1851 census returns; 1766 Religious Census fragments for parts of Cloyne/Cork.',
        'nli_notes': 'Exceptional NLI Catholic register depth (e.g. Cork South Parish 1748, Bandon 1791, Kinsale 1761, Youghal 1775). Queenstown (Cobh) was Ireland\'s primary post-1850 transatlantic departure port.',
    },
    'donegal': {
        'county': 'Donegal', 'ga': 'Dún na nGall', 'province': 'Ulster',
        'jurisdiction': 'Republic of Ireland (26 Counties — Ulster RoI!)',
        'civil_repo': 'GRO Roscommon / IrishGenealogy.ie (NOT GRONI Belfast!)',
        'valuation_repo': 'Valuation Office Dublin',
        'griffiths_years': '1857–1858',
        'catholic_dioceses': ['Raphoe', 'Derry (Inishowen peninsula — cross-border!)', 'Clogher (south Donegal — cross-border!)'],
        'census_fragments': 'Check 1908 Old Age Pension forms & 1851/1841 OAP extracts; Donegal Ancestry Centre (Ramelton).',
        'nli_notes': 'Late start for some rural Donegal Catholic registers (1840s–1860s) due to geography/poverty, though Inishowen/Derry Diocese & Ballyshannon start earlier; check neighboring Derry/Tyrone/Fermanagh cross-border parishes.',
    },
    'down': {
        'county': 'Down', 'ga': 'An Dún', 'province': 'Ulster',
        'jurisdiction': 'Northern Ireland (6 Counties)',
        'civil_repo': 'GRONI Belfast (nidirect.gov.uk) post-1922; pre-1922 in Dublin/GRONI.',
        'valuation_repo': 'PRONI Belfast (VAL/12/B)',
        'griffiths_years': '1863–1864',
        'catholic_dioceses': ['Down and Connor', 'Dromore'],
        'census_fragments': '1851 fragment survives for Drumbo; PRONI holds extensive 1851/1841 OAP search forms.',
        'nli_notes': 'Down & Connor and Dromore Catholic books on registers.nli.ie (Newry 1817, Downpatrick 1814, Loughinisland 1825).',
    },
    'dublin': {
        'county': 'Dublin', 'ga': 'Baile Átha Cliath', 'province': 'Leinster',
        'jurisdiction': 'Republic of Ireland (26 Counties)',
        'civil_repo': 'GRO Roscommon / IrishGenealogy.ie (also hosts free searchable church records for Dublin City & County!)',
        'valuation_repo': 'Valuation Office Dublin (plus Dublin City Electoral Lists & Thom\'s Directories from 1844)',
        'griffiths_years': '1847–1854',
        'catholic_dioceses': ['Dublin'],
        'census_fragments': '1851 City of Dublin Census head-of-household index & surviving fragments.',
        'nli_notes': 'Earliest Catholic registers in Ireland (St. Michan\'s 1726, St. Paul\'s 1732, St. Andrew\'s 1742, Pro-Cathedral 1740s). Always check Thom\'s Directory for street renumbering.',
    },
    'fermanagh': {
        'county': 'Fermanagh', 'ga': 'Fear Manach', 'province': 'Ulster',
        'jurisdiction': 'Northern Ireland (6 Counties)',
        'civil_repo': 'GRONI Belfast (nidirect.gov.uk) post-1922; pre-1922 also in IrishGenealogy.ie.',
        'valuation_repo': 'PRONI Belfast (VAL/12/B)',
        'griffiths_years': '1862',
        'catholic_dioceses': ['Clogher (cross-border)', 'Kilmore (southwest Fermanagh — cross-border)'],
        'census_fragments': '1821 Census fragment survives for Aghalurcher & Derryvullan parishes + 1851 OAP forms at PRONI.',
        'nli_notes': 'Catholic parishes (Enniskillen, Roslea, Devenish, Irvinestown/Derryvullan) on registers.nli.ie; pair with ulster-scots-genealogy for CoI/Presbyterian/Registry of Deeds.',
    },
    'galway': {
        'county': 'Galway', 'ga': 'Gaillimh', 'province': 'Connacht',
        'jurisdiction': 'Republic of Ireland (26 Counties)',
        'civil_repo': 'GRO Roscommon / IrishGenealogy.ie',
        'valuation_repo': 'Valuation Office Dublin',
        'griffiths_years': '1855–1857',
        'catholic_dioceses': ['Tuam', 'Galway, Kilmacduagh and Kilfenora', 'Clonfert', 'Elphin (minor)', 'Killaloe (south Galway)'],
        'census_fragments': 'GOLDMINE: Extensive 1821 Census fragments survive for ~12+ Galway parishes (Aran Islands, Athenry, Loughrea, Headford/Killursa, etc.)!',
        'nli_notes': 'Urban Galway/Loughrea/Tuam registers start 1790s–1810s; Connemara/western coastal parishes start later (1830s–1860s). Watch Connemara Irish-language oral patronymics ("Sean Phádraig Óg").',
    },
    'kerry': {
        'county': 'Kerry', 'ga': 'Ciarraí', 'province': 'Munster',
        'jurisdiction': 'Republic of Ireland (26 Counties)',
        'civil_repo': 'GRO Roscommon / IrishGenealogy.ie (hosts FREE transcribed Diocese of Kerry Catholic & CoI parish records!)',
        'valuation_repo': 'Valuation Office Dublin',
        'griffiths_years': '1851–1853',
        'catholic_dioceses': ['Kerry'],
        'census_fragments': 'Minor 1821/1851 fragments; 1841/1851 Old Age Pension extracts at NAI.',
        'nli_notes': 'IrishGenealogy.ie has full free searchable Diocese of Kerry Catholic transcriptions (e.g. Tralee 1772, Killarney 1790, Dingle 1808) linked to NLI images.',
    },
    'kildare': {
        'county': 'Kildare', 'ga': 'Cill Dara', 'province': 'Leinster',
        'jurisdiction': 'Republic of Ireland (26 Counties)',
        'civil_repo': 'GRO Roscommon / IrishGenealogy.ie',
        'valuation_repo': 'Valuation Office Dublin',
        'griffiths_years': '1851–1854',
        'catholic_dioceses': ['Kildare and Leighlin', 'Dublin (east Kildare e.g. Celbridge/Maynooth)'],
        'census_fragments': 'No major 1821–1851 surviving sheets; check Curragh Camp military records for soldiers.',
        'nli_notes': 'Strong NLI parish coverage (Naas 1798, Athy 1770, Kildare 1811, Monasterevin 1817).',
    },
    'kilkenny': {
        'county': 'Kilkenny', 'ga': 'Cill Chainnigh', 'province': 'Leinster',
        'jurisdiction': 'Republic of Ireland (26 Counties)',
        'civil_repo': 'GRO Roscommon / IrishGenealogy.ie',
        'valuation_repo': 'Valuation Office Dublin',
        'griffiths_years': '1849–1851',
        'catholic_dioceses': ['Ossory', 'Kildare and Leighlin (Castlecomer/Paulstown border)', 'Cashel and Emly (minor)'],
        'census_fragments': '1821/1831/1841 fragments (sparse); check 1798/1803 militia & Ossory Diocesan Wills.',
        'nli_notes': 'Early Catholic registers on registers.nli.ie (St. Mary\'s Kilkenny 1754, Callan 1811, Thomastown 1785).',
    },
    'laois': {
        'county': 'Laois (Queen\'s County)', 'ga': 'Laois', 'province': 'Leinster',
        'jurisdiction': 'Republic of Ireland (26 Counties)',
        'civil_repo': 'GRO Roscommon / IrishGenealogy.ie (pre-1922 records often indexed as "Queen\'s County")',
        'valuation_repo': 'Valuation Office Dublin',
        'griffiths_years': '1850–1851',
        'catholic_dioceses': ['Kildare and Leighlin', 'Ossory (south Laois)', 'Killaloe (Roscrea/Kyle border)'],
        'census_fragments': 'No major 1821–1851 sheets.',
        'nli_notes': 'Search pre-1922 indices under "Queen\'s County" / "Queens". NLI registers (Portlaoise/Maryborough 1820, Mountrath 1806, Abbeyleix 1824).',
    },
    'leitrim': {
        'county': 'Leitrim', 'ga': 'Liatroim', 'province': 'Connacht',
        'jurisdiction': 'Republic of Ireland (26 Counties)',
        'civil_repo': 'GRO Roscommon / IrishGenealogy.ie',
        'valuation_repo': 'Valuation Office Dublin',
        'griffiths_years': '1856–1857',
        'catholic_dioceses': ['Ardagh and Clonmacnoise (south)', 'Kilmore (north/central)', 'Elphin (minor)'],
        'census_fragments': 'Minor 1821/1851 fragments (Annaduff/Mohill fragments); strong 1908 OAP returns.',
        'nli_notes': 'Catholic registers on registers.nli.ie generally start 1820s–1840s; watch Famine evictions (Lord Leitrim / Mohill PLU).',
    },
    'limerick': {
        'county': 'Limerick', 'ga': 'Luimneach', 'province': 'Munster',
        'jurisdiction': 'Republic of Ireland (26 Counties)',
        'civil_repo': 'GRO Roscommon / IrishGenealogy.ie',
        'valuation_repo': 'Valuation Office Dublin',
        'griffiths_years': '1851–1852',
        'catholic_dioceses': ['Limerick', 'Cashel and Emly (east Limerick)', 'Killaloe (minor)', 'Emly/Tipperary border'],
        'census_fragments': '1821/1831/1841/1851 minor fragments; 1821/1851 OAP extracts.',
        'nli_notes': 'Very early city & county Catholic registers on registers.nli.ie (St. Michael\'s 1775, St. Mary\'s 1745, Newcastle West 1815, Kilmallock 1812).',
    },
    'londonderry': {
        'county': 'Londonderry (Derry)', 'ga': 'Doire', 'province': 'Ulster',
        'jurisdiction': 'Northern Ireland (6 Counties)',
        'civil_repo': 'GRONI Belfast (nidirect.gov.uk) post-1922; pre-1922 in Dublin/GRONI',
        'valuation_repo': 'PRONI Belfast (VAL/12/B)',
        'griffiths_years': '1858–1859',
        'catholic_dioceses': ['Derry (cross-border into Donegal & Tyrone)', 'Armagh (southeast Derry e.g. Magherafelt)', 'Connor (Coleraine)'],
        'census_fragments': 'GOLDMINE: Nearly the ENTIRE 1831 Census of County Londonderry survives (census.nationalarchives.ie / PRONI)!',
        'nli_notes': '1831 Derry Census lists heads of household, family counts, servants, and religion (RC/Presbyterian/CoI)! Derry City & Magherafelt Catholic registers on registers.nli.ie.',
    },
    'longford': {
        'county': 'Longford', 'ga': 'An Longfort', 'province': 'Leinster',
        'jurisdiction': 'Republic of Ireland (26 Counties)',
        'civil_repo': 'GRO Roscommon / IrishGenealogy.ie',
        'valuation_repo': 'Valuation Office Dublin',
        'griffiths_years': '1854',
        'catholic_dioceses': ['Ardagh and Clonmacnoise', 'Meath (minor)'],
        'census_fragments': 'Minor fragments; check Edgeworthstown/Granard 1821/1851 OAP extracts.',
        'nli_notes': 'NLI Catholic registers begin ~1790s–1830s (Longford/Templemichael 1791, Granard 1779, Edgeworthstown 1817).',
    },
    'louth': {
        'county': 'Louth', 'ga': 'Lú', 'province': 'Leinster',
        'jurisdiction': 'Republic of Ireland (26 Counties)',
        'civil_repo': 'GRO Roscommon / IrishGenealogy.ie',
        'valuation_repo': 'Valuation Office Dublin',
        'griffiths_years': '1854',
        'catholic_dioceses': ['Armagh (almost all of Louth — cross-border diocese!)', 'Meath (Drogheda St. Mary\'s south of Boyne)'],
        'census_fragments': 'Minor fragments; Drogheda Corporation & Port records.',
        'nli_notes': 'Early NLI Catholic registers (Drogheda St. Peter\'s 1747, Dundalk 1789, Ardee 1762). Boyne river splits Drogheda between Armagh and Meath dioceses!',
    },
    'mayo': {
        'county': 'Mayo', 'ga': 'Maigh Eo', 'province': 'Connacht',
        'jurisdiction': 'Republic of Ireland (26 Counties)',
        'civil_repo': 'GRO Roscommon / IrishGenealogy.ie',
        'valuation_repo': 'Valuation Office Dublin',
        'griffiths_years': '1856–1857',
        'catholic_dioceses': ['Tuam', 'Killala (north Mayo)', 'Achonry (east Mayo)'],
        'census_fragments': '1821/1851 fragments very scarce; check Congested Districts Board (CDB) & Westport Estate papers.',
        'nli_notes': 'Many rural Mayo Catholic registers start 1830s–1860s (Ballina 1824, Westport 1827, Castlebar 1836). Heavy seasonal migration to Scotland/England + Cleveland/Chicago/Pittsburgh emigration.',
    },
    'meath': {
        'county': 'Meath', 'ga': 'An Mhí', 'province': 'Leinster',
        'jurisdiction': 'Republic of Ireland (26 Counties)',
        'civil_repo': 'GRO Roscommon / IrishGenealogy.ie',
        'valuation_repo': 'Valuation Office Dublin',
        'griffiths_years': '1854–1855',
        'catholic_dioceses': ['Meath', 'Armagh (minor north)', 'Dublin (minor south)'],
        'census_fragments': 'GOLDMINE: Extensive 1821 Census fragments survive for ~12+ Co. Meath parishes (Ardcath, Duleek, Navan area, Slane, etc.)!',
        'nli_notes': 'Strong NLI parish coverage (Navan 1782, Trim 1806, Kells 1791, Athboy 1806).',
    },
    'monaghan': {
        'county': 'Monaghan', 'ga': 'Muineachán', 'province': 'Ulster',
        'jurisdiction': 'Republic of Ireland (26 Counties — Ulster RoI!)',
        'civil_repo': 'GRO Roscommon / IrishGenealogy.ie (NOT GRONI Belfast!)',
        'valuation_repo': 'Valuation Office Dublin',
        'griffiths_years': '1860–1861',
        'catholic_dioceses': ['Clogher (cross-border into Fermanagh & Tyrone)'],
        'census_fragments': 'Minor fragments + 1851 OAP extracts.',
        'nli_notes': 'NLI Catholic registers (Monaghan/Rackwallace 1835, Carrickmacross 1811, Clones 1821). Pair with Shirley & Leslie Estate rentals at PRONI/NLI.',
    },
    'offaly': {
        'county': 'Offaly (King\'s County)', 'ga': 'Uíbh Fhailí', 'province': 'Leinster',
        'jurisdiction': 'Republic of Ireland (26 Counties)',
        'civil_repo': 'GRO Roscommon / IrishGenealogy.ie (pre-1922 records indexed as "King\'s County")',
        'valuation_repo': 'Valuation Office Dublin',
        'griffiths_years': '1853–1854',
        'catholic_dioceses': ['Meath', 'Kildare and Leighlin', 'Killaloe (Birr/Shinrone)', 'Ardagh and Clonmacnoise (west)'],
        'census_fragments': 'GOLDMINE: Extensive 1821 Census fragments survive for ~10 King\'s County parishes (Tullamore/Kilbride, Clara/Kilbride, Durrow, etc.)!',
        'nli_notes': 'Search pre-1922 indices under "King\'s County" / "Kings". NLI registers (Tullamore 1809, Birr 1778, Edenderry 1821).',
    },
    'roscommon': {
        'county': 'Roscommon', 'ga': 'Ros Comáin', 'province': 'Connacht',
        'jurisdiction': 'Republic of Ireland (26 Counties)',
        'civil_repo': 'GRO Roscommon / IrishGenealogy.ie (Roscommon town houses Ireland\'s central GRO!)',
        'valuation_repo': 'Valuation Office Dublin',
        'griffiths_years': '1857–1858',
        'catholic_dioceses': ['Elphin', 'Tuam (west)', 'Clonfert (south)', 'Ardagh and Clonmacnoise (east)'],
        'census_fragments': '1821/1851 minor fragments; Strokestown Park Famine Archive (Mahon Estate tenant/emigration lists)!',
        'nli_notes': 'NLI Catholic registers start ~1809–1840s (Roscommon 1809, Boyle 1791, Athlone St. Peter\'s 1814).',
    },
    'sligo': {
        'county': 'Sligo', 'ga': 'Sligeach', 'province': 'Connacht',
        'jurisdiction': 'Republic of Ireland (26 Counties)',
        'civil_repo': 'GRO Roscommon / IrishGenealogy.ie',
        'valuation_repo': 'Valuation Office Dublin',
        'griffiths_years': '1857–1858',
        'catholic_dioceses': ['Elphin', 'Achonry', 'Killala (west Sligo e.g. Easkey/Dromore West)', 'Kilmore (north Sligo minor)'],
        'census_fragments': 'Minor fragments; Palmerston/Templehouse/Gore-Booth estate Famine emigration lists.',
        'nli_notes': 'NLI registers (Sligo Town 1813, Ballymote 1837, Tubbercurry 1835).',
    },
    'tipperary': {
        'county': 'Tipperary', 'ga': 'Tiobraid Árann', 'province': 'Munster',
        'jurisdiction': 'Republic of Ireland (26 Counties)',
        'civil_repo': 'GRO Roscommon / IrishGenealogy.ie (Note: split into North Riding & South Riding 1838–2014)',
        'valuation_repo': 'Valuation Office Dublin + Tipperary Studies (Thurles)',
        'griffiths_years': '1850–1852',
        'catholic_dioceses': ['Cashel and Emly', 'Killaloe (North Tipperary e.g. Nenagh/Roscrea)', 'Waterford and Lismore (South Tipperary e.g. Clonmel/Cahir/Carrick-on-Suir)'],
        'census_fragments': '1851 OAP extracts + 1766 Religious Census (Cashel/Emly — extraordinarily detailed!).',
        'nli_notes': 'Exceptional early Catholic registers (Clonmel St. Mary\'s 1791, Cashel 1792, Thurles 1793, Tipperary Town 1793, Nenagh 1805). Note 3 completely separate dioceses!',
    },
    'tyrone': {
        'county': 'Tyrone', 'ga': 'Tír Eoghain', 'province': 'Ulster',
        'jurisdiction': 'Northern Ireland (6 Counties)',
        'civil_repo': 'GRONI Belfast (nidirect.gov.uk) post-1922; pre-1922 also in Dublin/IrishGenealogy.ie.',
        'valuation_repo': 'PRONI Belfast (VAL/12/B)',
        'griffiths_years': '1858–1860',
        'catholic_dioceses': ['Armagh (east Tyrone)', 'Derry (west/north Tyrone e.g. Strabane/Omagh)', 'Clogher (south Tyrone e.g. Clogher/Fivemiletown/Augher)'],
        'census_fragments': '1821/1851 fragments very limited + PRONI 1851 OAP forms.',
        'nli_notes': 'Three cross-border dioceses meet in Tyrone! Always verify whether a parish belongs to Armagh, Derry, or Clogher on registers.nli.ie.',
    },
    'waterford': {
        'county': 'Waterford', 'ga': 'Port Láirge', 'province': 'Munster',
        'jurisdiction': 'Republic of Ireland (26 Counties)',
        'civil_repo': 'GRO Roscommon / IrishGenealogy.ie',
        'valuation_repo': 'Valuation Office Dublin',
        'griffiths_years': '1848–1851',
        'catholic_dioceses': ['Waterford and Lismore'],
        'census_fragments': 'Check Waterford City/County archives & 1821/1851 OAP extracts.',
        'nli_notes': 'Among Ireland\'s earliest Catholic registers on registers.nli.ie (Waterford Cathedral 1706, St. Patrick\'s 1731, Dungarvan 1787, Lismore 1792). Heavy early 1800s Newfoundland fishing emigration!',
    },
    'westmeath': {
        'county': 'Westmeath', 'ga': 'An Iarmhí', 'province': 'Leinster',
        'jurisdiction': 'Republic of Ireland (26 Counties)',
        'civil_repo': 'GRO Roscommon / IrishGenealogy.ie',
        'valuation_repo': 'Valuation Office Dublin',
        'griffiths_years': '1854–1855',
        'catholic_dioceses': ['Meath', 'Ardagh and Clonmacnoise (west/Athlone east)', 'Elphin (west Shannon)'],
        'census_fragments': 'Minor fragments; check Westmeath County Library & 1851 OAP.',
        'nli_notes': 'Early Catholic registers on registers.nli.ie (Mullingar 1737, Athlone St. Mary\'s 1813, Moate 1790).',
    },
    'wexford': {
        'county': 'Wexford', 'ga': 'Loch Garman', 'province': 'Leinster',
        'jurisdiction': 'Republic of Ireland (26 Counties)',
        'civil_repo': 'GRO Roscommon / IrishGenealogy.ie',
        'valuation_repo': 'Valuation Office Dublin',
        'griffiths_years': '1853–1854',
        'catholic_dioceses': ['Ferns'],
        'census_fragments': 'Minimal 1821–1851 census returns; rich 1798 Rebellion claims/lists.',
        'nli_notes': 'Outstanding early Catholic registers in Ferns Diocese (Wexford Town 1672!, New Ross 1789, Enniscorthy 1795, Gorey 1810).',
    },
    'wicklow': {
        'county': 'Wicklow', 'ga': 'Cill Mhantáin', 'province': 'Leinster',
        'jurisdiction': 'Republic of Ireland (26 Counties)',
        'civil_repo': 'GRO Roscommon / IrishGenealogy.ie',
        'valuation_repo': 'Valuation Office Dublin',
        'griffiths_years': '1852–1854',
        'catholic_dioceses': ['Dublin (north/east/central Wicklow)', 'Ferns (south Wicklow e.g. Carnew/Tinahely)', 'Kildare and Leighlin (west Wicklow e.g. Baltinglass)'],
        'census_fragments': 'Minimal 1821–1851 census returns; Wicklow Family History Centre.',
        'nli_notes': 'Dublin Diocese part is also indexed on IrishGenealogy.ie (Wicklow Town 1747, Bray 1791, Arklow 1813).',
    },
}

COUNTY_ALIASES: dict[str, str] = {
    'queens county': 'laois',
    'queens': 'laois',
    "queen's county": 'laois',
    "queen's": 'laois',
    'kings county': 'offaly',
    'kings': 'offaly',
    "king's county": 'offaly',
    "king's": 'offaly',
    'derry': 'londonderry',
    'county derry': 'londonderry',
    'co derry': 'londonderry',
    'corcaigh': 'cork',
    'ciarrai': 'kerry',
    'luimneach': 'limerick',
    'tiobraid arann': 'tipperary',
    'port lairge': 'waterford',
    'an clar': 'clare',
    'baile atha cliath': 'dublin',
    'gaillimh': 'galway',
    'maigh eo': 'mayo',
    'ros comain': 'roscommon',
    'sligeach': 'sligo',
    'liatroim': 'leitrim',
    'dun na ngall': 'donegal',
    'an cabhan': 'cavan',
    'muineachan': 'monaghan',
    'aontroim': 'antrim',
    'ard mhacha': 'armagh',
    'an dun': 'down',
    'fear manach': 'fermanagh',
    'doire': 'londonderry',
    'tir eoghain': 'tyrone',
    'ceatharlach': 'carlow',
    'cill dara': 'kildare',
    'cill chainnigh': 'kilkenny',
    'an longfort': 'longford',
    'lu': 'louth',
    'an mhi': 'meath',
    'uibh fhaili': 'offaly',
    'an iarmhi': 'westmeath',
    'loch garman': 'wexford',
    'cill mhantain': 'wicklow',
}


def _resolve_county_key(raw: str) -> str:
    norm = strip_accents(raw.strip()).lower()
    norm = re.sub(r'^(county|co\.?)\s+', '', norm).strip()
    norm = re.sub(r'\s+', ' ', norm)
    if norm in IRISH_COUNTIES_32:
        return norm
    if norm in COUNTY_ALIASES:
        return COUNTY_ALIASES[norm]
    for k in IRISH_COUNTIES_32:
        if k in norm:
            return k
    raise ValueError(
        f'Unrecognized Irish county {raw!r}. Provide one of the 32 counties '
        '(including Derry/Londonderry, Laois/Queen\'s, Offaly/King\'s, or Irish name).'
    )


def cmd_decode_irish_hierarchy(args: argparse.Namespace) -> dict[str, Any]:
    key = _resolve_county_key(args.county)
    profile = IRISH_COUNTIES_32[key]

    supplied = {
        'townland': args.townland or None,
        'civil_parish': args.civil_parish or None,
        'catholic_parish': args.catholic_parish or None,
        'poor_law_union_srd': args.plu or None,
        'barony': args.barony or None,
        'county': profile['county'],
        'province': profile['province'],
    }

    mismatch_warnings: list[str] = [
        'CRITICAL BOUNDARY RULE: Civil Parish != Catholic Parish != Poor Law Union (SRD) != Barony.',
    ]
    if args.civil_parish and not args.catholic_parish:
        mismatch_warnings.append(
            f'You supplied Civil Parish "{args.civil_parish}" without a Catholic Parish. Before searching '
            'registers.nli.ie, map the exact Townland -> Civil Parish -> Catholic Parish using the NLI '
            'Interactive Parish Map or Townlands.ie / SWilson.info.'
        )
    if args.catholic_parish and not args.civil_parish:
        mismatch_warnings.append(
            f'You supplied Catholic Parish "{args.catholic_parish}" without a Civil Parish. Before searching '
            'Griffith\'s Valuation or Tithe Applotment Books, map the Townland to its Civil Parish.'
        )
    if args.plu:
        mismatch_warnings.append(
            f'Poor Law Union / SRD "{args.plu}" may straddle county borders! Always search civil births/marriages/'
            'deaths by SRD name rather than filtering strictly by County.'
        )

    year_note = None
    if args.year is not None:
        yr = args.year
        if yr < 1845:
            year_note = (
                f'Year {yr}: Pre-statutory civil registration. Rely on Catholic parish registers (NLI), '
                'Tithe Applotment Books (1823–1837), Registry of Deeds (1708+), surviving 1821/1831/1841 '
                'census fragments, and estate/grand jury records.'
            )
        elif yr < 1864:
            year_note = (
                f'Year {yr}: Non-Catholic marriages registered from April 1845, but Catholic baptisms, '
                'marriages & burials are NOT in civil registration until 1 Jan 1864! Primary sources: '
                'NLI Catholic registers, Griffith\'s Valuation (1847–1864), Famine diaspora ships/Boston Pilot.'
            )
        elif yr <= 1921:
            year_note = (
                f'Year {yr}: Statutory All-Ireland civil registration (births/marriages/deaths from 1864) '
                'archived centrally in Dublin (IrishGenealogy.ie / GRO) PLUS Valuation Revision Books, '
                '1901/1911 censuses, and 1908 Old Age Pension Census Search Forms.'
            )
        else:
            year_note = (
                f'Year {yr}: Post-Partition era (1922+). Co. {profile["county"]} falls under '
                f'{profile["jurisdiction"]}: civil records at {profile["civil_repo"]}. Respect '
                'privacy closure windows (100 yrs births, 75 yrs marriages, 50 yrs deaths).'
            )

    return {
        'status': 'DETERMINISTIC_HIERARCHY_ANALYSIS',
        'county_profile': profile,
        'supplied_jurisdictions': supplied,
        'year_context': year_note,
        'boundary_warnings': mismatch_warnings,
        'six_level_hierarchy_guide': HIERARCHY_LEVELS,
        'recommended_mapping_tools_documented': [
            {'tool': 'Logainm.ie (Placenames Database of Ireland)', 'status': 'DOCUMENTED', 'use': 'Official Irish/English townland, civil parish & barony IDs (linked via Wikidata P5097)'},
            {'tool': 'Townlands.ie (OpenStreetMap Ireland)', 'status': 'DOCUMENTED', 'use': 'Maps every Townland -> Civil Parish -> DED -> Barony -> County'},
            {'tool': 'NLI Catholic Parish Registers (registers.nli.ie)', 'status': 'DOCUMENTED', 'use': 'Interactive Catholic parish map & free digitized microfilm images'},
            {'tool': 'John Grenham Irish Ancestors / SWilson.info', 'status': 'DOCUMENTED', 'use': 'Crosswalks Civil Parish <-> Catholic Parish <-> Poor Law Union'},
        ],
    }


# =============================================================================
# 6. expand-irish-names (Surnames, 40+ Given-Name Clusters, Naming & Latin)
# =============================================================================
IRISH_SURNAME_CLUSTERS: list[dict[str, Any]] = [
    {
        'canonical': "O'Brien", 'gaelic': 'Ó Briain',
        'variants': ["O'Brien", 'OBrien', 'Brien', 'Bryan', 'Bryant', "O'Bryan", 'Brine'],
        'note': "Frequent 19th-century US/UK O'-dropping to Brien/Bryan.",
    },
    {
        'canonical': "O'Sullivan", 'gaelic': 'Ó Súilleabháin',
        'variants': ["O'Sullivan", 'OSullivan', 'Sullivan', 'Sullavan', 'Silivan', 'Sulevan'],
        'note': "In US/British records, O' was routinely dropped to Sullivan.",
    },
    {
        'canonical': "O'Connor", 'gaelic': 'Ó Conchobhair',
        'variants': ["O'Connor", 'OConnor', 'Connor', 'Conor', 'Conners', 'Connors', "O'Conner"],
        'note': "Prefix-dropped to Connor/Connors; overlaps with English/Scottish Conner.",
    },
    {
        'canonical': "O'Neill", 'gaelic': 'Ó Néill',
        'variants': ["O'Neill", 'ONeill', 'Neill', 'Neal', 'Neale', 'Neil', "O'Neal", 'McNeill'],
        'note': "Frequently recorded without O' as Neill/Neal.",
    },
    {
        'canonical': "O'Reilly", 'gaelic': 'Ó Raghallaigh',
        'variants': ["O'Reilly", 'OReilly', 'Reilly', 'Rielly', 'Riley', 'Reily', 'Raleigh'],
        'note': "Cavan/Longford/Meath cluster; Americanized heavily to Riley.",
    },
    {
        'canonical': "O'Donnell", 'gaelic': 'Ó Domhnaill',
        'variants': ["O'Donnell", 'ODonnell', 'Donnell', 'Donald', 'McDonnell', 'O Donnell'],
        'note': "Donegal/Tipperary/Clare cluster; prefix often dropped to Donnell.",
    },
    {
        'canonical': "O'Doherty", 'gaelic': 'Ó Dochartaigh',
        'variants': ["O'Doherty", 'ODoherty', 'Doherty', 'Dougherty', 'Dogherty', 'Docherty', 'Daugherty'],
        'note': "Inishowen/Donegal/Derry core; US/Scottish spelling shifts to Dougherty/Docherty.",
    },
    {
        'canonical': "O'Connell", 'gaelic': 'Ó Conaill',
        'variants': ["O'Connell", 'OConnell', 'Connell', 'Connel', 'Conwell'],
        'note': "Kerry/Clare/Cork cluster; prefix often dropped to Connell.",
    },
    {
        'canonical': "O'Kelly", 'gaelic': 'Ó Ceallaigh',
        'variants': ["O'Kelly", 'OKelly', 'Kelly', 'Kelley', 'Kiely', 'Keeley'],
        'note': "Nearly universal dropping of O' to Kelly/Kelley by 1800.",
    },
    {
        'canonical': "O'Callaghan", 'gaelic': 'Ó Ceallacháin',
        'variants': ["O'Callaghan", 'OCallaghan', 'Callaghan', 'Callahan', 'Calahan', 'Kelaghan'],
        'note': "Cork/Limerick cluster; US phonetic shift Callaghan -> Callahan.",
    },
    {
        'canonical': "O'Mahony", 'gaelic': 'Ó Mathghamhna',
        'variants': ["O'Mahony", 'OMahony', 'Mahony', 'Mahoney', 'Mahon', 'Mathews'],
        'note': "West Cork/Kerry; O' dropped to Mahony/Mahoney.",
    },
    {
        'canonical': "O'Shea", 'gaelic': 'Ó Séaghdha',
        'variants': ["O'Shea", 'OShea', 'Shea', 'Shee', 'Shay'],
        'note': "Kerry/Kilkenny/Tipperary; drops O' to Shea/Shay.",
    },
    {
        'canonical': "O'Leary", 'gaelic': 'Ó Laoghaire',
        'variants': ["O'Leary", 'OLeary', 'Leary', 'Lary'],
        'note': "Cork/Kerry; drops O' to Leary.",
    },
    {
        'canonical': "O'Rourke", 'gaelic': 'Ó Ruairc',
        'variants': ["O'Rourke", 'ORourke', 'Rourke', 'Rorke', 'Roarke', 'Roark', 'Rork'],
        'note': "Leitrim/Cavan/Longford; drops O' to Rourke/Roark.",
    },
    {
        'canonical': "O'Driscoll", 'gaelic': 'Ó hEidirsceoil',
        'variants': ["O'Driscoll", 'ODriscoll', 'Driscoll', 'Driskell'],
        'note': "West Cork maritime clan; drops O' to Driscoll.",
    },
    {
        'canonical': "O'Keeffe", 'gaelic': 'Ó Caoimh',
        'variants': ["O'Keeffe", 'OKeeffe', "O'Keefe", 'Keeffe', 'Keefe', 'Keef'],
        'note': "Cork/Waterford; drops O' to Keeffe/Keefe.",
    },
    {
        'canonical': "O'Carroll", 'gaelic': 'Ó Cearbhaill',
        'variants': ["O'Carroll", 'OCarroll', 'Carroll', 'Carrol', 'Carrell'],
        'note': "Offaly/Tipperary/Louth; almost universally Carroll.",
    },
    {
        'canonical': 'Murphy', 'gaelic': 'Ó Murchadha / Mac Murchadha',
        'variants': ['Murphy', 'Murphey', 'Morphey', 'Murphie', 'Morrow', 'MacMurphy'],
        'note': "Most common Irish surname; Wexford/Cork/Armagh independent origins.",
    },
    {
        'canonical': 'McCarthy', 'gaelic': 'Mac Cárthaigh',
        'variants': ['McCarthy', 'MacCarthy', 'Carthy', 'Carty', 'McCarty', 'MacCarty'],
        'note': "Cork/Kerry; prefix-dropped to Carthy/Carty or Anglicized McCarty.",
    },
    {
        'canonical': 'McNamara', 'gaelic': 'Mac Conmara',
        'variants': ['McNamara', 'MacNamara', 'Macnamara', 'Namara', 'McNamarra'],
        'note': "Clare core; occasional Mac-drop to Namara in early 19th-c. records.",
    },
    {
        'canonical': 'McGowan', 'gaelic': 'Mac Gabhann',
        'variants': ['McGowan', 'MacGowan', 'Gowan', 'Magowan', 'Smith', 'Smyth'],
        'note': "CRITICAL CALQUE: Mac Gabhann ('son of the smith') was frequently translated to Smith/Smyth in Cavan/Leitrim/Monaghan!",
    },
    {
        'canonical': 'McLoughlin', 'gaelic': 'Mac Lochlainn',
        'variants': ['McLoughlin', 'MacLoughlin', 'McLaughlin', 'MacLaughlin', 'Loughlin', 'Laughlin', "O'Loughlin"],
        'note': "Donegal/Derry/Leitrim vs Clare (O'Loughlin).",
    },
    {
        'canonical': 'McMahon', 'gaelic': 'Mac Mathghamhna',
        'variants': ['McMahon', 'MacMahon', 'Mahon', 'MacMann', 'McMann'],
        'note': "Clare vs Monaghan distinct septs; US records often write McMann.",
    },
    {
        'canonical': 'McGuire', 'gaelic': 'Mag Uidhir',
        'variants': ['McGuire', 'Maguire', 'MacGuire', 'Guire', 'Gwire'],
        'note': "Fermanagh royal sept; Mag- vs Mc- alternating freely in parish registers.",
    },
    {
        'canonical': 'McDermott', 'gaelic': 'Mac Diarmada',
        'variants': ['McDermott', 'MacDermott', 'McDermot', 'Dermot', 'Dermott'],
        'note': "Roscommon/Sligo core.",
    },
    {
        'canonical': 'McKenna', 'gaelic': 'Mac Cionaoith',
        'variants': ['McKenna', 'MacKenna', 'Kenna', 'Kinney', 'McKenney'],
        'note': "Monaghan/Tyrone/Kerry.",
    },
    {
        'canonical': 'Gallagher', 'gaelic': 'Ó Gallchobhair',
        'variants': ['Gallagher', 'Gallaher', 'Gallacher', 'Galleher', 'Goligher'],
        'note': "Donegal/Sligo; medial 'gh' often silent or written 'h'/'ch'.",
    },
    {
        'canonical': 'Kavanagh', 'gaelic': 'Caomhánach',
        'variants': ['Kavanagh', 'Cavanagh', 'Kavenagh', 'Cavenaugh', 'Kavanaugh', 'Cavanaugh'],
        'note': "Wexford/Carlow/Wicklow royal MacMurrough Kavanagh sept.",
    },
    {
        'canonical': 'Byrne', 'gaelic': 'Ó Broin',
        'variants': ['Byrne', 'Byrnes', 'Birne', 'Burne', 'Burns', 'Beirne', "O'Byrne"],
        'note': "Wicklow/Wexford/Dublin (Byrne) vs Roscommon (Beirne) vs Burns.",
    },
    {
        'canonical': 'Walsh', 'gaelic': 'Breatnach',
        'variants': ['Walsh', 'Walshe', 'Welsh', 'Welch', 'Brannagh', 'Breathnach'],
        'note': "Means 'Welshman/Briton' (Cambro-Norman arrivals); Irish speakers used Brannagh.",
    },
    {
        'canonical': 'Burke', 'gaelic': 'de Búrca',
        'variants': ['Burke', 'Bourke', 'Burk', 'de Burgo', 'deBurca'],
        'note': "Hiberno-Norman; Galway/Mayo/Tipperary; Bourke common in Limerick/Tipperary.",
    },
    {
        'canonical': 'Fitzgerald', 'gaelic': 'Mac Gearailt',
        'variants': ['Fitzgerald', 'FitzGerald', 'Fitzgerrold', 'Gerald', 'MacGearailt'],
        'note': "Hiberno-Norman Fitz- ('son of'); Kildare, Limerick, Kerry, Cork.",
    },
    {
        'canonical': 'Fitzpatrick', 'gaelic': 'Mac Giolla Phádraig',
        'variants': ['Fitzpatrick', 'FitzPatrick', 'Patrick', 'Kilpatrick', 'MacGilpatrick'],
        'note': "Only native Gaelic (Osraige/Laois) surname to adopt Norman Fitz- prefix!",
    },
    {
        'canonical': 'Ryan', 'gaelic': 'Ó Maoilriain / Ó Riain',
        'variants': ['Ryan', 'Ryane', 'Mulryan', 'O\'Ryan'],
        'note': "Tipperary/Limerick/Wexford; earlier forms include Mulryan.",
    },
    {
        'canonical': 'Lynch', 'gaelic': 'Ó Loingsigh / de Línse',
        'variants': ['Lynch', 'Linch', 'Linsch', 'Linche'],
        'note': "Cork/Clare/Cavan Gaelic vs Galway Tribe Hiberno-Norman.",
    },
    {
        'canonical': 'Doyle', 'gaelic': 'Ó Dubhghaill',
        'variants': ['Doyle', 'Doil', 'Doyl', 'Doyles'],
        'note': "Wexford/Wicklow/Carlow core ('dark foreigner').",
    },
    {
        'canonical': 'Nolan', 'gaelic': 'Ó Nualláin',
        'variants': ['Nolan', 'Knowlan', 'Nowlan', 'Knowlen', 'Noland'],
        'note': "Carlow/Wexford/Mayo; 18th/19th-c. phonetic Nowlan/Knowlan.",
    },
    {
        'canonical': 'Flaherty', 'gaelic': 'Ó Flaithbheartaigh',
        'variants': ['Flaherty', 'O\'Flaherty', 'Laverty', 'Flaharty', 'Lafferty'],
        'note': "Connemara/Galway (Flaherty) vs Ulster (Laverty/Lafferty).",
    },
    {
        'canonical': 'Brennan', 'gaelic': 'Ó Braonáin / Mac Branáin',
        'variants': ['Brennan', 'Brannan', 'Brannon', 'Brenan', 'Brennans'],
        'note': "Kilkenny/Laois/Roscommon/Sligo.",
    },
    {
        'canonical': 'Kennedy', 'gaelic': 'Ó Cinnéide',
        'variants': ['Kennedy', 'Kenedy', 'Canady', 'Kenady', 'O\'Kennedy'],
        'note': "Ormond/North Tipperary/Clare Gaelic sept (distinct from Scottish Kennedy).",
    },
    {
        'canonical': 'Daly', 'gaelic': 'Ó Dálaigh',
        'variants': ['Daly', 'Daley', 'Daily', 'Dailey', 'Dawley'],
        'note': "Bardic dynasty across Cork, Clare, Westmeath, Galway.",
    },
    {
        'canonical': 'Quinn', 'gaelic': 'Ó Cuinn',
        'variants': ['Quinn', 'Quin', 'Quinne', 'O\'Quinn'],
        'note': "Tyrone, Clare, Longford.",
    },
    {
        'canonical': 'Flynn', 'gaelic': 'Ó Floinn',
        'variants': ['Flynn', 'Flinn', 'Flyn', 'O\'Flynn'],
        'note': "Cork/Waterford/Roscommon.",
    },
    {
        'canonical': 'Healy', 'gaelic': 'Ó hÉalaighthe / Ó hÉilidhe',
        'variants': ['Healy', 'Healey', 'Haley', 'Haly', 'Hely'],
        'note': "Cork/Kerry/Sligo.",
    },
]

# 40 rich given-name interchangeability & Anglicization clusters
IRISH_GIVEN_NAME_CLUSTERS: list[dict[str, Any]] = [
    {'id': 1, 'gaelic': 'Bríd / Brigid', 'latin': 'Brigida / Birgitta', 'gender': 'F',
     'variants': ['Bridget', 'Brigid', 'Bríd', 'Delia', 'Biddy', 'Bedelia', 'Bride', 'Bridie'],
     'note': 'Classic 19th-century US/Irish shift: Bridget/Biddy was routinely gentrified to Delia or Bedelia in American censuses & directories.'},
    {'id': 2, 'gaelic': 'Onóra / Nóra', 'latin': 'Honoria / Nora', 'gender': 'F',
     'variants': ['Honora', 'Honor', 'Honoria', 'Nora', 'Norah', 'Nóra', 'Hannah', 'Anna', 'Nannie', 'Nonie'],
     'note': 'Honora/Nora/Hannah interchange freely across Irish parish baptisms and US manifests.'},
    {'id': 3, 'gaelic': 'Tadhg', 'latin': 'Thaddaeus / Timotheus', 'gender': 'M',
     'variants': ['Tadhg', 'Teague', 'Timothy', 'Thaddeus', 'Thady', 'Tim', 'Tige'],
     'note': 'Tadhg has no exact English cognate so priests & clerks substituted Timothy or Thaddeus (especially in Cork/Kerry).'},
    {'id': 4, 'gaelic': 'Diarmaid / Diarmuid', 'latin': 'Dermitius / Jeremias', 'gender': 'M',
     'variants': ['Diarmuid', 'Diarmaid', 'Dermot', 'Dermott', 'Jeremiah', 'Jerry', 'Darby', 'Jerome'],
     'note': 'CRITICAL MUNSTER TRAP: Diarmuid in Kerry/Cork/Limerick was routinely Anglicized as Jeremiah/Jerry or Darby!'},
    {'id': 5, 'gaelic': 'Siobhán', 'latin': 'Joanna / Susanna', 'gender': 'F',
     'variants': ['Siobhán', 'Siobhan', 'Joan', 'Johanna', 'Joanna', 'Hannah', 'Judith', 'Julia', 'Judy', 'Susan', 'Chevonne'],
     'note': 'Siobhán crosses into Joan, Johanna, Hannah, and (especially in 18th/19th-c. Ireland) Judith/Judy/Julia!'},
    {'id': 6, 'gaelic': 'Eoghan', 'latin': 'Eugenius / Audoenus', 'gender': 'M',
     'variants': ['Eoghan', 'Owen', 'Eugene', 'Eoin'],
     'note': 'Eoghan was Anglicized as both Owen and Eugene (Latin Eugenius in parish registers).'},
    {'id': 7, 'gaelic': 'Aodh', 'latin': 'Hugo / Aidanus', 'gender': 'M',
     'variants': ['Aodh', 'Hugh', 'Hughie', 'Aidan', 'Edan', 'Eda'],
     'note': 'Gaelic Aodh was almost universally rendered as Hugh in English and Hugo in Latin.'},
    {'id': 8, 'gaelic': 'Domhnall / Dónal', 'latin': 'Donaldus / Daniel', 'gender': 'M',
     'variants': ['Domhnall', 'Dónal', 'Donal', 'Daniel', 'Dan', 'Donald'],
     'note': 'In Munster/Leinster, Domhnall/Dónal was nearly always Anglicized as Daniel rather than Donald.'},
    {'id': 9, 'gaelic': 'Cormac', 'latin': 'Cormacus / Carolus', 'gender': 'M',
     'variants': ['Cormac', 'Cormack', 'Charles', 'Charlie'],
     'note': 'Cormac (like Cathal and Toirdhealbhach) was frequently Anglicized as Charles!'},
    {'id': 10, 'gaelic': 'Sinéad', 'latin': 'Jana / Joanna', 'gender': 'F',
     'variants': ['Sinéad', 'Sinead', 'Jane', 'Jean', 'Janet', 'Jenny', 'Jennie'],
     'note': 'Sinéad is the Irish form of Janet/Jane/Jean.'},
    {'id': 11, 'gaelic': 'Gráinne', 'latin': 'Gratia', 'gender': 'F',
     'variants': ['Gráinne', 'Grainne', 'Grace', 'Gracie', 'Gertrude', 'Gertie'],
     'note': 'Gráinne ("grain/love") was conventionally Anglicized as Grace (occasionally Gertrude).'},
    {'id': 12, 'gaelic': 'Ruaidhrí', 'latin': 'Rodericus', 'gender': 'M',
     'variants': ['Ruaidhrí', 'Ruairí', 'Rory', 'Roger', 'Roderick'],
     'note': 'Irish Ruaidhrí/Rory was routinely recorded in English legal & census records as Roger or Roderick.'},
    {'id': 13, 'gaelic': 'Toirdhealbhach', 'latin': 'Terentius', 'gender': 'M',
     'variants': ['Toirdhealbhach', 'Turlough', 'Terence', 'Terry', 'Charles'],
     'note': 'Toirdhealbhach/Turlough was standardly Anglicized as Terence (or occasionally Charles).'},
    {'id': 14, 'gaelic': 'Máire', 'latin': 'Maria', 'gender': 'F',
     'variants': ['Máire', 'Maire', 'Mary', 'Maria', 'Molly', 'Maureen', 'May', 'Mollie', 'Minnie'],
     'note': 'Beware Latin Maria covering both Mary and Máire; nicknames Molly/Polly/Maureen/Minnie.'},
    {'id': 15, 'gaelic': 'Máiréad', 'latin': 'Margarita', 'gender': 'F',
     'variants': ['Máiréad', 'Mairead', 'Margaret', 'Maggie', 'Peggy', 'Peg', 'Madge', 'Rita'],
     'note': 'Margaret alternates with Peggy/Maggie/Madge across civil and church records.'},
    {'id': 16, 'gaelic': 'Caitlín / Caitríona', 'latin': 'Catharina', 'gender': 'F',
     'variants': ['Caitlín', 'Caitríona', 'Catherine', 'Katharine', 'Kathleen', 'Kate', 'Kitty', 'Katie'],
     'note': 'Catherine, Kathleen, Kate, and Kitty frequently refer to the same individual across 1901/1911 censuses.'},
    {'id': 17, 'gaelic': 'Eibhlín', 'latin': 'Helena / Eleonora', 'gender': 'F',
     'variants': ['Eibhlín', 'Eileen', 'Ellen', 'Helen', 'Eleanor', 'Ellie', 'Nellie', 'Nora', 'Lena'],
     'note': 'Ellen, Eileen, Helen, Eleanor, and Nellie interchange constantly in Irish and US records.'},
    {'id': 18, 'gaelic': 'Sorcha', 'latin': 'Sara', 'gender': 'F',
     'variants': ['Sorcha', 'Sarah', 'Sara', 'Sally', 'Sadie'],
     'note': 'Sorcha was almost universally rendered as Sarah/Sally/Sadie.'},
    {'id': 19, 'gaelic': 'Úna', 'latin': 'Una / Winifreda / Agnes', 'gender': 'F',
     'variants': ['Úna', 'Una', 'Oonagh', 'Winifred', 'Winnie', 'Agnes', 'Juno'],
     'note': 'Connacht/Ulster Úna was regularly Anglicized as Winifred or Agnes!'},
    {'id': 20, 'gaelic': 'Méabh / Meadhbh', 'latin': 'Mabilia', 'gender': 'F',
     'variants': ['Méabh', 'Maeve', 'Meave', 'Mabel', 'Maud', 'Maude', 'Madge'],
     'note': 'Pre-1920 Maeve often appears as Mabel or Maud in civil records.'},
    {'id': 21, 'gaelic': 'Róis / Róisín', 'latin': 'Rosa', 'gender': 'F',
     'variants': ['Róis', 'Róisín', 'Roisin', 'Rose', 'Rosa', 'Rosaleen', 'Rosanna'],
     'note': 'Róis/Róisín recorded as Rose or Rosanna.'},
    {'id': 22, 'gaelic': 'Gobnait', 'latin': 'Gobneta / Abigail / Debora', 'gender': 'F',
     'variants': ['Gobnait', 'Gobinet', 'Abigail', 'Abbey', 'Deborah', 'Debby', 'Webbie'],
     'note': 'West Cork/Kerry saint name Gobnait (Ballyvourney!) was Anglicized as Abigail/Abbey or Deborah!'},
    {'id': 23, 'gaelic': 'Fionnuala', 'latin': 'Penelope / Flora', 'gender': 'F',
     'variants': ['Fionnuala', 'Nuala', 'Fenella', 'Finola', 'Flora', 'Penelope', 'Fanny'],
     'note': 'Fionnuala Anglicized as Flora, Penelope, or Fanny.'},
    {'id': 24, 'gaelic': 'Sadhbh', 'latin': 'Sabina / Sophia', 'gender': 'F',
     'variants': ['Sadhbh', 'Sive', 'Sabina', 'Sophia', 'Sally', 'Sarah'],
     'note': 'Sadhbh ("sweet") rendered as Sabina, Sophia, or Sarah/Sally.'},
    {'id': 25, 'gaelic': 'Lasairfhíona', 'latin': 'Sara / Winifreda', 'gender': 'F',
     'variants': ['Lasairfhíona', 'Lassarina', 'Sarah', 'Sally', 'Winifred'],
     'note': 'Connacht/Roscommon name Lasairfhíona shortened/Anglicized to Sarah or Winifred.'},
    {'id': 26, 'gaelic': 'Pádraig', 'latin': 'Patricius', 'gender': 'M',
     'variants': ['Pádraig', 'Padraic', 'Patrick', 'Pat', 'Paddy', 'Patsy', 'Peter'],
     'note': 'Watch rare US confusion of Pat/Patsy or Peadar vs Pádraig (Patrick vs Peter).'},
    {'id': 27, 'gaelic': 'Seán / Eoin', 'latin': 'Joannes / Johannes', 'gender': 'M',
     'variants': ['Seán', 'Sean', 'John', 'Shane', 'Shaun', 'Jack', 'Johnny'],
     'note': 'Note Latin Joannes (John) vs Joanna (Joan/Johanna) — check gender ending!'},
    {'id': 28, 'gaelic': 'Séamus', 'latin': 'Jacobus', 'gender': 'M',
     'variants': ['Séamus', 'Seamus', 'James', 'Jemmy', 'Jimmy', 'Hamish'],
     'note': 'In Catholic Latin registers, James is ALWAYS Jacobus (not Jacob!).'},
    {'id': 29, 'gaelic': 'Uilliam / Liam', 'latin': 'Gulielmus / Wilhelmus', 'gender': 'M',
     'variants': ['Uilliam', 'Liam', 'William', 'Bill', 'Billy', 'Willie'],
     'note': 'Latin Gulielmus in Catholic baptisms/marriages.'},
    {'id': 30, 'gaelic': 'Peadar', 'latin': 'Petrus', 'gender': 'M',
     'variants': ['Peadar', 'Peter', 'Pierce', 'Piers'],
     'note': 'Norman Piers/Pierce often overlaps with Peadar/Peter.'},
    {'id': 31, 'gaelic': 'Mícheál / Maolmhuire', 'latin': 'Michael', 'gender': 'M',
     'variants': ['Mícheál', 'Michael', 'Mick', 'Myles', 'Miles', 'Maolmhuire'],
     'note': 'Myles/Miles frequently Anglicizes Gaelic Maolmhuire ("servant of Mary") and overlaps with Michael.'},
    {'id': 32, 'gaelic': 'Muiris', 'latin': 'Mauritius', 'gender': 'M',
     'variants': ['Muiris', 'Maurice', 'Morris', 'Moses'],
     'note': 'Maurice and Morris interchange constantly; occasionally written Moses in 19th-c. US records.'},
    {'id': 33, 'gaelic': 'Conchobhar', 'latin': 'Cornelius / Conall', 'gender': 'M',
     'variants': ['Conchobhar', 'Conor', 'Connor', 'Cornelius', 'Con', 'Connie'],
     'note': 'CRITICAL MUNSTER TRAP: Conchobhar (Con) was overwhelmingly Anglicized as Cornelius in Cork/Kerry/Tipperary!'},
    {'id': 34, 'gaelic': 'Cathal', 'latin': 'Carolus', 'gender': 'M',
     'variants': ['Cathal', 'Cahal', 'Charles', 'Charlie'],
     'note': 'Cathal Anglicized as Charles (Latin Carolus).'},
    {'id': 35, 'gaelic': 'Donnchadh', 'latin': 'Dionysius / Donatus', 'gender': 'M',
     'variants': ['Donnchadh', 'Denis', 'Dennis', 'Donough', 'Duncan'],
     'note': 'CRITICAL: Donnchadh was Anglicized as Denis/Dennis (Latin Dionysius in Catholic registers)!'},
    {'id': 36, 'gaelic': 'Éamonn', 'latin': 'Edmundus / Edvardus', 'gender': 'M',
     'variants': ['Éamonn', 'Eamon', 'Edmond', 'Edmund', 'Edward', 'Ned'],
     'note': 'Edmond, Edmund, and Edward interchange freely for the same ancestor in 19th-c. Ireland.'},
    {'id': 37, 'gaelic': 'Colm / Maolcholm', 'latin': 'Columba', 'gender': 'M',
     'variants': ['Colm', 'Colum', 'Columba', 'Callum', 'Malcolm'],
     'note': 'Donegal/Connacht Colm or Malcolm.'},
    {'id': 38, 'gaelic': 'Lughaidh', 'latin': 'Ludovicus', 'gender': 'M',
     'variants': ['Lughaidh', 'Louis', 'Lewis', 'Aloysius'],
     'note': 'Louis and Lewis interchange; Latin Ludovicus.'},
    {'id': 39, 'gaelic': 'Fearghal / Fearghas', 'latin': 'Fergallus / Fergusius', 'gender': 'M',
     'variants': ['Fearghal', 'Farrell', 'Fergal', 'Fergus', 'Ferdinand'],
     'note': 'Connacht/Leinster Fearghal -> Farrell/Ferdinand.'},
    {'id': 40, 'gaelic': 'Áine', 'latin': 'Anna / Anastasia', 'gender': 'F',
     'variants': ['Áine', 'Aine', 'Anne', 'Ann', 'Annie', 'Hannah', 'Anastasia', 'Statia'],
     'note': 'Áine Anglicized as Anne/Hannah (or occasionally Anastasia in Leinster/Kilkenny/Wexford).'},
]

TRADITIONAL_IRISH_NAMING_PATTERN: dict[str, Any] = {
    'sons': [
        '1st son -> Paternal grandfather (father\'s father)',
        '2nd son -> Maternal grandfather (mother\'s father)',
        '3rd son -> Father',
        '4th son -> Father\'s eldest brother (paternal uncle)',
        '5th son -> Mother\'s eldest brother (maternal uncle)',
    ],
    'daughters': [
        '1st daughter -> Maternal grandmother (mother\'s mother)',
        '2nd daughter -> Paternal grandmother (father\'s mother)',
        '3rd daughter -> Mother',
        '4th daughter -> Mother\'s eldest sister (maternal aunt)',
        '5th daughter -> Father\'s eldest sister (paternal aunt)',
    ],
    'forensic_rules_and_traps': [
        'Strong Clue, Not Absolute Proof: Families across Munster, Connacht, Leinster, and Ulster followed this pattern ~60–75% of the time in 1800–1900, making it a Tier B/C hypothesis generator for finding missing grandparents.',
        'Child-Death Reuse Trap: If the 1st son ("John") died in infancy, the very next son born was frequently ALSO named "John" to preserve the grandfather\'s name. Finding two "Johns" in one baptismal register usually marks an unrecorded infant burial!',
        'Saint\'s Day & Godparent Override: Children born on major feast days (Patrick, Brigid, John the Baptist, Stephen, Christmas/Noel) or sponsored by a wealthy/respected patron sometimes took the saint\'s or sponsor\'s name instead.',
    ],
}

LATIN_CATHOLIC_REGISTER_GLOSSARY: list[dict[str, str]] = [
    {'latin': 'filius legitimus / filia legitima (fil. leg.)', 'english': 'legitimate son / legitimate daughter (born to canonically married parents)'},
    {'latin': 'illegitimus / spurius / naturalis', 'english': 'born outside canonical marriage (often omits father or marks putative father)'},
    {'latin': 'sponsores / patrini / susceptores (Sp. / Pat.)', 'english': 'godparents / baptismal sponsors (high-value FAN-club clues — often aunts, uncles, or grandparents!)'},
    {'latin': 'de [Townland]', 'english': 'of / resident in [Townland] (essential for separating same-name couples in one parish)'},
    {'latin': 'uxor / conjux / coniuges', 'english': 'wife / spouse / married couple'},
    {'latin': 'vidua / relictus / relicta', 'english': 'widow / widower (indicates a previous marriage — check earlier marriage registers!)'},
    {'latin': 'dispensatio in 3º / 4º gradu consanguinitatis (vel affinitatis)', 'english': 'papal/episcopal dispensation for 3rd- or 4th-degree blood kinship (2nd/3rd cousins) or affinity (in-laws)'},
    {'latin': 'sub conditione', 'english': 'baptized conditionally (often when a lay midwife baptized a sickly newborn at home, or a convert)'},
    {'latin': 'in articulo mortis', 'english': 'at the point of death (emergency baptism or marriage)'},
    {'latin': 'matrimonio juncti sunt / contraxerunt matrimonium', 'english': 'were joined in marriage'},
    {'latin': 'testes / praesentibus testibus', 'english': 'marriage witnesses (nearly always siblings, parents, or close neighbors)'},
    {'latin': 'parochus / sacerdos / curatus (P.P. / C.C.)', 'english': 'parish priest / officiating priest / curate'},
    {'latin': 'eodem die / die mensis / anno Domini', 'english': 'on the same day / on the [X] day of the month / in the year of the Lord'},
    {'latin': 'natus / nata', 'english': 'born (rarely recorded in early Irish registers unless noted separately from baptism date)'},
    {'latin': 'olim / alias', 'english': 'formerly / otherwise known as (flags maiden name or Irish/English alias)'},
    {'latin': 'bannorum proclamatione / sine bannis', 'english': 'with publication of marriage banns / without banns (dispensation)'},
]


def _match_surname_clusters(tokens: list[str]) -> list[dict[str, Any]]:
    matched: list[dict[str, Any]] = []
    seen: set[str] = set()
    norm_tokens = [strip_accents(t).lower().replace("'", '').replace('-', '') for t in tokens if t]
    for cl in IRISH_SURNAME_CLUSTERS:
        cand_norms = {
            strip_accents(v).lower().replace("'", '').replace('-', '')
            for v in ([cl['canonical']] + cl['variants'])
        }
        # Also match prefix-stripped versions for O'/Mc/Mac
        expanded_norms = set(cand_norms)
        for cn in cand_norms:
            for pref in ('o', 'mc', 'mac', 'fitz', 'mag'):
                if cn.startswith(pref) and len(cn) > len(pref) + 2:
                    expanded_norms.add(cn[len(pref):])
        if any(nt in expanded_norms for nt in norm_tokens):
            if cl['canonical'] not in seen:
                seen.add(cl['canonical'])
                matched.append(cl)
    return matched


def _generate_prefix_variants(token: str) -> list[str]:
    clean = token.strip()
    norm = strip_accents(clean)
    low = norm.lower()
    variants: list[str] = [clean]
    if low.startswith("o'") or low.startswith('o’'):
        stem = norm[2:]
        variants.extend([f"O'{stem}", f'O{stem}', f'O {stem}', stem, f'Ó {stem}'])
    elif low.startswith('mc') and len(norm) > 4:
        stem = norm[2:]
        variants.extend([f'Mc{stem}', f'Mac{stem}', f'Mac {stem}', f'Mc {stem}', stem])
    elif low.startswith('mac') and len(norm) > 5:
        stem = norm[3:]
        variants.extend([f'Mac{stem}', f'Mc{stem}', f'Mac {stem}', stem])
    elif low.startswith('fitz') and len(norm) > 5:
        stem = norm[4:]
        variants.extend([f'Fitz{stem}', f'Fitz-{stem}', f'Fitz {stem}', stem])
    elif low.startswith('de ') and len(norm) > 4:
        stem = norm[3:]
        variants.extend([f'de {stem}', f'De {stem}', stem])
    elif len(norm) >= 4 and not any(low.startswith(p) for p in ('mc', 'mac', 'o\'', 'fitz')):
        cap = norm[0].upper() + norm[1:]
        variants.extend([f"O'{cap}", f'Mc{cap}', f'Mac{cap}'])
    # Deduplicate preserving order
    out: list[str] = []
    seen_low: set[str] = set()
    for v in variants:
        vl = v.lower()
        if vl not in seen_low:
            seen_low.add(vl)
            out.append(v)
    return out


def _match_given_clusters(tokens: list[str]) -> list[dict[str, Any]]:
    matched: list[dict[str, Any]] = []
    seen: set[int] = set()
    norm_tokens = [strip_accents(t).lower() for t in tokens if t]
    for cl in IRISH_GIVEN_NAME_CLUSTERS:
        cand_norms = {
            strip_accents(v).lower()
            for v in cl['variants'] + [p.strip() for p in cl['gaelic'].split('/')] + [p.strip() for p in cl['latin'].split('/')]
        }
        if any(nt in cand_norms for nt in norm_tokens):
            if cl['id'] not in seen:
                seen.add(cl['id'])
                matched.append(cl)
    return matched


def cmd_expand_irish_names(args: argparse.Namespace) -> dict[str, Any]:
    raw_name = args.name.strip()
    if not raw_name:
        raise ValueError('Provide --name for expand-irish-names.')

    tokens = [t for t in re.split(r'\s+', raw_name) if t]
    mode = args.mode

    given_matches = [] if mode == 'surname' else _match_given_clusters(tokens)
    surname_matches = [] if mode == 'forename' else _match_surname_clusters(tokens)

    # Generate algorithmic prefix/Gaelic variants for the likely surname token
    surname_token = tokens[-1] if len(tokens) > 1 or mode == 'surname' else (tokens[0] if not given_matches else '')
    prefix_variants = _generate_prefix_variants(surname_token) if surname_token else []

    boolean_parts: list[str] = []
    if given_matches:
        g_terms = sorted({v for gm in given_matches for v in gm['variants']})
        boolean_parts.append('(' + ' OR '.join(f'"{g}"' if ' ' in g else g for g in g_terms[:10]) + ')')
    if surname_matches:
        s_terms = sorted({v for sm in surname_matches for v in sm['variants']})
        boolean_parts.append('(' + ' OR '.join(f'"{s}"' if ' ' in s else s for s in s_terms[:12]) + ')')
    elif prefix_variants:
        boolean_parts.append('(' + ' OR '.join(f'"{p}"' if ' ' in p else p for p in prefix_variants[:10]) + ')')

    return {
        'status': 'DETERMINISTIC_NAME_EXPANSION',
        'input_name': raw_name,
        'mode': mode,
        'matched_given_name_clusters': given_matches,
        'matched_surname_clusters': surname_matches,
        'algorithmic_surname_prefix_variants': prefix_variants,
        'gaelic_feminine_prefix_note': (
            'In Irish-language (ga) records, daughters/wives take Ní (for Ó surnames, e.g. Ó Briain -> Ní Bhriain) '
            'or Nic (for Mac surnames, e.g. Mac Cárthaigh -> Nic Cárthaigh), with eclipsis/lenition!'
        ),
        'suggested_boolean_query': ' AND '.join(boolean_parts) if boolean_parts else raw_name,
        'total_given_clusters_in_db': len(IRISH_GIVEN_NAME_CLUSTERS),
        'traditional_irish_naming_pattern': TRADITIONAL_IRISH_NAMING_PATTERN,
        'latin_catholic_register_glossary': LATIN_CATHOLIC_REGISTER_GLOSSARY,
    }


# =============================================================================
# 7. route-all32 (VERIFIED vs DOCUMENTED Archival Playbooks)
# =============================================================================
ALL32_PLAYBOOKS: dict[str, dict[str, Any]] = {
    'nli-catholic-parishes': {
        'title': 'Pre-1864 Irish Catholic Parish Reconstruction (registers.nli.ie)',
        'summary': (
            'Statutory civil registration of Catholic births, marriages, and deaths began ONLY on 1 Jan 1864. '
            'Before 1864, Roman Catholic parish registers (1740s–1880s) are the primary vital record.'
        ),
        'sources': [
            {
                'source': 'National Library of Ireland Catholic Parish Registers (registers.nli.ie)',
                'status': 'DOCUMENTED',
                'coverage': '~1,086 parishes across all 32 counties (microfilmed 1950s–1970s, free high-res images online).',
                'access_note': 'Images are UNINDEXED on NLI itself — pair with free indexes on Ancestry/Findmypast (free tier or linked), RootsIreland.ie (subscription), or IrishGenealogy.ie (Dublin, Kerry, Cork & Ross FREE).',
            },
            {
                'source': 'IrishGenealogy.ie Church Records (Dublin, Kerry, Cork & Ross)',
                'status': 'DOCUMENTED',
                'coverage': 'Free transcribed Catholic & CoI parish entries linked directly to NLI/church scans.',
            },
            {
                'source': 'HistoricGraves.com Headstone Surveys (historicgraves)',
                'status': 'VERIFIED',
                'coverage': 'Live CLI query returns GPS coordinates, epitaphs, and townland addresses often bridging pre-1864 gaps.',
            },
            {
                'source': 'Wikidata & Logainm.ie Place Resolution (wikidata-irish-places)',
                'status': 'VERIFIED',
                'coverage': 'Resolves Irish (ga) & English (en) townland/parish names + P5097 Logainm ID + P625 coordinates.',
            },
        ],
        'workflow_steps': [
            '1. Lock the ancestor\'s Townland from civil post-1864 records, Griffith\'s Valuation, or US/diaspora records.',
            '2. Map Townland -> Civil Parish -> Catholic Parish (remember: Civil Parish != Catholic Parish!).',
            '3. Check registers.nli.ie parish start dates and gaps (many rural western parishes begin 1825–1855; eastern/urban parishes 1730s–1800s).',
            '4. Read surrounding parishes in the same diocese/river valley and log Latin sponsorship (sponsores/patrini) & dispensations.',
        ],
        'traps': [
            'DO NOT stop searching if your target parish starts in 1840 — check adjacent Catholic parishes where the family previously attended or the mother\'s home parish (traditional first-child birthplace!).',
            'Watch Latin given-name shifts (Diarmuid=Jeremias, Tadhg=Thaddaeus/Timotheus, Donnchadh=Dionysius, Conchobhar=Cornelius).',
        ],
    },
    'irishgenealogy-civil': {
        'title': 'Post-1864 All-Ireland Civil Registration (IrishGenealogy.ie, GRO Roscommon & GRONI)',
        'summary': (
            'All births, marriages, and deaths island-wide from 1 Jan 1864 (plus non-Catholic marriages from 1 Apr 1845). '
            'Split post-1922 between Republic of Ireland (26 counties) and Northern Ireland (6 counties).'
        ),
        'sources': [
            {
                'source': 'IrishGenealogy.ie Civil Records',
                'status': 'DOCUMENTED',
                'coverage': 'FREE digital register images for all 32 counties 1864–1921 (marriages 1845–1921 non-Catholic), plus 26 counties up to statutory rolling cutoffs (Births 100 yrs, Marriages 75 yrs, Deaths 50 yrs — currently ~1924/1949/1974).',
            },
            {
                'source': 'GRO Roscommon / HSE (Republic of Ireland) & GRONI Belfast / nidirect (Northern Ireland)',
                'status': 'DOCUMENTED',
                'coverage': 'Official certificates for post-1922 NI (GRONI online credits under 100/75/50 rules) and recent/non-digitized RoI entries via GRO.',
            },
            {
                'source': 'Official UK Gazettes (uk-gazette-ireland)',
                'status': 'VERIFIED',
                'coverage': 'Live CLI query for Belfast Gazette (1921+) statutory estate/probate notices, London/Edinburgh Gazettes for UK-wide Irish notices.',
            },
        ],
        'workflow_steps': [
            '1. Search by Superintendent Registrar\'s District (Poor Law Union), NOT strictly by County — SRDs cross county boundaries.',
            '2. Always inspect the original register IMAGE (not just the index!): birth images show exact townland, mother\'s maiden surname, and father\'s occupation; marriage images show both fathers\' names & occupations.',
            '3. Use Volume + Page + Quarter + SRD to reconcile late registrations or crossed-out surname variants.',
        ],
        'traps': [
            'Late-1800s birth registrations were sometimes delayed weeks/months to avoid late fees, shifting reported birthdates slightly.',
            '1864–1870 civil death ages are often rounded to nearest 5 or 10 years.',
        ],
    },
    '1922-fire-substitutes': {
        'title': '1922 Dublin Four Courts Fire Substitutes & Surviving Primary Collections',
        'summary': (
            'The June 1922 Four Courts (Public Record Office of Ireland) explosion destroyed pre-1900 censuses (except fragments), '
            'most Church of Ireland parish originals stored in Dublin, and most pre-1858 probate originals — NOT Catholic registers, '
            'NOT Registry of Deeds, NOT Griffith\'s, NOT Valuation Revision Books, and NOT 1901/1911 censuses!'
        ),
        'sources': [
            {
                'source': 'Registry of Deeds Ireland (1708–present, Henrietta Street / irishdeedsindex.net)',
                'status': 'DOCUMENTED',
                'coverage': 'COMPLETELY SURVIVED 1922 (housed in Henrietta St, not Four Courts!). Leases, conveyances & marriage settlements.',
            },
            {
                'source': '1901 & 1911 All-Ireland Censuses (census.nationalarchives.ie)',
                'status': 'DOCUMENTED',
                'coverage': 'COMPLETELY SURVIVED 1922 (stored outside Four Courts in 1922) + surviving 1821–1851 fragments.',
            },
            {
                'source': 'Griffith\'s Valuation (1847–1864, askaboutireland.ie) & Valuation Revision / Cancelled Books (VO Dublin / PRONI VAL/12/B)',
                'status': 'DOCUMENTED',
                'coverage': 'SURVIVED 1922! Revision Books track tenant occupancy changes year-by-year from ~1860s to 1970s (crossing out old tenant names with date-coded ink!).',
            },
            {
                'source': 'Tithe Applotment Books (1823–1837, nationalarchives.ie) & Petty Sessions Court Registers (1851–1914)',
                'status': 'DOCUMENTED',
                'coverage': 'SURVIVED 1922! Tithe lists agricultural landholders pre-Famine; Petty Sessions capture local disputes, assaults, dog/cart licenses & family feuds.',
            },
            {
                'source': 'NLI Catholic Parish Registers (registers.nli.ie) & Virtual Record Treasury of Ireland (virtualtreasury.ie)',
                'status': 'DOCUMENTED',
                'coverage': 'Catholic registers were kept in local parishes and SURVIVED; Virtual Treasury reconstructs burned PROI series from surviving copies.',
            },
            {
                'source': 'HistoricGraves.com (historicgraves) & Internet Archive Irish Texts (ia-irish)',
                'status': 'VERIFIED',
                'coverage': 'Live CLI access to GPS headstone transcriptions and digitized county/parish/will-index publications (e.g. Betham abstracts, Phillimore, Vicars).',
            },
        ],
        'workflow_steps': [
            '1. Run a year-by-year Valuation Revision Book trace (VO Dublin or PRONI VAL/12/B) from Griffith\'s (1850s) to 1901/1911: ink color changes mark deaths, widows inheriting, and emigrations.',
            '2. Search Tithe Applotment (1823–1837) -> Griffith\'s (1847–1864) on the exact same townland to reconstruct pre-Famine households.',
            '3. Check Petty Sessions (1851–1914) for everyday micro-history and Registry of Deeds (1708+) for tenant-right/leaseholds & Catholic middle-class marriage settlements.',
        ],
        'traps': [
            '1922 Fire Myth: Never tell a user "all Irish records burned in 1922" — Catholic parish books, 1901/1911 censuses, civil registration (1845/1864+), Griffith\'s, Revision Books, Tithes, Petty Sessions, and Registry of Deeds all survived!',
        ],
    },
    'famine-diaspora-bridge': {
        'title': 'Famine & 19th-Century Diaspora Townland-Recovery Bridges',
        'summary': (
            'When US/UK/Canadian/Australian records only state "born in Ireland", use 19th-century diaspora institutional '
            'records that explicitly recorded Irish county, parish, AND townland of origin.'
        ),
        'sources': [
            {
                'source': 'Boston Pilot "Missing Friends" (1831–1920, Boston College infowanted.bc.edu)',
                'status': 'DOCUMENTED',
                'coverage': '40,000+ ads placed by Irish immigrants seeking lost siblings/parents — routinely naming exact townland, parish, county, and ship!',
            },
            {
                'source': 'Emigrant Savings Bank NYC Test Books & Transfer Books (1850–1883, NYPL / Ancestry)',
                'status': 'DOCUMENTED',
                'coverage': 'Signature/Test Books record depositor\'s exact townland & parish in Ireland, arrival ship/year, parents\' names, and siblings\' names!',
            },
            {
                'source': 'Internet Archive Diaspora & Famine Collections (ia-irish)',
                'status': 'VERIFIED',
                'coverage': 'Live CLI search across Boston Pilot compilations, Famine ship lists, Irish-American directories, and parish histories.',
            },
            {
                'source': 'HistoricGraves.com (historicgraves) & Wikidata Irish Places (wikidata-irish-places)',
                'status': 'VERIFIED',
                'coverage': 'Verifies phonetic/garbled US spellings of Irish townlands against real Irish/English place names and graveyards.',
            },
        ],
        'workflow_steps': [
            '1. Extract every sibling\'s US/Canadian/Australian death certificate, marriage license, naturalization petition, and Catholic parish record (diaspora priests frequently recorded the Irish parish!).',
            '2. Query Emigrant Savings Bank (1850–1883) for NYC-area ancestors and Boston Pilot Missing Friends (1831–1920) for East Coast/Midwest/Canada/Australia networks.',
            '3. Check Quebec (Grosse Île 1847), St. John NB, New Orleans, Liverpool (BT 27 1890+), and Queenstown/Cork emigration records.',
            '4. Cross-match US neighborhood/witness surnames (FAN club) against Griffith\'s Valuation townland surname clusters in Ireland.',
        ],
        'traps': [
            'Phonetic Townland Garbling: American clerks wrote Irish townlands by ear ("Ballinrobe" -> "Ballyrobe", "Cahersiveen" -> "Carciveen", "Ballyvourney" -> "Ballyverna"). Use wikidata-irish-places + Logainm to test phonetic candidates.',
        ],
    },
    'old-age-pension-1841-1851': {
        'title': '1908 Old Age Pension Act — Recovering Destroyed 1841 & 1851 Census Households',
        'summary': (
            'Under the 1908 Old Age Pensions Act, Irish applicants born before ~1843 lacked civil birth certificates (civil registration began 1864). '
            'To prove age >= 70, clerks checked the then-intact 1841 & 1851 Census returns BEFORE they burned in 1922 and copied the whole family into surviving search forms!'
        ),
        'sources': [
            {
                'source': '1841/1851 Census Search Forms (NAI Green Series / PRONI Belfast MIC5A)',
                'status': 'DOCUMENTED',
                'coverage': 'Tens of thousands of surviving Pension Application Census Search Forms (1908–1921) listing applicant, parents\' names, married surname, townland, parish, and exact 1841/1851 household siblings & ages!',
            },
            {
                'source': '1901 & 1911 Censuses (census.nationalarchives.ie)',
                'status': 'DOCUMENTED',
                'coverage': 'Identifies elders aged ~58–80+ in 1901/1911 who would have applied for the pension starting 1908–1921.',
            },
        ],
        'workflow_steps': [
            '1. Check the 1901 and 1911 censuses for any sibling, uncle, or aunt living in Ireland born before 1851.',
            '2. Notice sudden age jumps between 1901 and 1911 (e.g., age 55 in 1901 -> age 71 in 1911!) — classic sign the person claimed the 1908 Old Age Pension!',
            '3. Search NAI Census Search Forms (26 counties / NAI online & FamilySearch) and PRONI MIC5A (6 counties / PRONI & FamilySearch) by townland, parish, and parents\' names.',
            '4. Even if your ancestor emigrated in 1865, their stay-at-home sibling\'s 1908 Pension form often recovers your shared parents\' 1851 household!',
        ],
        'traps': [
            '1911 Census Age Inflation: Millions of Irish elders added 5–12 years between 1901 and 1911 to qualify for the 5-shilling weekly pension at age 70. Trust 1901 ages or parish baptisms over 1911 pension-era ages.',
        ],
    },
    'northern-6-vs-republic-26': {
        'title': 'Northern Ireland (6 Counties) vs. Republic of Ireland (26 Counties) Archival Split',
        'summary': (
            'Partition (1921–1922) split Ireland\'s 32 counties — and split Ulster\'s 9 counties into 6 (NI) and 3 (RoI: Cavan, Donegal, Monaghan) — '
            'creating distinct post-1922 civil, valuation, and probate repositories while Catholic dioceses remained cross-border.'
        ),
        'sources': [
            {
                'source': 'GRO Roscommon / IrishGenealogy.ie (26 Counties, incl. Cavan, Donegal & Monaghan)',
                'status': 'DOCUMENTED',
                'coverage': 'Civil B/M/D post-1922 for all 26 Republic counties + pre-1922 island-wide.',
            },
            {
                'source': 'GRONI Belfast / nidirect.gov.uk & PRONI Belfast (6 Northern Counties)',
                'status': 'DOCUMENTED',
                'coverage': 'Post-1922 civil B/M/D (GRONI), Valuation Revision Books VAL/12/B (PRONI), Will Calendars 1858–1965 (apps.proni.gov.uk).',
            },
            {
                'source': 'Official UK Gazettes — Belfast Gazette (uk-gazette-ireland)',
                'status': 'VERIFIED',
                'coverage': 'Live CLI access to Belfast Gazette (1921+) statutory probate creditor notices, bankruptcies & official appointments.',
            },
            {
                'source': 'HistoricGraves.com (historicgraves) & Wikidata (wikidata-irish-places)',
                'status': 'VERIFIED',
                'coverage': 'All-Ireland 32-county headstone and multilingual townland/county resolution.',
            },
        ],
        'workflow_steps': [
            '1. Never put Cavan, Donegal, or Monaghan into GRONI/PRONI post-1922 civil/valuation searches — they belong to RoI (GRO Roscommon & Valuation Office Dublin).',
            '2. Conversely, remember that Catholic Dioceses (Armagh, Derry, Clogher, Kilmore) IGNORE the political border — a Tyrone or Fermanagh Catholic parish may be in a diocese headquartered in the Republic (or vice versa).',
            '3. For Ulster-Scots / Presbyterian / Registry of Deeds (1708–1929) workflows, pair with the companion ulster-scots-genealogy skill.',
        ],
        'traps': [
            'Cross-border SRDs & Dioceses: Civil registration districts like Newry, Clones, Strabane/Lifford, and Ballyshannon/Belleek straddled county/national borders around 1922.',
        ],
    },
}


def cmd_route_all32(args: argparse.Namespace) -> dict[str, Any]:
    topic = args.topic
    pb = ALL32_PLAYBOOKS[topic]
    county_profile = None
    if args.county:
        county_profile = IRISH_COUNTIES_32[_resolve_county_key(args.county)]

    year_note = None
    if args.year is not None:
        yr = args.year
        if yr < 1845:
            year_note = f'Year {yr}: Pre-statutory era; rely on NLI Catholic registers, Tithes (1823–1837), Registry of Deeds (1708+), and 1821/1831/1841 fragments.'
        elif yr < 1864:
            year_note = f'Year {yr}: Non-Catholic marriages from 1845; Catholic vital records still parish-only (NLI) until 1 Jan 1864; prime Griffith\'s Valuation & Famine diaspora era.'
        elif yr <= 1921:
            year_note = f'Year {yr}: Unified All-Ireland civil registration (IrishGenealogy.ie), Valuation Revision Books, 1901/1911 censuses & 1908 OAP Census Search Forms.'
        else:
            year_note = f'Year {yr}: Post-Partition RoI (26) vs NI (6) split; observe 100-yr birth, 75-yr marriage, 50-yr death privacy closure rules.'

    return {
        'status': 'DETERMINISTIC_ALL32_PLAYBOOK',
        'topic': topic,
        'county_profile': county_profile,
        'year_context': year_note,
        **pb,
        'anti_myth_and_privacy_firewalls': [
            'Coat-of-Arms / Clan-Crest / Milesian Royalty Myth: Coats of arms in Ireland are granted to specific individuals/armigers (Chief Herald of Ireland), NEVER to surnames as a whole; treat commercial "family crest" and unbroken medieval "High King" pedigrees as unverified folklore.',
            '1922 Four Courts Myth: Most Catholic parish books, 1901/1911 censuses, civil records (1845/1864+), Griffith\'s, Revision Books, Tithes, Petty Sessions & Registry of Deeds survived.',
            'Living-Privacy Guardrail: Never retrieve or publish vital details of living individuals (enforce 100-yr birth / 75-yr marriage / 50-yr death cutoffs).',
        ],
    }


# =============================================================================
# CLI Parser & Entrypoint
# =============================================================================
def _emit_output(payload: dict[str, Any], output_path: str | None) -> None:
    text = json.dumps(payload, indent=2, ensure_ascii=False)
    if output_path:
        out_dir = os.path.dirname(os.path.abspath(output_path))
        if out_dir:
            os.makedirs(out_dir, exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as fh:
            fh.write(text + '\n')
        print(json.dumps({
            'status': payload.get('status'),
            'wrote': output_path,
            'bytes': len(text.encode('utf-8')),
        }, ensure_ascii=False))
    else:
        print(text)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog='irish_all32_cli.py',
        description='All-Ireland 32-County & Irish Catholic Genealogy CLI (100% stdlib)',
    )
    sub = parser.add_subparsers(dest='command', required=True)

    # 1. historicgraves
    p1 = sub.add_parser('historicgraves', help='Query HistoricGraves.com Irish headstone surveys & epitaphs')
    p1.add_argument('--query', help='Search query (surname, townland, graveyard, e.g. "O\'Dwyer Emly")')
    p1.add_argument('--grave-url', help='Direct HistoricGraves monument URL to parse in full')
    p1.add_argument('--limit', type=int, default=10)
    p1.add_argument('--page', type=int, default=0)
    p1.add_argument('--fetch-details', action='store_true', help='Fetch full inscription & GPS for top grave monuments')
    p1.add_argument('--max-details', type=int, default=3)
    p1.add_argument('--output', help='Optional JSON output path')

    # 2. uk-gazette-ireland
    p2 = sub.add_parser('uk-gazette-ireland', help='Query Official UK Gazettes (London/Edinburgh/Belfast) for Irish notices')
    p2.add_argument('--query', required=True)
    p2.add_argument('--edition', default='all', choices=['all', 'belfast', 'london', 'edinburgh'])
    p2.add_argument('--topic', default='all', choices=sorted(GAZETTE_TOPICS.keys()))
    p2.add_argument('--start-year', default='', help='Optional YYYY start year')
    p2.add_argument('--end-year', default='', help='Optional YYYY end year')
    p2.add_argument('--limit', type=int, default=10)
    p2.add_argument('--page', type=int, default=1)
    p2.add_argument('--output', help='Optional JSON output path')

    # 3. ia-irish
    p3 = sub.add_parser('ia-irish', help='Query Internet Archive for Irish parish, county, Boston Pilot & Griffith guides')
    p3.add_argument('--query', required=True)
    p3.add_argument('--scope', default='all', choices=sorted(IA_SCOPE_CLAUSES.keys()))
    p3.add_argument('--sort', default='relevance', choices=['relevance', 'downloads', 'date'])
    p3.add_argument('--limit', type=int, default=10)
    p3.add_argument('--page', type=int, default=1)
    p3.add_argument('--output', help='Optional JSON output path')

    # 4. wikidata-irish-places
    p4 = sub.add_parser('wikidata-irish-places', help='Resolve Irish townlands/parishes/counties in ga/en + P625 + P5097 Logainm')
    p4.add_argument('--query', required=True)
    p4.add_argument('--language', default='en')
    p4.add_argument('--ireland-only', action='store_true', help='Restrict strictly to All-Ireland 32-county matches')
    p4.add_argument('--limit', type=int, default=5)
    p4.add_argument('--output', help='Optional JSON output path')

    # 5. decode-irish-hierarchy
    p5 = sub.add_parser('decode-irish-hierarchy', help='Analyze Ireland 6-level jurisdictions across all 32 counties')
    p5.add_argument('--county', required=True, help='Any of the 32 Irish counties (en or ga)')
    p5.add_argument('--townland', default='')
    p5.add_argument('--civil-parish', default='')
    p5.add_argument('--catholic-parish', default='')
    p5.add_argument('--plu', default='', help='Poor Law Union / Superintendent Registrar District')
    p5.add_argument('--barony', default='')
    p5.add_argument('--year', type=int, default=None)
    p5.add_argument('--output', help='Optional JSON output path')

    # 6. expand-irish-names
    p6 = sub.add_parser('expand-irish-names', help='Expand Irish surnames & 40 given-name interchangeability clusters')
    p6.add_argument('--name', required=True, help='Full name, forename, or surname (e.g. "Bridget O\'Sullivan", "Diarmuid", "McGowan")')
    p6.add_argument('--mode', default='auto', choices=['auto', 'surname', 'forename', 'full'])
    p6.add_argument('--output', help='Optional JSON output path')

    # 7. route-all32
    p7 = sub.add_parser('route-all32', help='Get VERIFIED vs DOCUMENTED All-Ireland archival routing playbook')
    p7.add_argument('--topic', required=True, choices=sorted(ALL32_PLAYBOOKS.keys()))
    p7.add_argument('--county', default='', help='Optional Irish county for tailored RoI/NI/diocesan details')
    p7.add_argument('--year', type=int, default=None)
    p7.add_argument('--output', help='Optional JSON output path')

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    dispatch = {
        'historicgraves': cmd_historicgraves,
        'uk-gazette-ireland': cmd_uk_gazette_ireland,
        'ia-irish': cmd_ia_irish,
        'wikidata-irish-places': cmd_wikidata_irish_places,
        'decode-irish-hierarchy': cmd_decode_irish_hierarchy,
        'expand-irish-names': cmd_expand_irish_names,
        'route-all32': cmd_route_all32,
    }
    try:
        payload = dispatch[args.command](args)
        _emit_output(payload, getattr(args, 'output', None))
        return 0
    except Exception as exc:
        err = {'status': 'ERROR', 'command': args.command, 'error': str(exc)}
        print(json.dumps(err, indent=2, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
