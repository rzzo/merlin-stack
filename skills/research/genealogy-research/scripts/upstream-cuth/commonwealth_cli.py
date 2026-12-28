#!/usr/bin/env python3
# Copyright 2026 Jacob Cuthbertson (@ItsCuthulhu)
# Licensed under the Apache License, Version 2.0 (see LICENSE and NOTICE).
#
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Stdlib-only CLI for Canadian, Australian & New Zealand (Commonwealth) Genealogy.

Live verified HTTP 200 API subcommands:
  digitalnz                Query DigitalNZ Open v3 API (6.39M+ NZ records incl. 5.51M Papers Past
                           newspapers, Auckland Museum Online Cenotaph, Archives NZ & Turnbull Library)
  qld-archives             Query Queensland State Archives Open Data CKAN Datastore (Wills 1857-1940,
                           Immigrants 1864-1932, Inquests, Naturalisations, Convicts, Orphanages, Hospital Deaths)
  ia-commonwealth          Query Internet Archive for Canadian/Australian/NZ directories, electoral rolls,
                           regimental lists, sessional papers & historical newspapers
  uk-gazette-commonwealth  Query Official UK Gazette (London/Edinburgh/Belfast) for Commonwealth colonial notices
  wikidata-commonwealth    Query Wikidata for Commonwealth persons/places & DCB/ADB/DNZB/Trove/CWGC IDs

Deterministic archival & statutory tools:
  commonwealth-route       Route research across Canada, Australia & New Zealand (censuses, Home Children,
                           St. Albans M1464, CEF RG 150, BDM start dates, Convict Indents, NAA B2455, Electoral Rolls)
  privacy-window           Compute exact statutory public index & open-certificate availability across
  (alias: aus-bdm-eligibility)  Canadian provinces, Australian states, and New Zealand (plus free vs. paid routing)

Stdlib-only, cross-process file-locked 1 req/s rate limit (/tmp/commonwealth_ratelimit.lock), UTF-8 JSON output.
"""

from __future__ import annotations

import argparse
import datetime
import fcntl
import html as html_lib
import json
import os
import re
import sys
import time
from urllib import error as urllib_error
from urllib import parse as urllib_parse
from urllib import request as urllib_request

LOCK_FILE = '/tmp/commonwealth_ratelimit.lock'
MIN_INTERVAL = 1.0
USER_AGENT = 'CommonwealthGenealogyCLI/1.0 (https://github.com/ItIsCuthNotCup/genealogy-agent-skills; genealogy-research)'


def rate_limited_get(url: str, headers: dict[str, str] | None = None, timeout: int = 25, retries: int = 3) -> str:
    """Perform an HTTP GET with cross-process fcntl 1 req/s rate limiting and exponential backoff."""
    req_headers = {'User-Agent': USER_AGENT}
    if headers:
        req_headers.update(headers)

    for attempt in range(retries):
        with open(LOCK_FILE, 'a+', encoding='utf-8') as lf:
            fcntl.flock(lf, fcntl.LOCK_EX)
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

        req = urllib_request.Request(url, headers=req_headers)
        try:
            with urllib_request.urlopen(req, timeout=timeout) as resp:
                return resp.read().decode('utf-8', errors='replace')
        except urllib_error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and attempt < retries - 1:
                time.sleep(2 ** attempt)
                continue
            body = ''
            try:
                body = e.read().decode('utf-8', errors='replace')[:800]
            except OSError:
                body = str(e.reason)
            raise RuntimeError(f'HTTP {e.code} for {url}: {body}') from e
        except urllib_error.URLError as e:
            if attempt == retries - 1:
                raise RuntimeError(f'Connection error for {url}: {e}') from e
            time.sleep(2 ** attempt)
    raise RuntimeError(f'Exhausted retries for {url}')


def rate_limited_get_json(url: str, headers: dict[str, str] | None = None, timeout: int = 25) -> dict:
    hdrs = {'Accept': 'application/json'}
    if headers:
        hdrs.update(headers)
    text = rate_limited_get(url, headers=hdrs, timeout=timeout)
    return json.loads(text)


def strip_html(text: str | None) -> str:
    if not text:
        return ''
    cleaned = re.sub(r'<[^>]+>', ' ', str(text))
    cleaned = html_lib.unescape(cleaned)
    return re.sub(r'\s+', ' ', cleaned).strip()


# ---------------------------------------------------------------------------
# 1. Live HTTP 200 API: DigitalNZ Open v3 API (Papers Past, Cenotaph, Archives NZ)
# ---------------------------------------------------------------------------

def cmd_digitalnz(args: argparse.Namespace) -> dict:
    """Query DigitalNZ Open v3 API without API key (6.39M+ NZ records incl. 5.51M Papers Past)."""
    limit = min(max(args.limit, 1), 100)
    params: list[tuple[str, str]] = [
        ('text', args.query.strip()),
        ('per_page', str(limit)),
        ('page', str(max(args.page, 1))),
    ]
    if args.category and args.category.lower() != 'all':
        cat_map = {
            'newspapers': 'Newspapers',
            'archives': 'Archives',
            'images': 'Images',
            'books': 'Books',
            'manuscripts': 'Manuscripts',
            'maps': 'Maps',
            'articles': 'Articles',
        }
        cat_val = cat_map.get(args.category.lower(), args.category)
        params.append(('and[category][]', cat_val))
    if args.century:
        params.append(('and[century][]', str(args.century)))
    if args.partner:
        params.append(('and[content_partner][]', args.partner.strip()))

    url = 'https://api.digitalnz.org/v3/records.json?' + urllib_parse.urlencode(params)
    raw = rate_limited_get_json(url)
    search_box = raw.get('search') or {}
    results = []
    for item in (search_box.get('results') or [])[:limit]:
        results.append({
            'id': item.get('id'),
            'title': item.get('title'),
            'description': strip_html(item.get('description'))[:600] if item.get('description') else None,
            'category': item.get('category'),
            'content_partner': item.get('content_partner'),
            'collection': item.get('collection'),
            'date': item.get('date'),
            'landing_url': item.get('landing_url'),
            'source_url': item.get('source_url'),
        })

    return {
        'archive': 'DigitalNZ Open v3 API (National Library of New Zealand: Papers Past, Online Cenotaph, Archives)',
        'status': 'VERIFIED_LIVE_HTTP_200',
        'query_url': url,
        'query': args.query.strip(),
        'category_filter': args.category,
        'century_filter': args.century,
        'total_hits': search_box.get('result_count', len(results)),
        'returned': len(results),
        'records': results,
        'research_note': (
            'Papers Past (paperspast.natlib.govt.nz) and Auckland Museum Online Cenotaph are protected by WAF/Incapsula '
            'against direct CLI scraping, but DigitalNZ v3 openly indexes 5.51M+ Papers Past articles and Cenotaph '
            'service dossiers via HTTP 200 JSON with direct landing_url references.'
        ),
    }


# ---------------------------------------------------------------------------
# 2. Live HTTP 200 API: Queensland State Archives Open Data CKAN Datastore
# ---------------------------------------------------------------------------

QSA_TABLES: dict[str, list[tuple[str, str, str]]] = {
    'wills': [
        ('c8a7d161-0e06-4669-b320-f84b31d29c6b', 'wills-1857-to-1940-digital', 'Wills 1857-1940 (Digital Scans)'),
        ('d595bb3e-7c7c-435e-b08d-448ed5f5fa23', 'wills-1857-to-1940', 'Wills 1857-1940 (Index)'),
    ],
    'immigration': [
        ('c4f3efcb-5912-4436-a84a-d5734925a533', 'immigration-1909-1932', 'Immigrants 1909-1932'),
        ('54d9a8e4-8b5b-41fa-86ad-b94a40d1991a', 'register-of-immigrants-brisbane-1885-to-1917', 'Register of Immigrants, Brisbane 1885-1917'),
        ('4a99b544-5eb6-40c2-8a85-36a6c6b7c0f1', 'index-to-register-of-immigrants-maryborough-1871-1915', 'Immigrants, Maryborough 1871-1915'),
        ('0c976207-a184-4605-b171-a65a76a2ad2e', 'register-of-immigrants-1864-to-1878', 'Register of Immigrants 1864-1878'),
        ('49a8f18e-cbe5-45e1-b55d-5c236fed39ff', 'register-of-immigrants-and-missing-immigrants', 'Immigrants & Missing Immigrants Cards 1920-1945'),
    ],
    'inquests': [
        ('89d10669-5e19-44a9-a18b-81a015f90454', 'inquests-1859-1905-digital', 'Coroner Inquests 1859-1905 (Digital Scans)'),
    ],
    'naturalisations': [
        ('7b5ddae5-78ef-4d8e-b800-56e6f30d26d5', 'naturalisations-1851-to-1908', 'Queensland Naturalisations 1851-1908'),
        ('dd7cd070-c807-49a2-9962-76f603ad3587', 'naturalisations-1851-to-1908-vp', 'Queensland Votes & Proceedings Naturalisations 1880-1885'),
    ],
    'hospital-deaths': [
        ('265df65a-372e-4f90-a6b8-5a47c30fc740', 'brisbane-hospital-registers-of-deaths-1899-to-1913', 'Brisbane Hospital Deaths 1899-1913'),
        ('aa0c1fd9-297a-44e1-b032-adc563d3b646', 'brisbane-hospital-registers-of-deaths-1933-to-1963', 'Brisbane Hospital Deaths 1933-1963'),
        ('d0a577d7-d0b6-4ad7-9645-83998b5d89b0', 'dunwich-benevolent-asylum-index-1859-1927', 'Dunwich Benevolent Asylum Index 1859-1927'),
    ],
    'orphanages': [
        ('9e487fff-60ed-47ab-bbb5-555b87330c3f', 'orphanage-admissions-1865-1909', 'Queensland Orphanage Admissions 1865-1919'),
    ],
    'convicts': [
        ('f79328f8-faa0-4465-8e9d-b9a65f3ab386', 'convict-register-chronological-1824-to-1839', 'Moreton Bay Convict Register 1824-1839'),
    ],
    'divorces': [
        ('9db95d63-c79c-4224-8811-6d414765089a', 'divorces-1861-to-1894', 'Queensland Supreme Court Divorces 1861-1894'),
    ],
    'digitised': [
        ('2bd374bc-ca0d-4903-ba54-11109f91cb88', 'queensland-state-archives-digitised-collection', 'QSA General Digitised Collection'),
    ],
}


def _clean_qsa_record(rec: dict, dataset_slug: str, dataset_label: str) -> dict:
    cleaned: dict[str, object] = {
        'dataset': dataset_slug,
        'dataset_label': dataset_label,
    }
    skip_keys = {'_id', '_full_text', 'rank', 'Description'}
    for k, v in rec.items():
        if k in skip_keys or v is None or v == '':
            continue
        cleaned[k] = v
    return cleaned


def cmd_qld_archives(args: argparse.Namespace) -> dict:
    """Query Queensland State Archives Open Data CKAN Datastore (HTTP 200 JSON, zero API key)."""
    cat = args.category.lower()
    if cat == 'all':
        selected = [
            ('wills', QSA_TABLES['wills'][0]),
            ('wills', QSA_TABLES['wills'][1]),
            ('immigration', QSA_TABLES['immigration'][0]),
            ('immigration', QSA_TABLES['immigration'][1]),
            ('inquests', QSA_TABLES['inquests'][0]),
            ('naturalisations', QSA_TABLES['naturalisations'][0]),
            ('hospital-deaths', QSA_TABLES['hospital-deaths'][1]),
            ('orphanages', QSA_TABLES['orphanages'][0]),
            ('convicts', QSA_TABLES['convicts'][0]),
        ]
    else:
        selected = [(cat, entry) for entry in QSA_TABLES.get(cat, [])]

    if not selected:
        raise ValueError(f'Unknown QSA category: {args.category}')

    per_table_limit = min(max(args.limit, 1), 25)
    all_records: list[dict] = []
    tables_queried: list[dict] = []

    for table_cat, (rid, slug, label) in selected:
        params = {
            'resource_id': rid,
            'q': args.query.strip(),
            'limit': str(per_table_limit),
        }
        url = 'https://www.data.qld.gov.au/api/3/action/datastore_search?' + urllib_parse.urlencode(params)
        raw = rate_limited_get_json(url)
        res = raw.get('result') or {}
        total = res.get('total', 0)
        recs = res.get('records') or []
        tables_queried.append({
            'category': table_cat,
            'resource_id': rid,
            'dataset': slug,
            'label': label,
            'total_matches': total,
            'query_url': url,
        })
        for rec in recs:
            all_records.append(_clean_qsa_record(rec, slug, label))

    return {
        'archive': 'Queensland State Archives Open Data CKAN Datastore (data.qld.gov.au)',
        'status': 'VERIFIED_LIVE_HTTP_200',
        'query': args.query.strip(),
        'category': args.category,
        'tables_queried': tables_queried,
        'returned': len(all_records),
        'records': all_records,
        'tip': 'Records with "Digital Image ID Source" point directly to downloadable QSA archival scan PDFs/images.',
    }


# ---------------------------------------------------------------------------
# 3. Live HTTP 200 API: Internet Archive Commonwealth Directories, Rolls & Texts
# ---------------------------------------------------------------------------

def cmd_ia_commonwealth(args: argparse.Namespace) -> dict:
    """Query Internet Archive advancedsearch.php for Canadian, Australian & NZ texts."""
    country = args.country.lower()
    country_clauses = {
        'canada': '(Canada OR Ontario OR Quebec OR "Nova Scotia" OR "British Columbia" OR Manitoba OR Toronto OR Montreal OR Ottawa OR Winnipeg OR Halifax)',
        'australia': '(Australia OR Victoria OR "New South Wales" OR Queensland OR "South Australia" OR Tasmania OR Melbourne OR Sydney OR Brisbane OR Adelaide OR Perth)',
        'new-zealand': '("New Zealand" OR Auckland OR Wellington OR Otago OR Canterbury OR Christchurch OR Dunedin)',
        'all': '(Canada OR Australia OR "New Zealand" OR Ontario OR Quebec OR Melbourne OR Sydney OR Toronto OR Auckland OR Wellington)',
    }
    doc_clauses = {
        'directory': '(directory OR almanac OR "post office" OR Henderson OR Lovell OR Might OR Sands OR Wise OR Stone)',
        'electoral': '("electoral roll" OR "voters list" OR "polling" OR "parliamentary" OR "electors")',
        'military': '(regiment OR battalion OR militia OR "expeditionary" OR "nominal roll" OR "war" OR "casualty" OR ANZAC OR CEF OR AIF)',
        'newspaper': '(collection:newspapers OR collection:newsstand OR Gazette OR Herald OR Chronicle OR Globe OR Argus OR Mercury)',
        'gazetteer': '(gazetteer OR sessional OR "year book" OR "blue book" OR "bluebook" OR "statistical")',
        'all': '',
    }

    parts = ['mediatype:texts', f'({args.query.strip()})', country_clauses[country]]
    if doc_clauses.get(args.doc_type):
        parts.append(doc_clauses[args.doc_type])
    if args.start_year is not None or args.end_year is not None:
        ymin = str(args.start_year if args.start_year is not None else 1700).zfill(4)
        ymax = str(args.end_year if args.end_year is not None else 2026).zfill(4)
        parts.append(f'date:[{ymin}-01-01 TO {ymax}-12-31]')

    full_q = ' AND '.join(parts)
    rows = min(max(args.limit, 1), 100)
    params = {
        'q': full_q,
        'fl[]': ['identifier', 'title', 'date', 'creator', 'collection', 'description', 'downloads'],
        'rows': str(rows),
        'page': '1',
        'output': 'json',
    }
    url = 'https://archive.org/advancedsearch.php?' + urllib_parse.urlencode(params, doseq=True)
    raw = rate_limited_get_json(url)
    resp = raw.get('response') or {}
    docs = []
    for d in (resp.get('docs') or [])[:rows]:
        ident = d.get('identifier', '')
        desc = d.get('description')
        if isinstance(desc, list):
            desc = ' '.join(str(x) for x in desc)
        docs.append({
            'identifier': ident,
            'title': d.get('title'),
            'date': d.get('date'),
            'creator': d.get('creator'),
            'downloads': d.get('downloads'),
            'collection': d.get('collection'),
            'snippet': strip_html(desc)[:450] if desc else '',
            'url': f'https://archive.org/details/{ident}' if ident else '',
            'djvu_text_url': f'https://archive.org/download/{ident}/{ident}_djvu.txt' if ident else '',
        })

    return {
        'archive': 'Internet Archive Digitized Commonwealth Texts (Directories, Electoral Rolls, Regimental Lists, Gazettes)',
        'status': 'VERIFIED_LIVE_HTTP_200',
        'query_url': url,
        'solr_query': full_q,
        'country': args.country,
        'doc_type': args.doc_type,
        'num_found': resp.get('numFound', len(docs)),
        'returned': len(docs),
        'records': docs,
    }


# ---------------------------------------------------------------------------
# 4. Live HTTP 200 API: Official UK Gazette Colonial & Dominion Notices
# ---------------------------------------------------------------------------

def cmd_uk_gazette_commonwealth(args: argparse.Namespace) -> dict:
    """Query Official London, Edinburgh & Belfast Gazettes for Commonwealth colonial notices."""
    country_terms = {
        'canada': '(Canada OR Ontario OR Quebec OR "Nova Scotia" OR "New Brunswick" OR Manitoba OR "British Columbia" OR Montreal OR Toronto)',
        'australia': '(Australia OR "New South Wales" OR Victoria OR Queensland OR "South Australia" OR "Western Australia" OR Tasmania OR Melbourne OR Sydney)',
        'new-zealand': '("New Zealand" OR Auckland OR Wellington OR Otago OR Canterbury OR Dunedin)',
        'all': '(Canada OR Australia OR "New Zealand" OR Melbourne OR Sydney OR Toronto OR Auckland)',
    }
    q = f'({args.query.strip()}) AND {country_terms[args.country.lower()]}'
    limit = min(max(args.limit, 1), 100)
    params: dict[str, str] = {
        'text': q,
        'results-page-size': str(limit),
        'results-page': str(max(args.page, 1)),
    }
    if args.start_year is not None:
        params['start-publish-date'] = f'{args.start_year}-01-01'
    if args.end_year is not None:
        params['end-publish-date'] = f'{args.end_year}-12-31'

    ed = args.edition.lower()
    url = 'https://www.thegazette.co.uk/all-notices/notice/data.json?' + urllib_parse.urlencode(params)
    if ed != 'all':
        ed_val = {'london': 'London', 'edinburgh': 'Edinburgh', 'belfast': 'Belfast'}[ed]
        url += '&' + urllib_parse.urlencode({'edition': ed_val})

    raw = rate_limited_get_json(url)
    entries = raw.get('entry') or []
    if isinstance(entries, dict):
        entries = [entries]
    records = []
    for e in entries[:limit]:
        records.append({
            'id': e.get('id'),
            'title': e.get('title'),
            'published': e.get('published'),
            'snippet': strip_html(e.get('content'))[:500],
        })

    return {
        'archive': 'The Gazette (Official London, Edinburgh & Belfast Gazettes — Colonial & Dominion Notices)',
        'status': 'VERIFIED_LIVE_HTTP_200',
        'query_url': url,
        'query': q,
        'country': args.country,
        'edition': args.edition,
        'total_found': int(raw.get('f:total', len(records))),
        'returned': len(records),
        'records': records,
    }


# ---------------------------------------------------------------------------
# 5. Live HTTP 200 API: Wikidata Commonwealth Persons/Places & National Bio IDs
# ---------------------------------------------------------------------------

def _extract_wd_claims(claims: dict, prop: str) -> tuple[list[str], list[str]]:
    vals: list[str] = []
    qids: list[str] = []
    for c in claims.get(prop, []):
        dv = c.get('mainsnak', {}).get('datavalue')
        if not dv:
            continue
        dtype = dv.get('type')
        val = dv.get('value')
        if dtype == 'time' and isinstance(val, dict):
            vals.append(str(val.get('time', '')).lstrip('+').split('T')[0])
        elif dtype == 'wikibase-entityid' and isinstance(val, dict):
            qid = val.get('id')
            if qid:
                qids.append(qid)
        elif dtype == 'string' and isinstance(val, str):
            vals.append(val)
    return vals, qids


def cmd_wikidata_commonwealth(args: argparse.Namespace) -> dict:
    """Resolve Wikidata Commonwealth persons/places & DCB/ADB/DNZB/Trove/CWGC identifiers."""
    limit = min(max(args.limit, 1), 15)
    s_url = 'https://www.wikidata.org/w/api.php?' + urllib_parse.urlencode({
        'action': 'wbsearchentities',
        'search': args.query.strip(),
        'language': 'en',
        'type': 'item',
        'limit': str(limit),
        'format': 'json',
    })
    sdata = rate_limited_get_json(s_url)
    hits = sdata.get('search') or []
    ids = [h['id'] for h in hits if h.get('id')]
    if not ids:
        return {
            'archive': 'Wikidata Commonwealth Biographical & Archival Identifier API',
            'status': 'VERIFIED_LIVE_HTTP_200',
            'query': args.query.strip(),
            'returned': 0,
            'records': [],
        }

    e_url = 'https://www.wikidata.org/w/api.php?' + urllib_parse.urlencode({
        'action': 'wbgetentities',
        'ids': '|'.join(ids),
        'props': 'labels|descriptions|claims|sitelinks',
        'languages': 'en',
        'format': 'json',
    })
    edata = rate_limited_get_json(e_url)
    entities = edata.get('entities') or {}

    prop_map = {
        'P19': 'birth_places',
        'P20': 'death_places',
        'P22': 'fathers',
        'P25': 'mothers',
        'P26': 'spouses',
        'P27': 'citizenships',
        'P17': 'countries',
        'P131': 'admin_territories',
        'P106': 'occupations',
    }
    ref_qids: set[str] = set()
    for qid in ids:
        claims = entities.get(qid, {}).get('claims', {})
        for prop in prop_map:
            _, qlist = _extract_wd_claims(claims, prop)
            ref_qids.update(qlist[:4])

    ref_labels: dict[str, str] = {}
    ref_list = sorted(ref_qids)[:50]
    if ref_list:
        r_url = 'https://www.wikidata.org/w/api.php?' + urllib_parse.urlencode({
            'action': 'wbgetentities',
            'ids': '|'.join(ref_list),
            'props': 'labels',
            'languages': 'en',
            'format': 'json',
        })
        rdata = rate_limited_get_json(r_url)
        for rqid, rent in (rdata.get('entities') or {}).items():
            lbl = rent.get('labels', {}).get('en', {}).get('value')
            if lbl:
                ref_labels[rqid] = lbl

    records = []
    for qid in ids:
        ent = entities.get(qid, {})
        claims = ent.get('claims', {})
        _, p31_qids = _extract_wd_claims(claims, 'P31')
        is_human = 'Q5' in p31_qids
        if args.persons_only and p31_qids and not is_human:
            continue

        births, _ = _extract_wd_claims(claims, 'P569')
        deaths, _ = _extract_wd_claims(claims, 'P570')
        dcb_ids, _ = _extract_wd_claims(claims, 'P2753')
        adb_ids, _ = _extract_wd_claims(claims, 'P1907')
        dnzb_ids, _ = _extract_wd_claims(claims, 'P2745')
        trove_ids, _ = _extract_wd_claims(claims, 'P1315')
        cwgc_ids, _ = _extract_wd_claims(claims, 'P1908')
        odnb_ids, _ = _extract_wd_claims(claims, 'P1415')
        fag_ids, _ = _extract_wd_claims(claims, 'P535')
        cgn_ids, _ = _extract_wd_claims(claims, 'P821')

        resolved_refs: dict[str, list[str]] = {}
        for prop, key in prop_map.items():
            _, qlist = _extract_wd_claims(claims, prop)
            vals = [ref_labels.get(q, q) for q in qlist[:4]]
            if vals:
                resolved_refs[key] = vals

        enwiki = ent.get('sitelinks', {}).get('enwiki', {}).get('title')
        ext_links: dict[str, list[str]] = {}
        if dcb_ids:
            ext_links['dictionary_of_canadian_biography_P2753'] = [
                f'https://www.biographi.ca/en/bio/{x}E.html' for x in dcb_ids
            ]
        if adb_ids:
            ext_links['australian_dictionary_of_biography_P1907'] = [
                f'https://adb.anu.edu.au/biography/{x}' for x in adb_ids
            ]
        if dnzb_ids:
            ext_links['dictionary_of_nz_biography_P2745'] = [
                f'https://teara.govt.nz/en/biographies/{x}' for x in dnzb_ids
            ]
        if trove_ids:
            ext_links['nla_trove_people_australia_P1315'] = [
                f'https://trove.nla.gov.au/people/{x}' for x in trove_ids
            ]
        if cwgc_ids:
            ext_links['cwgc_P1908'] = [
                f'https://www.cwgc.org/find-records/find-war-dead/casualty-details/{x}/' for x in cwgc_ids
            ]
        if odnb_ids:
            ext_links['oxford_dnb_P1415'] = odnb_ids
        if fag_ids:
            ext_links['find_a_grave_P535'] = [f'https://www.findagrave.com/memorial/{x}' for x in fag_ids]
        if cgn_ids:
            ext_links['canadian_geographical_names_P821'] = cgn_ids

        records.append({
            'qid': qid,
            'is_human': is_human,
            'label': ent.get('labels', {}).get('en', {}).get('value'),
            'description': ent.get('descriptions', {}).get('en', {}).get('value'),
            'wikidata_url': f'https://www.wikidata.org/wiki/{qid}',
            'enwiki_url': ('https://en.wikipedia.org/wiki/' + urllib_parse.quote(enwiki.replace(' ', '_'))) if enwiki else None,
            'birth_dates': births,
            'death_dates': deaths,
            **resolved_refs,
            'external_ids_and_urls': ext_links,
        })

    return {
        'archive': 'Wikidata Commonwealth Biographical, Place & National Archive Identifier API',
        'status': 'VERIFIED_LIVE_HTTP_200',
        'query_url': s_url,
        'query': args.query.strip(),
        'returned': len(records),
        'records': records,
    }


# ---------------------------------------------------------------------------
# 6. Deterministic: commonwealth-route (Canada, Australia, New Zealand)
# ---------------------------------------------------------------------------

def cmd_commonwealth_route(args: argparse.Namespace) -> dict:
    """Deterministic multi-country Commonwealth archival research router."""
    country = args.country.lower()
    region = (args.region or '').strip().lower()
    y_from = args.year_from
    y_to = args.year_to
    rtype = args.record_type.lower()
    surname = (args.surname or '').strip()

    countries = ['canada', 'australia', 'new-zealand'] if country == 'all' else [country]
    plan: dict[str, dict] = {}

    if 'canada' in countries:
        can: dict[str, object] = {
            'jurisdiction_split': 'Vital statistics (B/M/D) are PROVINCIAL; Censuses (1851-1931), Immigration, Border Crossings & Military are FEDERAL (Library and Archives Canada / LAC).',
            'portals_status': {
                'LAC (bac-lac.gc.ca)': 'DOCUMENTED (Security Check / Cloudflare WAF blocks automated CLI)',
                'BAnQ Numérique (numerique.banq.qc.ca)': 'DOCUMENTED (interactive Quebec civil/notarial/census viewer)',
                'Archives of Ontario / FamilySearch': 'DOCUMENTED (1869+ vital books digitized; FamilySearch free account)',
                'BC Archives / Nova Scotia Archives / Manitoba Vital Stats / NB RS141': 'DOCUMENTED (100% free online provincial vital portals)',
                'Internet Archive (ia-commonwealth)': 'VERIFIED_LIVE_HTTP_200 (city directories, Lovell/Might/Henderson, sessional papers)',
                'Wikidata (wikidata-commonwealth)': 'VERIFIED_LIVE_HTTP_200 (Dictionary of Canadian Biography P2753)',
            },
            'high_yield_record_classes': [],
            'traps_and_firewalls': [
                '1901 & 1911 Canadian Census Goldmine: Unlike US/UK censuses, 1901 and 1911 record EXACT DAY, MONTH, and YEAR OF BIRTH, plus exact immigration year and naturalization year!',
                '1931 Canadian Census (Released June 2023): Covers the Great Depression eve, exact street address, radio ownership, birthplace of individual AND BOTH PARENTS, and occupation/industry.',
                'Quebec "dit" Names Firewall: French-Canadian pioneers and Carignan-Salières soldiers carried double surnames (e.g., Roy dit Desjardins, Gauthier dit Landreville); later branches dropped one half — ALWAYS search both!',
                'British Home Children (1869-1939): ~100,000+ UK/Scottish children sent by Barnardo, Quarrier, Macpherson, Middlemore, Catholic Emigration Assoc. Frequently changed surnames to foster family names or arrived under misstated ages — cross-check LAC Home Children index + UK Barnardo/Quarrier care files!',
                '1851 Canada Census (taken early 1852) & 1861 Canada Census: Many 1851/1861 schedules for parts of Ontario/Quebec/Maritimes are lost; 1861 is "age next birthday"!',
            ],
        }
        classes = []
        if rtype in ('all', 'census'):
            classes.append({
                'class': 'Federal & Colonial Censuses (1851, 1861, 1871, 1881, 1891, 1901, 1911, 1921, 1931 + Prairie 1906, 1916, 1926)',
                'notes': '1901 & 1911 give exact day/month/year of birth + immigration year. 1906/1916/1926 cover Manitoba, Saskatchewan & Alberta ONLY (showing exact Section-Township-Range homestead coordinates!). 1931 released 2023.',
            })
        if rtype in ('all', 'vital'):
            classes.append({
                'class': 'Provincial Civil Registration & Quebec Parish Registers',
                'notes': 'Quebec 1621+ (BAnQ/Drouin/PRDH); Nova Scotia 1864-1877 & 1908+ (free images); Ontario 1 Jul 1869+; BC 1 Sep 1872+ (free images); Manitoba 1882+ (free index); New Brunswick 1888+ (RS141 free images).',
            })
        if rtype in ('all', 'immigration', 'convict-home-children'):
            classes.append({
                'class': 'Passenger Lists (1865-1935), British Home Children (1869-1939) & St. Albans Border Crossings (M1464, 1895-1954)',
                'notes': 'Quebec/Halifax/Saint John/Vancouver incoming lists (1865-1935). US-Canada St. Albans Manifests (NARA M1464/M1465, 1895-1954) capture Canadians crossing south by rail AND UK immigrants sailing via Canadian ports (Montreal/Quebec/Halifax) bound for the US!',
            })
        if rtype in ('all', 'military'):
            classes.append({
                'class': 'WWI Canadian Expeditionary Force (CEF, RG 150, 1914-1918 — 100% Digitized)',
                'notes': '620,000+ complete multi-page service dossiers digitized free on LAC (attestation papers, medical boards, next-of-kin addresses in UK/Canada/US, pay assignments, casualty forms). Many US citizens and British migrants enlisted in the CEF in 1914-1916.',
            })
        if rtype in ('all', 'land-probate'):
            classes.append({
                'class': 'Western Land Grants (Dominion Lands Act 1872), Upper Canada Land Petitions & Provincial Surrogate/Probate',
                'notes': 'Dominion Homestead Files (MB/SK/AB/BC Railway Belt) record exact birthplace, prior residence, naturalization certificate number, and family size.',
            })
        can['high_yield_record_classes'] = classes
        if region:
            can['requested_province_focus'] = region
        plan['canada'] = can

    if 'australia' in countries:
        aus: dict[str, object] = {
            'emigrant_sibling_goldmine': (
                'Australian civil marriage (1856+) and death certificates are among the RICHEST genealogical documents '
                'on Earth. Unlike England/Wales GRO (which omits parents on deaths and mother maiden names on marriages), '
                'Australian certificates routinely record: BOTH parents full names (including MOTHER MAIDEN SURNAME), '
                'father occupation, exact birthplace (town/parish & county overseas), years spent in each Australian colony, '
                'age & place of marriage, and ALL living & deceased children with ages! Finding ONE sibling who died in '
                'Melbourne, Sydney, or Brisbane routinely breaks a UK/Irish/Scottish/Italian parish brick wall.'
            ),
            'colony_statutory_bdm_starts': {
                'Tasmania (TAS)': '1838 (commenced 1839; church registers 1803-1839; earliest statutory registration in Australia)',
                'Western Australia (WA)': '1841 (September 1841; Swan River colony church transcripts pre-1841)',
                'South Australia (SA)': '1842 (1 July 1842; free colony founded 1836 — no convict transportation)',
                'Victoria (VIC)': '1853 (1 July 1853; church 1836-1853; Port Phillip District events pre-1853 also in NSW index)',
                'New South Wales (NSW)': '1856 (1 March 1856; Early Church Records V1788-1856)',
                'Queensland (QLD)': '1856 (1 March 1856; church back to 1829; part of NSW until Dec 1859 separation)',
            },
            'portals_status': {
                'Queensland State Archives Open Data (qld-archives)': 'VERIFIED_LIVE_HTTP_200 (176 CKAN tables: Wills 1857-1940, Immigrants, Inquests, Naturalisations, Convicts, Orphanages, Hospital Deaths)',
                'Official UK Gazette (uk-gazette-commonwealth)': 'VERIFIED_LIVE_HTTP_200 (colonial appointments, intestates, military commissions)',
                'Trove (trove.nla.gov.au)': 'DOCUMENTED (Trove v3 API requires NLA API key; HTTP 401 without key)',
                'PROV Victoria (prov.vic.gov.au)': 'DOCUMENTED (AWS WAF Human Verification blocks automated CLI; inspect Wills 1841-1925 & Shipping in browser)',
                'NAA RecordSearch (recordsearch.naa.gov.au)': 'DOCUMENTED (WWI B2455 & WWII B883/A9300; session/Cloudflare gated against CLI)',
            },
            'high_yield_record_classes': [],
            'traps_and_firewalls': [
                'AUSTRALIAN CENSUS DESTRUCTION FIREWALL: Nearly ALL 19th- and 20th-century nominal Australian censuses (except 1828 NSW Census & scattered 1830s-1841 NSW/TAS musters) were deliberately DESTROYED after statistical tabulation! NEVER waste time hunting a "1901 or 1911 Australian Census" — substitute Commonwealth & State Electoral Rolls (1903-1980) + Sands/Post Office Directories + BDM certificates!',
                'NSW Transcription Agents Cost Saver: Official NSW Registry certificates cost ~AUD $60+, whereas accredited NSW Transcription Agents view the exact same register image and supply full verbatim transcripts for ~AUD $20-$28.',
                'Pre-Separation Borders: Port Phillip (Melbourne) pre-1851/1853 registrations appear in NSW Early Church Records (`V` prefix); Moreton Bay (Brisbane) pre-1859 appears in NSW records; Northern Territory 1863-1910 events were registered in South Australia!',
            ],
        }
        classes = []
        if rtype in ('all', 'vital'):
            classes.append({
                'class': 'State & Colony Civil BDM Certificates (TAS 1838, WA 1841, SA 1842, VIC 1853, NSW 1856, QLD 1856)',
                'notes': 'Free historical index searches on NSW, VIC, QLD, WA, TAS (Libraries Tasmania Names Index) & Genealogy SA. Run privacy-window / aus-bdm-eligibility to verify exact open dates and image download vs. transcription agent options.',
            })
        if rtype in ('all', 'census'):
            classes.append({
                'class': 'Commonwealth & State Electoral Rolls (1903-1980) & City/Post Office Directories',
                'notes': 'Mandatory federal enrollment (1903+, compulsory 1911/1924) tracks adults by exact street address, occupation, and household members across every federal election cycle — the primary substitute for destroyed Australian censuses!',
            })
        if rtype in ('all', 'military'):
            classes.append({
                'class': 'NAA WWI AIF Service Dossiers (Series B2455, 376,000+ 100% Digitized) & WWII (B883/A9300)',
                'notes': 'B2455 records exact birthplace (parish/town/county), next-of-kin overseas, medical exams, wounds, and post-war correspondence (e.g. 1920s-1960s pension/medal letters revealing updated addresses!).',
            })
        if rtype in ('all', 'convict-home-children', 'immigration'):
            classes.append({
                'class': 'Convict Indents, Musters & Ticket-of-Leave (1788-1868) + Assisted/Unassisted Immigration',
                'notes': 'Convict Indents (NSW 1788-1842, TAS 1803-1853, WA 1850-1868) list native place, calling, physical marks, trial court/date, and family left behind. Also check QSA Open Data (`qld-archives`) for QLD convicts 1824-1839 & immigrants 1864-1932!',
            })
        if rtype in ('all', 'land-probate'):
            classes.append({
                'class': 'Colonial Wills, Probate Packets, Inquests & Naturalisations',
                'notes': 'Queensland Wills (1857-1940), Inquests (1859-1905), and Naturalisations (1851-1908) are live via `qld-archives` with direct scan links. Victorian Wills (1841-1925) & Inquests are digitized on PROV (browser-only due to WAF).',
            })
        aus['high_yield_record_classes'] = classes
        if region:
            aus['requested_state_focus'] = region
        plan['australia'] = aus

    if 'new-zealand' in countries:
        nz: dict[str, object] = {
            'portals_status': {
                'DigitalNZ Open v3 (digitalnz)': 'VERIFIED_LIVE_HTTP_200 (5.51M+ Papers Past articles + Auckland Museum Online Cenotaph + Archives NZ + Turnbull Library)',
                'Wikidata (wikidata-commonwealth)': 'VERIFIED_LIVE_HTTP_200 (Dictionary of New Zealand Biography P2745 + CWGC P1908)',
                'NZ DIA Historical BDM (bdmhistoricalrecords.dia.govt.nz)': 'DOCUMENTED (1840+/1848+ free index; printouts cheaper than certificates)',
                'Papers Past (paperspast.natlib.govt.nz)': 'DOCUMENTED (Incapsula WAF blocks direct scraping; query cleanly via `digitalnz --category Newspapers`)',
                'Auckland Museum Online Cenotaph': 'DOCUMENTED (403 on direct API; indexed cleanly via `digitalnz --category Archives`)',
                'Archives New Zealand (collections.archives.govt.nz)': 'DOCUMENTED (Incapsula WAF; probate files, passenger lists, military personnel files)',
            },
            'high_yield_record_classes': [],
            'traps_and_firewalls': [
                'NZ Census Destruction Firewall: Like Australia, New Zealand destroyed nearly all national census schedules prior to 1966 (with only tiny 1840s-1850s fragments surviving) — use Electoral Rolls (1853+), Wise\'s/Stone\'s Directories, and BDM instead!',
                'NZ BDM Registration Year Trap: In NZ Historical BDM indexes, the first 4 digits of the registration number (`YYYY/...`) are the YEAR OF REGISTRATION, NOT necessarily the year of birth/death (late Dec events appear in early Jan next year)!',
                'Printout vs. Certificate Tip: On NZ DIA Historical BDM, order a "Printout" (complete transcript/image of the full register page, much cheaper) rather than an official "Certificate" for genealogical research — post-1876 NZ registrations list parents, mother maiden name, birthplaces, and marriage details!',
                'Māori Registration & Land Court Cross-Reference: Separate Māori marriage registers began 1911 and Māori birth/death registers in 1913 (integrated 1961). Before 1913, trace whakapapa through Māori Land Court Minute Books (Archives NZ, 1865+, rich multi-generation oral whakapapa testimony!).',
            ],
        }
        classes = []
        if rtype in ('all', 'vital'):
            classes.append({
                'class': 'NZ DIA Historical BDM (1840+/1848+)',
                'notes': 'Statutory B/D began 1 Jan 1848 (Marriages 1854), with early records from 1840. Post-1876 deaths and births carry rich parent, birthplace, and marriage-duration fields.',
            })
        if rtype in ('all', 'census'):
            classes.append({
                'class': 'NZ Electoral Rolls (1853+) & Wise\'s / Stone\'s Directories',
                'notes': 'Male property/resident rolls from 1853; universal women\'s suffrage added women in 1893 (world\'s first self-governing nation!); Māori Rolls from 1868 (4 Māori electorates).',
            })
        if rtype in ('all', 'military'):
            classes.append({
                'class': 'NZEF WWI & WWII Service Files (Archives NZ) + Auckland Museum Online Cenotaph',
                'notes': 'Search Online Cenotaph directly via `digitalnz --category Archives`; full WWI NZEF files are digitized in Archives NZ Collections.',
            })
        if rtype in ('all', 'land-probate', 'immigration'):
            classes.append({
                'class': 'NZ Probate Files (Archives NZ), Assisted Passenger Lists (1855-1900s) & Māori Land Court Minute Books',
                'notes': 'Probate files across Auckland, Wellington, Christchurch, and Dunedin registries are heavily digitized on FamilySearch & Archives NZ.',
            })
        nz['high_yield_record_classes'] = classes
        plan['new_zealand'] = nz

    return {
        'tool': 'commonwealth-route',
        'query_parameters': {
            'country': args.country,
            'region': args.region,
            'year_from': y_from,
            'year_to': y_to,
            'record_type': args.record_type,
            'surname': surname or None,
        },
        'routing_plans': plan,
    }


# ---------------------------------------------------------------------------
# 7. Deterministic: privacy-window / aus-bdm-eligibility
# ---------------------------------------------------------------------------

PRIVACY_RULES: dict[str, dict] = {
    # Australia
    'nsw': {
        'country': 'australia',
        'label': 'New South Wales, Australia',
        'portal_name': 'NSW Registry of Births, Deaths & Marriages',
        'portal_url': 'https://familyhistory.bdm.nsw.gov.au/',
        'statutory_start': {'birth': 1856, 'marriage': 1856, 'death': 1856},
        'early_church_range': (1788, 1856),
        'cutoff_years': {'birth': 100, 'marriage': 50, 'death': 30},
        'free_online_index': True,
        'image_or_transcript_tip': 'Use an official NSW Transcription Agent (~AUD $20-$28) instead of paying full registry certificate prices (~AUD $60+); they transcribe the exact same original register image.',
        'notes': 'Includes Port Phillip (Melbourne) pre-1851/1853 and Moreton Bay (Brisbane) pre-1859 church/early registrations (V-prefix volumes).',
    },
    'vic': {
        'country': 'australia',
        'label': 'Victoria, Australia',
        'portal_name': 'Births, Deaths and Marriages Victoria',
        'portal_url': 'https://www.bdm.vic.gov.au/search-your-family-history',
        'statutory_start': {'birth': 1853, 'marriage': 1853, 'death': 1853},
        'early_church_range': (1836, 1853),
        'cutoff_years': {'birth': 100, 'marriage': 60, 'death': 30},
        'free_online_index': True,
        'image_or_transcript_tip': 'Free online historical index; instant downloadable uncertified historical image PDFs cost ~AUD $20. Events at sea (1853-1920) are also indexed.',
        'notes': 'Pre-1853 events in the Port Phillip District may also appear in NSW Early Church Records.',
    },
    'qld': {
        'country': 'australia',
        'label': 'Queensland, Australia',
        'portal_name': 'Queensland Family History Research Service (BDM)',
        'portal_url': 'https://www.familyhistory.bdm.qld.gov.au/',
        'statutory_start': {'birth': 1856, 'marriage': 1856, 'death': 1856},
        'early_church_range': (1829, 1856),
        'cutoff_years': {'birth': 100, 'marriage': 75, 'death': 30},
        'free_online_index': True,
        'image_or_transcript_tip': 'Free online historical index with low-cost instant downloadable uncertified historical certificate images.',
        'notes': 'Queensland separated from NSW in Dec 1859; check NSW BDM for pre-1859 Moreton Bay registrations too.',
    },
    'sa': {
        'country': 'australia',
        'label': 'South Australia, Australia',
        'portal_name': 'SA.GOV.AU / Genealogy SA Online Database',
        'portal_url': 'https://www.genealogysa.org.au/resources/online-database-search',
        'statutory_start': {'birth': 1842, 'marriage': 1842, 'death': 1842},
        'early_church_range': (1836, 1842),
        'cutoff_years': {'birth': 100, 'marriage': 75, 'death': 30},
        'free_online_index': True,
        'image_or_transcript_tip': 'Genealogy SA indexes births (1842-1928), marriages (1842-1937), and deaths (1842-1972/1996); SA BDM issues digital images for births >100 yrs, marriages >75 yrs, deaths >30 yrs.',
        'notes': 'Northern Territory events 1863-1910 were registered in South Australia.',
    },
    'wa': {
        'country': 'australia',
        'label': 'Western Australia, Australia',
        'portal_name': 'WA BDM Online Index Search Tool',
        'portal_url': 'https://www.wa.gov.au/organisation/department-of-justice/online-index-search-tool',
        'statutory_start': {'birth': 1841, 'marriage': 1841, 'death': 1841},
        'early_church_range': (1829, 1841),
        'cutoff_years': {'birth': 100, 'marriage': 75, 'death': 30},
        'free_online_index': True,
        'image_or_transcript_tip': 'Free WA Online Index; Open Era uncertified plain-paper copies cost AUD $25 (no ID required for Open Era records).',
        'notes': 'Compulsory registration began September 1841; pre-1841 colonial transcripts are at Battye Library / SROWA.',
    },
    'tas': {
        'country': 'australia',
        'label': 'Tasmania, Australia',
        'portal_name': 'Libraries Tasmania — Tasmanian Names Index / TAS BDM',
        'portal_url': 'https://librariestas.ent.sirsidynix.net.au/client/en_AU/names/',
        'statutory_start': {'birth': 1838, 'marriage': 1838, 'death': 1838},
        'early_church_range': (1803, 1838),
        'cutoff_years': {'birth': 100, 'marriage': 75, 'death': 25},
        'free_online_index': True,
        'image_or_transcript_tip': 'Libraries Tasmania Names Index provides FREE digitized register images for 1803-1899 B/M/D (and indexes 1900-1921 B, 1900-1930 M, 1900-1939 D). Statutory certificates open at >100 B / >75 M / >25 D.',
        'notes': 'Act passed 1838 (earliest civil registration in Australia; commenced 1839).',
    },
    # New Zealand
    'nz': {
        'country': 'new-zealand',
        'label': 'New Zealand',
        'portal_name': 'NZ DIA Historical Birth, Death & Marriage Records',
        'portal_url': 'https://www.bdmhistoricalrecords.dia.govt.nz/',
        'statutory_start': {'birth': 1848, 'marriage': 1854, 'death': 1848},
        'early_church_range': (1840, 1848),
        'cutoff_years': {'birth': 100, 'marriage': 75, 'death': 50},
        'free_online_index': True,
        'image_or_transcript_tip': 'Free online historical index (1840+). Order a "Printout" (much cheaper than a legal "Certificate") for full register details. Note: NZ also opens births of deceased persons if death >=50 yrs ago or birth >=80 yrs ago, and deaths if deceased born >=80 yrs ago; Marriages moved from 80 to 75 yrs under the 2021 Act.',
        'notes': 'Māori marriages recorded from 1911 and Māori births/deaths from 1913 (integrated 1961). Registration numbers start with registration year, not necessarily event year.',
    },
    # Canada
    'ontario': {
        'country': 'canada',
        'label': 'Ontario, Canada',
        'portal_name': 'Archives of Ontario (via FamilySearch / Ancestry)',
        'portal_url': 'https://www.archives.gov.on.ca/topic/birth-marriage-and-death/',
        'statutory_start': {'birth': 1869, 'marriage': 1869, 'death': 1869},
        'early_church_range': (1780, 1869),
        'cutoff_years': {'birth': 105, 'marriage': 80, 'death': 70},
        'free_online_index': True,
        'image_or_transcript_tip': 'Ontario Vital Statistics transfer to Archives of Ontario at 105 yrs (Births), 80 yrs (Marriages), and 70 yrs (Deaths) — digitized free on FamilySearch (plus Overseas Deaths 1939-1947). Pre-1869 County Marriage Registers (1858-1869) also survive.',
        'notes': 'Civil registration began 1 July 1869. Recent closed records require direct ServiceOntario application by eligible next-of-kin.',
    },
    'quebec': {
        'country': 'canada',
        'label': 'Quebec, Canada',
        'portal_name': 'BAnQ Numérique / Directeur de l\'état civil / PRDH / Drouin',
        'portal_url': 'https://www.banq.qc.ca/vital-records/',
        'statutory_start': {'birth': 1621, 'marriage': 1621, 'death': 1621},
        'early_church_range': (1621, 1621),
        'cutoff_years': {'birth': 100, 'marriage': 100, 'death': 100},
        'free_online_index': True,
        'image_or_transcript_tip': 'Before 1994, clergy kept duplicate civil-status registers (church + judicial court greffe). Records >100 yrs old are transferred annually to BAnQ (free on BAnQ Numérique); <100 yrs are restricted at Directeur de l\'état civil (though Drouin marriage indexes extend ~1940s-1967).',
        'notes': 'Remember Quebec "dit" alias names and check notarial marriage contracts (contrats de mariage) on BAnQ.',
    },
    'nova-scotia': {
        'country': 'canada',
        'label': 'Nova Scotia, Canada',
        'portal_name': 'Nova Scotia Archives — Historical Vital Statistics',
        'portal_url': 'https://archives.novascotia.ca/vital-statistics/',
        'statutory_start': {'birth': 1864, 'marriage': 1758, 'death': 1864},
        'early_church_range': (1758, 1864),
        'cutoff_years': {'birth': 100, 'marriage': 75, 'death': 50},
        'free_online_index': True,
        'image_or_transcript_tip': '100% FREE online index AND free digitized register images on archives.novascotia.ca once past 100/75/50 years!',
        'notes': 'CRITICAL GAP: Birth & death civil registration ran 1864-1877, LAPSED 1877-1908 (marriages continued!), and resumed continuously on 1 Oct 1908 (check Delayed Birth Registrations & parish registers for 1877-1908).',
        'gap_range': (1878, 1907),
    },
    'bc': {
        'country': 'canada',
        'label': 'British Columbia, Canada',
        'portal_name': 'Royal BC Museum / BC Archives Genealogy',
        'portal_url': 'https://search-collections.royalbcmuseum.bc.ca/Genealogy',
        'statutory_start': {'birth': 1872, 'marriage': 1872, 'death': 1872},
        'early_church_range': (1849, 1872),
        'cutoff_years': {'birth': 120, 'marriage': 75, 'death': 20},
        'free_online_index': True,
        'image_or_transcript_tip': '100% FREE online index and many digitized images on Royal BC Museum! BC has North America\'s shortest death privacy window (20 years).',
        'notes': 'Civil registration began 1 September 1872.',
    },
    'manitoba': {
        'country': 'canada',
        'label': 'Manitoba, Canada',
        'portal_name': 'Manitoba Vital Statistics Agency — Genealogy Search',
        'portal_url': 'https://vitalstats.gov.mb.ca/Query.php',
        'statutory_start': {'birth': 1882, 'marriage': 1882, 'death': 1882},
        'early_church_range': (1813, 1882),
        'cutoff_years': {'birth': 100, 'marriage': 80, 'death': 70},
        'free_online_index': True,
        'image_or_transcript_tip': '100% FREE online index (Births >100 yrs click "Detail View" for mother maiden name!); full original photocopy costs CAD $12 by mail/fax.',
        'notes': 'Red River church registers (Hudson\'s Bay / St. Boniface / St. John\'s) pre-date 1882.',
    },
    'new-brunswick': {
        'country': 'canada',
        'label': 'New Brunswick, Canada',
        'portal_name': 'Provincial Archives of New Brunswick (RS141)',
        'portal_url': 'https://archives.gnb.ca/Search/VISSE/',
        'statutory_start': {'birth': 1888, 'marriage': 1888, 'death': 1888},
        'early_church_range': (1784, 1888),
        'cutoff_years': {'birth': 100, 'marriage': 75, 'death': 50},
        'free_online_index': True,
        'image_or_transcript_tip': '100% FREE online RS141 database with digitized vital images (plus Late Registrations of Births 1810-1887 and County Marriage Registers 1789-1887).',
        'notes': 'Compulsory provincial civil registration began 1 January 1888.',
    },
}

REGION_ALIASES = {
    'on': 'ontario',
    'qc': 'quebec',
    'pq': 'quebec',
    'ns': 'nova-scotia',
    'novascotia': 'nova-scotia',
    'british-columbia': 'bc',
    'british columbia': 'bc',
    'mb': 'manitoba',
    'nb': 'new-brunswick',
    'newbrunswick': 'new-brunswick',
    'new-south-wales': 'nsw',
    'new south wales': 'nsw',
    'victoria': 'vic',
    'queensland': 'qld',
    'south-australia': 'sa',
    'south australia': 'sa',
    'western-australia': 'wa',
    'western australia': 'wa',
    'tasmania': 'tas',
    'new-zealand': 'nz',
    'new zealand': 'nz',
}


def cmd_privacy_window(args: argparse.Namespace) -> dict:
    """Compute exact statutory public index & open-certificate availability."""
    raw_region = args.region.strip().lower()
    region_key = REGION_ALIASES.get(raw_region, raw_region)
    if region_key not in PRIVACY_RULES:
        raise ValueError(
            f'Unsupported region "{args.region}". Valid regions: {", ".join(sorted(PRIVACY_RULES))}'
        )

    rule = PRIVACY_RULES[region_key]
    if args.country and args.country.lower() != rule['country']:
        raise ValueError(
            f'Region "{region_key}" belongs to "{rule["country"]}", not "{args.country}".'
        )

    ref_year = args.reference_year if args.reference_year is not None else datetime.date.today().year
    event = args.event.lower()
    year = args.year
    stat_start = rule['statutory_start'][event]
    cutoff = rule['cutoff_years'][event]
    age_of_record = ref_year - year
    opens_in_year = year + cutoff

    gap_range = rule.get('gap_range')
    in_ns_gap = bool(
        region_key == 'nova-scotia'
        and event in ('birth', 'death')
        and gap_range
        and gap_range[0] <= year <= gap_range[1]
    )

    if year < stat_start:
        ec_start, ec_end = rule['early_church_range']
        if year >= ec_start:
            status = 'PRE_STATUTORY_CHURCH_FALLBACK'
            eligibility = 'NO_STATUTORY_CIVIL_RECORD_USE_CHURCH_OR_PARENT_COLONY'
        else:
            status = 'PRE_SETTLEMENT_OR_PRE_REGISTER'
            eligibility = 'NO_STATUTORY_CIVIL_RECORD'
        is_open = True
    elif in_ns_gap:
        status = 'STATUTORY_REGISTRATION_GAP_1878_1907'
        eligibility = 'CHECK_DELAYED_BIRTH_REGISTRATIONS_AND_CHURCH_REGISTERS'
        is_open = True
    elif age_of_record >= cutoff:
        status = 'OPEN_HISTORICAL_INDEX_AND_CERTIFICATE'
        eligibility = 'PUBLICLY_SEARCHABLE_AND_ORDERABLE_WITHOUT_ID_OR_CONSENT'
        is_open = True
    else:
        status = 'CLOSED_RESTRICTED_PRIVACY_WINDOW'
        eligibility = f'RESTRICTED_UNTIL_{opens_in_year}_NEXT_OF_KIN_OR_CONSENT_REQUIRED'
        is_open = False

    return {
        'tool': 'privacy-window',
        'country': rule['country'],
        'region': region_key,
        'jurisdiction_label': rule['label'],
        'event_type': event,
        'event_year': year,
        'reference_year': ref_year,
        'record_age_years': age_of_record,
        'statutory_registration_start_year': stat_start,
        'statutory_privacy_cutoff_years': cutoff,
        'all_event_cutoffs_years': rule['cutoff_years'],
        'status': status,
        'eligibility': eligibility,
        'is_publicly_open': is_open,
        'opens_publicly_in_year': opens_in_year if year >= stat_start else None,
        'years_remaining_until_open': max(0, opens_in_year - ref_year) if year >= stat_start else 0,
        'free_online_index': rule['free_online_index'],
        'official_portal': {
            'name': rule['portal_name'],
            'url': rule['portal_url'],
        },
        'cost_and_archive_routing': rule['image_or_transcript_tip'],
        'jurisdiction_notes': rule['notes'],
    }


def write_output(data: dict, output_path: str) -> None:
    parent = os.path.dirname(os.path.abspath(output_path))
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write('\n')


def main() -> None:
    parser = argparse.ArgumentParser(
        description='Stdlib-only CLI for Canadian, Australian & New Zealand (Commonwealth) Genealogy'
    )
    sub = parser.add_subparsers(dest='command', required=True)

    # 1. digitalnz
    p_dnz = sub.add_parser('digitalnz', help='Query DigitalNZ Open v3 API (Papers Past, Online Cenotaph, Archives NZ)')
    p_dnz.add_argument('--query', required=True, help='Search text (e.g. "Cuthbertson" or "James Smith Auckland")')
    p_dnz.add_argument(
        '--category',
        default='all',
        choices=['all', 'Newspapers', 'Archives', 'Images', 'Books', 'Manuscripts', 'Maps', 'Articles', 'newspapers', 'archives', 'images', 'books'],
        help='Filter by DigitalNZ category (default: all; Newspapers = Papers Past, Archives = Cenotaph/Archives NZ)',
    )
    p_dnz.add_argument('--century', type=int, default=None, choices=[1700, 1800, 1900, 2000], help='Century filter (1800 = 1800-1899, 1900 = 1900-1999)')
    p_dnz.add_argument('--partner', default='', help='Optional content partner filter')
    p_dnz.add_argument('--page', type=int, default=1, help='Page number (default 1)')
    p_dnz.add_argument('--limit', type=int, default=10, help='Maximum records (1-100)')
    p_dnz.add_argument('--output', required=True, help='Output UTF-8 JSON file path')

    # 2. qld-archives
    p_qsa = sub.add_parser('qld-archives', help='Query Queensland State Archives Open Data CKAN Datastore')
    p_qsa.add_argument('--query', required=True, help='Search term (surname, ship, or locality)')
    p_qsa.add_argument(
        '--category',
        default='all',
        choices=['all', 'wills', 'immigration', 'inquests', 'naturalisations', 'hospital-deaths', 'orphanages', 'convicts', 'divorces', 'digitised'],
        help='Queensland State Archives dataset category (default: all)',
    )
    p_qsa.add_argument('--limit', type=int, default=5, help='Max records per table (1-25)')
    p_qsa.add_argument('--output', required=True, help='Output UTF-8 JSON file path')

    # 3. ia-commonwealth
    p_ia = sub.add_parser('ia-commonwealth', help='Query Internet Archive for Canadian/Australian/NZ directories, rolls & texts')
    p_ia.add_argument('--query', required=True, help='Search query (e.g. "Toronto" or "Cuthbertson")')
    p_ia.add_argument('--country', default='all', choices=['all', 'canada', 'australia', 'new-zealand'], help='Target country')
    p_ia.add_argument('--doc-type', default='all', choices=['all', 'directory', 'electoral', 'military', 'newspaper', 'gazetteer'], help='Document class bias')
    p_ia.add_argument('--start-year', type=int, default=None, help='Start year (YYYY)')
    p_ia.add_argument('--end-year', type=int, default=None, help='End year (YYYY)')
    p_ia.add_argument('--limit', type=int, default=10, help='Max results (1-100)')
    p_ia.add_argument('--output', required=True, help='Output UTF-8 JSON file path')

    # 4. uk-gazette-commonwealth
    p_gaz = sub.add_parser('uk-gazette-commonwealth', help='Query Official UK Gazette for Commonwealth colonial notices')
    p_gaz.add_argument('--query', required=True, help='Surname or subject (e.g. "Cuthbertson" or "intestate")')
    p_gaz.add_argument('--country', default='all', choices=['all', 'canada', 'australia', 'new-zealand'], help='Commonwealth country scope')
    p_gaz.add_argument('--edition', default='all', choices=['all', 'london', 'edinburgh', 'belfast'], help='Gazette edition')
    p_gaz.add_argument('--start-year', type=int, default=None, help='Start year (YYYY)')
    p_gaz.add_argument('--end-year', type=int, default=None, help='End year (YYYY)')
    p_gaz.add_argument('--page', type=int, default=1, help='Page number')
    p_gaz.add_argument('--limit', type=int, default=10, help='Max notices (1-100)')
    p_gaz.add_argument('--output', required=True, help='Output UTF-8 JSON file path')

    # 5. wikidata-commonwealth
    p_wd = sub.add_parser('wikidata-commonwealth', help='Resolve Wikidata Commonwealth persons/places & DCB/ADB/DNZB/CWGC IDs')
    p_wd.add_argument('--query', required=True, help='Person or place name (e.g. "Ned Kelly", "Kate Sheppard", "John A. Macdonald")')
    p_wd.add_argument('--persons-only', action='store_true', help='Filter to human (Q5) entities only')
    p_wd.add_argument('--limit', type=int, default=5, help='Max candidate entities (1-15)')
    p_wd.add_argument('--output', required=True, help='Output UTF-8 JSON file path')

    # 6. commonwealth-route
    p_rt = sub.add_parser('commonwealth-route', help='Route research across Canada, Australia & New Zealand')
    p_rt.add_argument('--country', default='all', choices=['all', 'canada', 'australia', 'new-zealand'], help='Target country')
    p_rt.add_argument('--region', default='', help='Optional province or state (e.g. ontario, nsw, vic, nz)')
    p_rt.add_argument('--year-from', type=int, default=1800, help='Start year')
    p_rt.add_argument('--year-to', type=int, default=1960, help='End year')
    p_rt.add_argument(
        '--record-type',
        default='all',
        choices=['all', 'vital', 'census', 'immigration', 'military', 'land-probate', 'convict-home-children'],
        help='Record category',
    )
    p_rt.add_argument('--surname', default='', help='Optional target surname')
    p_rt.add_argument('--output', required=True, help='Output UTF-8 JSON file path')

    # 7. privacy-window (alias: aus-bdm-eligibility)
    p_pw = sub.add_parser(
        'privacy-window',
        aliases=['aus-bdm-eligibility'],
        help='Compute exact statutory public index & open-certificate availability across CA/AU/NZ',
    )
    p_pw.add_argument('--country', default='', choices=['', 'canada', 'australia', 'new-zealand'], help='Optional country cross-check')
    p_pw.add_argument(
        '--region',
        required=True,
        help='Province/State/Country: ontario, quebec, nova-scotia, bc, manitoba, new-brunswick, nsw, vic, qld, sa, wa, tas, nz',
    )
    p_pw.add_argument('--event', required=True, choices=['birth', 'marriage', 'death'], help='Vital event type')
    p_pw.add_argument('--year', type=int, required=True, help='Year of event (YYYY)')
    p_pw.add_argument('--reference-year', type=int, default=None, help='Reference year for cutoff calculation (default: current year)')
    p_pw.add_argument('--output', required=True, help='Output UTF-8 JSON file path')

    args = parser.parse_args()
    try:
        if args.command == 'digitalnz':
            data = cmd_digitalnz(args)
        elif args.command == 'qld-archives':
            data = cmd_qld_archives(args)
        elif args.command == 'ia-commonwealth':
            data = cmd_ia_commonwealth(args)
        elif args.command == 'uk-gazette-commonwealth':
            data = cmd_uk_gazette_commonwealth(args)
        elif args.command == 'wikidata-commonwealth':
            data = cmd_wikidata_commonwealth(args)
        elif args.command == 'commonwealth-route':
            data = cmd_commonwealth_route(args)
        elif args.command in ('privacy-window', 'aus-bdm-eligibility'):
            data = cmd_privacy_window(args)
        else:
            raise ValueError(f'Unknown command {args.command}')
        write_output(data, args.output)
    except Exception as e:
        print(f'Error: {e}', file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
