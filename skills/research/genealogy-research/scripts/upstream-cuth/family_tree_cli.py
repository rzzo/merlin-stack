#!/usr/bin/env python3
# Copyright 2026 Jacob Cuthbertson (@ItsCuthulhu)
# Licensed under the Apache License, Version 2.0 (see LICENSE and NOTICE).
#
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Stdlib-only CLI for Ahnentafel math, biological/provenance/privacy auditing,
single-file interactive surname-colored HTML family tree generation,
animated spatio-temporal diaspora/migration atlas generation, and
strictly living-redacted GEDCOM 5.5.1 export.

Subcommands:
  ahnentafel          Inspect Ahnentafel relationships (generation, parents, child, spouse, lineage path)
  audit               Run biological, chronological, provenance, weakest-link & living-privacy checks on tree.json
  build-html          Generate a self-contained, XSS-escaped, living-redacted interactive HTML family tree
  build-migration-map Generate an animated spatio-temporal migration & diaspora map (uncertainty-encoded, event-typed arcs, proximity clustering, living-redacted)
  export-gedcom       Export a strictly living-redacted GEDCOM 5.5.1 file
"""

import argparse
import hashlib
import html
import json
import math
import os
import re
from datetime import datetime, timezone

VALID_LEVELS = {'Document', 'Published', 'Family', 'Missing'}
PII_PATTERNS = [
    (re.compile(r'\b\d{3}-\d{2}-\d{4}\b'), 'Possible US SSN pattern'),
    (re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b'), 'Email address'),
    (re.compile(r'(?<!\d)(?:\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]\d{3}[-.\s]\d{4}(?!\d)'), 'Phone number'),
]


def parse_year(val: str | None) -> int | None:
    if not val:
        return None
    m = re.search(r'\b(1\d{3}|20\d{2})\b', str(val))
    return int(m.group(1)) if m else None


def safe_url(url: str | None) -> str:
    if not url:
        return ''
    u = str(url).strip()
    if u.lower().startswith(('http://', 'https://')):
        return u
    return ''


def is_living_or_unknown(person: dict) -> bool:
    """Treat living=True OR missing/unknown death (unless born > 115 yrs ago) as living for privacy safety."""
    if person.get('living') is True:
        return True
    if person.get('living') is False:
        return False
    death = person.get('death') or {}
    if isinstance(death, dict) and (death.get('date') or death.get('place')):
        return False
    birth = person.get('birth') or {}
    by = parse_year(birth.get('date') if isinstance(birth, dict) else '')
    if by is not None and (datetime.now(timezone.utc).year - by) >= 115:
        return False
    return True


def canonical_surname(name: str) -> str:
    cleaned = re.sub(r'\([^)]*\)', ' ', name or '').strip()
    cleaned = re.sub(r'\s+', ' ', cleaned)
    if not cleaned or cleaned.lower() in ('unknown', 'missing', '?'):
        return 'Unknown'
    tokens = cleaned.split()
    if len(tokens) == 1:
        return tokens[0]
    particles = {'de', 'del', 'la', 'las', 'los', 'da', 'do', 'dos', 'di', 'van', 'von', 'der', 'den', 'op', 'ten', 'ter', 'mac', 'mc', 'st', 'st.'}
    # Preserve multi-word surnames like "Di Leo", "Van Liew", "de la Cruz"
    i = len(tokens) - 1
    parts = [tokens[i]]
    while i > 1 and tokens[i - 1].lower() in particles:
        i -= 1
        parts.insert(0, tokens[i])
    return ' '.join(parts)


def surname_color(surname: str) -> str:
    if not surname or surname == 'Unknown':
        return '#64748b'
    h = int(hashlib.sha256(surname.lower().encode('utf-8')).hexdigest()[:8], 16)
    hue = h % 360
    sat = 64 + (h >> 8) % 16
    lit = 36 + (h >> 16) % 10
    return f'hsl({hue}, {sat}%, {lit}%)'


def ahnentafel_info(n: int) -> dict:
    if n < 1:
        raise ValueError('Ahnentafel number must be >= 1')
    gen = int(math.floor(math.log2(n))) + 1
    path = []
    cur = n
    while cur > 1:
        path.append('Father' if cur % 2 == 0 else 'Mother')
        cur //= 2
    path.reverse()
    side = 'Root' if n == 1 else ('Paternal' if path[0] == 'Father' else 'Maternal')
    return {
        'ahnentafel': n,
        'generation': gen,
        'side': side,
        'lineage_from_root': ' -> '.join(['Root'] + path),
        'father_ahnentafel': 2 * n,
        'mother_ahnentafel': 2 * n + 1,
        'child_ahnentafel': None if n == 1 else n // 2,
        'partner_ahnentafel': None if n == 1 else (n + 1 if n % 2 == 0 else n - 1),
    }


def sanitize_person_for_output(person: dict) -> dict:
    """Hard privacy firewall: living/unknown-death people get NAME + Ahnentafel ONLY."""
    n = int(person['ahnentafel'])
    living = is_living_or_unknown(person)
    name = str(person.get('name') or 'Unknown').strip()
    sname = canonical_surname(name)
    base = {
        'ahnentafel': n,
        'generation': int(math.floor(math.log2(n))) + 1,
        'name': name,
        'surname': sname,
        'surname_color': surname_color(sname),
        'living': living,
        'link_to_child_proven': bool(person.get('link_to_child_proven', True)),
    }
    if living:
        base['privacy_redacted'] = True
        base['highest_level'] = 'Family'
        return base

    def clean_fact(fact):
        if not isinstance(fact, dict):
            return {'date': '', 'precision': '', 'place': '', 'level': 'Missing', 'source': '', 'url': ''}
        lvl = fact.get('level') if fact.get('level') in VALID_LEVELS else ('Published' if fact.get('source') else 'Missing')
        return {
            'date': str(fact.get('date') or '').strip(),
            'precision': str(fact.get('precision') or '').strip(),
            'place': str(fact.get('place') or '').strip(),
            'level': lvl,
            'source': str(fact.get('source') or '').strip(),
            'url': safe_url(fact.get('url')),
        }

    birth = clean_fact(person.get('birth'))
    marriage = clean_fact(person.get('marriage'))
    death = clean_fact(person.get('death'))
    extra_sources = []
    for s in person.get('sources') or []:
        if isinstance(s, dict):
            extra_sources.append({
                'label': str(s.get('label') or s.get('title') or 'Source').strip(),
                'level': s.get('level') if s.get('level') in VALID_LEVELS else 'Published',
                'url': safe_url(s.get('url')),
            })
        elif isinstance(s, str) and s.strip():
            extra_sources.append({'label': s.strip(), 'level': 'Published', 'url': ''})

    rank = {'Document': 3, 'Published': 2, 'Family': 1, 'Missing': 0}
    levels = [birth['level'], marriage['level'], death['level']] + [s['level'] for s in extra_sources]
    highest = max(levels, key=lambda x: rank.get(x, 0)) if levels else 'Missing'

    base.update({
        'alt_names': [str(a).strip() for a in (person.get('alt_names') or []) if str(a).strip()],
        'birth': birth,
        'marriage': marriage,
        'death': death,
        'occupation': str(person.get('occupation') or '').strip(),
        'story': str(person.get('story') or '').strip(),
        'siblings': [str(s).strip() for s in (person.get('siblings') or []) if str(s).strip()],
        'doubts': str(person.get('doubts') or '').strip(),
        'missing_document': str(person.get('missing_document') or '').strip(),
        'sources': extra_sources,
        'highest_level': highest,
    })
    return base


# --- 1. Subcommand: ahnentafel ---
def cmd_ahnentafel(args):
    return ahnentafel_info(args.number)


# --- 2. Subcommand: audit ---
def cmd_audit(args):
    raw = json.load(open(args.input, encoding='utf-8'))
    people = raw.get('people') if isinstance(raw, dict) else raw
    by_num = {}
    errors = []
    warnings = []
    privacy_flags = []
    next_docs = []

    for p in people:
        n = int(p['ahnentafel'])
        if n in by_num:
            errors.append({'ahnentafel': n, 'type': 'DUPLICATE_AHNENTAFEL', 'detail': f'Duplicate Ahnentafel #{n}'})
        by_num[n] = p

        # Living / unknown-death PII check
        living = is_living_or_unknown(p)
        if living:
            leaked_fields = []
            for fld in ('birth', 'marriage', 'death', 'occupation', 'story', 'siblings', 'address', 'email', 'phone', 'id_number'):
                val = p.get(fld)
                if isinstance(val, dict) and any(str(v).strip() for v in val.values()):
                    leaked_fields.append(fld)
                elif isinstance(val, (str, list)) and val:
                    leaked_fields.append(fld)
            if leaked_fields:
                privacy_flags.append({
                    'ahnentafel': n,
                    'name': p.get('name', ''),
                    'detail': f'Living/unknown-death person carries non-name fields ({", ".join(leaked_fields)}); build-html and export-gedcom will strip these automatically.',
                })

        # Scan all strings for raw SSN / email / phone leaks
        blob = json.dumps(p, ensure_ascii=False)
        for pat, desc in PII_PATTERNS:
            if pat.search(blob):
                privacy_flags.append({'ahnentafel': n, 'name': p.get('name', ''), 'detail': f'Detected {desc} in record!'})

        if living:
            continue

        birth = p.get('birth') or {}
        marriage = p.get('marriage') or {}
        death = p.get('death') or {}
        by = parse_year(birth.get('date') if isinstance(birth, dict) else '')
        my = parse_year(marriage.get('date') if isinstance(marriage, dict) else '')
        dy = parse_year(death.get('date') if isinstance(death, dict) else '')

        if by and dy:
            if dy < by:
                errors.append({'ahnentafel': n, 'name': p.get('name', ''), 'type': 'DEATH_BEFORE_BIRTH', 'detail': f'Death {dy} before birth {by}'})
            elif dy - by > 105:
                warnings.append({'ahnentafel': n, 'name': p.get('name', ''), 'type': 'LIFESPAN_OVER_105', 'detail': f'Lifespan {dy - by} yrs ({by}–{dy}); verify dates'})
        if by and my and my < by + 13:
            warnings.append({'ahnentafel': n, 'name': p.get('name', ''), 'type': 'MARRIAGE_TOO_YOUNG', 'detail': f'Marriage {my} vs birth {by}'})

        # Provenance completeness
        for fname, fobj in (('birth', birth), ('marriage', marriage), ('death', death)):
            if isinstance(fobj, dict) and (fobj.get('date') or fobj.get('place')):
                lvl = fobj.get('level')
                if lvl not in VALID_LEVELS:
                    errors.append({'ahnentafel': n, 'name': p.get('name', ''), 'type': 'MISSING_FACT_LEVEL', 'detail': f'{fname} missing valid level ({sorted(VALID_LEVELS)})'})
                if lvl != 'Missing' and not fobj.get('source'):
                    warnings.append({'ahnentafel': n, 'name': p.get('name', ''), 'type': 'MISSING_FACT_SOURCE', 'detail': f'{fname} ({lvl}) has no source citation'})

        if p.get('missing_document'):
            next_docs.append({'ahnentafel': n, 'name': p.get('name', ''), 'missing_document': p['missing_document'], 'proven_link': bool(p.get('link_to_child_proven', True))})

    # Parent-child biological chronology checks
    weak_links = []
    for n, child in sorted(by_num.items()):
        if not child.get('link_to_child_proven', True):
            weak_links.append({'ahnentafel': n, 'name': child.get('name', ''), 'generation': ahnentafel_info(n)['generation'], 'doubts': child.get('doubts', '')})
        cb = parse_year((child.get('birth') or {}).get('date') if isinstance(child.get('birth'), dict) else '')
        for role, pn in (('Father', 2 * n), ('Mother', 2 * n + 1)):
            parent = by_num.get(pn)
            if not parent or is_living_or_unknown(parent):
                continue
            pb = parse_year((parent.get('birth') or {}).get('date') if isinstance(parent.get('birth'), dict) else '')
            pd = parse_year((parent.get('death') or {}).get('date') if isinstance(parent.get('death'), dict) else '')
            pm = parse_year((parent.get('marriage') or {}).get('date') if isinstance(parent.get('marriage'), dict) else '')
            if cb and pb:
                age = cb - pb
                if age < 14:
                    errors.append({'ahnentafel': pn, 'name': parent.get('name', ''), 'type': 'PARENT_UNDER_14', 'detail': f'{role} age {age} at child #{n} birth ({cb})'})
                if role == 'Mother' and age > 55:
                    warnings.append({'ahnentafel': pn, 'name': parent.get('name', ''), 'type': 'MOTHER_OVER_55', 'detail': f'Mother age {age} at child #{n} birth ({cb})'})
            if cb and pd:
                max_after = 1 if role == 'Father' else 0
                if cb > pd + max_after:
                    errors.append({'ahnentafel': pn, 'name': parent.get('name', ''), 'type': 'BIRTH_AFTER_PARENT_DEATH', 'detail': f'Child #{n} born {cb} after {role} death {pd}'})
            if cb and pm and cb < pm:
                warnings.append({'ahnentafel': n, 'name': child.get('name', ''), 'type': 'BIRTH_BEFORE_PARENTS_MARRIAGE', 'detail': f'Child #{n} born {cb} before {role} marriage {pm} — verify or explain on card'})

    max_gen = max((ahnentafel_info(n)['generation'] for n in by_num), default=0)
    return {
        'title': raw.get('title', 'Family Tree') if isinstance(raw, dict) else 'Family Tree',
        'total_people': len(by_num),
        'max_generation_depth': max_gen,
        'status': 'FAIL_ERRORS_FOUND' if errors else ('PASS_WITH_WARNINGS' if (warnings or privacy_flags) else 'PASS_CLEAN'),
        'error_count': len(errors),
        'warning_count': len(warnings),
        'privacy_flag_count': len(privacy_flags),
        'errors': errors,
        'warnings': warnings,
        'privacy_flags': privacy_flags,
        'weakest_unproven_links': weak_links,
        'next_documents_queue': next_docs,
    }


# --- 3. Subcommand: export-gedcom ---
def build_gedcom_text(people_clean: list[dict], title: str) -> str:
    by_num = {p['ahnentafel']: p for p in people_clean}
    now_date = datetime.now(timezone.utc).strftime('%d %b %Y').upper()
    lines = [
        '0 HEAD',
        '1 SOUR GenealogyAgentSkills',
        '2 VERS 2.0',
        f'2 NAME {title}',
        f'1 DATE {now_date}',
        '1 GEDC',
        '2 VERS 5.5.1',
        '2 FORM LINEAGE-LINKED',
        '1 CHAR UTF-8',
    ]

    # Build families keyed by child's parent pair (2n, 2n+1)
    fams = {}
    for p in people_clean:
        n = p['ahnentafel']
        f_id = 2 * n
        m_id = 2 * n + 1
        if f_id in by_num or m_id in by_num:
            fam_key = (f_id if f_id in by_num else None, m_id if m_id in by_num else None)
            fams.setdefault(fam_key, []).append(n)

    fam_ids = {k: f'F{i + 1}' for i, k in enumerate(fams.keys())}

    for p in sorted(people_clean, key=lambda x: x['ahnentafel']):
        n = p['ahnentafel']
        sname = p['surname']
        full = p['name']
        if sname != 'Unknown' and full.endswith(sname):
            given = full[: -len(sname)].strip()
            ged_name = f'{given} /{sname}/'
        else:
            ged_name = full
        lines.append(f'0 @I{n}@ INDI')
        lines.append(f'1 NAME {ged_name}')
        if n > 1:
            lines.append('1 SEX ' + ('M' if n % 2 == 0 else 'F'))
        # HARD LIVING PRIVACY FIREWALL: living/unknown-death people get NAME + family link ONLY!
        if not p['living']:
            for tag, key in (('BIRT', 'birth'), ('DEAT', 'death')):
                fobj = p.get(key) or {}
                if fobj.get('date') or fobj.get('place'):
                    lines.append(f'1 {tag}')
                    if fobj.get('date'):
                        prefix = 'ABT ' if fobj.get('precision') == 'about' else ('BEF ' if fobj.get('precision') == 'before' else '')
                        lines.append(f'2 DATE {prefix}{fobj["date"]}')
                    if fobj.get('place'):
                        lines.append(f'2 PLAC {fobj["place"]}')
                    if fobj.get('source'):
                        lines.append(f'2 NOTE [{fobj.get("level", "Published")}] {fobj["source"]}')
            if p.get('occupation'):
                lines.append(f'1 OCCU {p["occupation"]}')
            if p.get('doubts'):
                lines.append(f'1 NOTE DOUBTS: {p["doubts"]}')
            if p.get('missing_document'):
                lines.append(f'1 NOTE NEXT DOC: {p["missing_document"]}')
        # Link to parent family
        fk = (2 * n if (2 * n) in by_num else None, (2 * n + 1) if (2 * n + 1) in by_num else None)
        if fk in fam_ids:
            lines.append(f'1 FAMC @{fam_ids[fk]}@')
        for k, fid in fam_ids.items():
            if n in k:
                lines.append(f'1 FAMS @{fid}@')

    for (f_id, m_id), children in fams.items():
        fid = fam_ids[(f_id, m_id)]
        lines.append(f'0 @{fid}@ FAM')
        if f_id:
            lines.append(f'1 HUSB @I{f_id}@')
        if m_id:
            lines.append(f'1 WIFE @I{m_id}@')
        # Add marriage ONLY if neither parent is living
        husb = by_num.get(f_id) if f_id else None
        wife = by_num.get(m_id) if m_id else None
        if (not husb or not husb['living']) and (not wife or not wife['living']):
            marr = (husb or wife or {}).get('marriage') or {}
            if marr.get('date') or marr.get('place'):
                lines.append('1 MARR')
                if marr.get('date'):
                    lines.append(f'2 DATE {marr["date"]}')
                if marr.get('place'):
                    lines.append(f'2 PLAC {marr["place"]}')
        for c in children:
            lines.append(f'1 CHIL @I{c}@')

    lines.append('0 TRLR')
    return '\n'.join(lines) + '\n'


def cmd_export_gedcom(args):
    raw = json.load(open(args.input, encoding='utf-8'))
    people_raw = raw.get('people') if isinstance(raw, dict) else raw
    title = raw.get('title', 'Ancestral Tree') if isinstance(raw, dict) else 'Ancestral Tree'
    clean = [sanitize_person_for_output(p) for p in people_raw]
    ged = build_gedcom_text(clean, title)
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, 'w', encoding='utf-8') as f:
        f.write(ged)
    print(f'Wrote privacy-redacted GEDCOM 5.5.1 to {args.output} ({len(clean)} individuals)')
    return None


# --- 4. Subcommand: build-html ---
HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>__TITLE__</title>
<style>
  :root { --bg:#0f172a; --panel:#1e293b; --card:#111827; --text:#f8fafc; --muted:#94a3b8; --border:#334155; --accent:#38bdf8; }
  * { box-sizing:border-box; }
  body { margin:0; font-family:system-ui,-apple-system,sans-serif; background:var(--bg); color:var(--text); }
  header { position:sticky; top:0; z-index:20; background:rgba(15,23,42,.95); backdrop-filter:blur(8px); border-bottom:1px solid var(--border); padding:12px 16px; display:flex; flex-wrap:wrap; gap:10px; align-items:center; justify-content:space-between; }
  header h1 { margin:0; font-size:1.1rem; }
  .controls { display:flex; flex-wrap:wrap; gap:8px; align-items:center; }
  input[type="search"] { background:#020617; color:var(--text); border:1px solid var(--border); border-radius:8px; padding:6px 10px; min-width:210px; }
  button { background:#1e293b; color:var(--text); border:1px solid var(--border); border-radius:8px; padding:6px 10px; cursor:pointer; font-size:.85rem; }
  button:hover { border-color:var(--accent); }
  .legend { display:flex; flex-wrap:wrap; gap:10px; padding:8px 16px; background:#0b1220; border-bottom:1px solid var(--border); font-size:.78rem; color:var(--muted); align-items:center; }
  .badge { display:inline-block; padding:2px 7px; border-radius:999px; font-size:.72rem; font-weight:600; }
  .lvl-Document { background:#14532d; color:#bbf7d0; }
  .lvl-Published { background:#1e3a8a; color:#bfdbfe; }
  .lvl-Family { background:#78350f; color:#fde68a; }
  .lvl-Missing { background:#3f3f46; color:#e4e4e7; }
  .layout { display:grid; grid-template-columns:1fr 360px; min-height:68vh; }
  @media (max-width: 900px) { .layout { grid-template-columns:1fr; } }
  .canvas-wrap { overflow:auto; padding:16px; }
  .columns { display:flex; gap:18px; align-items:flex-start; transform-origin:top left; }
  .gen-col { min-width:235px; max-width:255px; display:flex; flex-direction:column; gap:10px; }
  .gen-head { font-size:.78rem; text-transform:uppercase; letter-spacing:.06em; color:var(--muted); padding-bottom:4px; border-bottom:1px solid var(--border); }
  .card { background:var(--card); border:1px solid var(--border); border-left:5px solid var(--sname-color, #64748b); border-radius:10px; padding:10px; cursor:pointer; transition:transform .12s, border-color .12s; }
  .card.unproven { border-style:dashed; border-left-style:solid; }
  .card:hover, .card.active { border-color:var(--accent); transform:translateY(-1px); }
  .card.hidden { display:none; }
  .card-top { display:flex; justify-content:space-between; gap:6px; align-items:flex-start; }
  .card-name { font-weight:700; font-size:.92rem; line-height:1.25; }
  .ahn-tag { font-size:.7rem; color:var(--muted); font-family:ui-monospace,monospace; }
  .card-meta { font-size:.78rem; color:var(--muted); margin-top:4px; }
  .sname-pill { display:inline-block; margin-top:5px; padding:1px 7px; border-radius:999px; font-size:.7rem; color:#fff; background:var(--sname-color, #64748b); }
  aside { background:var(--panel); border-left:1px solid var(--border); padding:16px; overflow:auto; }
  aside h2 { margin:0 0 6px; font-size:1.05rem; }
  .fact-box { background:#0f172a; border:1px solid var(--border); border-radius:8px; padding:9px; margin:8px 0; font-size:.84rem; }
  .rel-btns { display:flex; flex-wrap:wrap; gap:6px; margin:8px 0; }
  .summaries { display:grid; grid-template-columns:1fr 1fr; gap:16px; padding:16px; border-top:1px solid var(--border); background:#0b1220; }
  @media (max-width: 800px) { .summaries { grid-template-columns:1fr; } }
  .sum-box { background:var(--panel); border:1px solid var(--border); border-radius:10px; padding:12px; }
  .sum-box h3 { margin:0 0 8px; font-size:.95rem; }
  .sum-box ul { margin:0; padding-left:18px; font-size:.85rem; line-height:1.5; }
  .link-btn { background:none; border:none; color:var(--accent); padding:0; text-decoration:underline; cursor:pointer; font-size:inherit; text-align:left; }
  textarea { width:100%; background:#020617; color:var(--text); border:1px solid var(--border); border-radius:8px; padding:8px; font-family:inherit; font-size:.82rem; }
  a { color:var(--accent); }
</style>
</head>
<body>
<header>
  <div>
    <h1>__TITLE__</h1>
    <div style="font-size:.76rem;color:var(--muted)">Ahnentafel Tree (Root=1, Father=2n, Mother=2n+1) · Distinct Surname Colors · Living People Redacted to Name Only</div>
  </div>
  <div class="controls">
    <input id="search" type="search" placeholder="Search name or place..." aria-label="Search tree" />
    <button id="zoomOut" type="button">−</button>
    <button id="zoomReset" type="button">Overview</button>
    <button id="zoomIn" type="button">+</button>
    <button id="exportGed" type="button">Export GEDCOM</button>
    <button id="exportNotes" type="button">Export Family Notes</button>
  </div>
</header>
<div class="legend">
  <span><strong>Proof Levels:</strong></span>
  <span class="badge lvl-Document">Document (Original Record)</span>
  <span class="badge lvl-Published">Published (Index / Book / Tree)</span>
  <span class="badge lvl-Family">Family (Oral / Living)</span>
  <span class="badge lvl-Missing">Missing</span>
  <span>· Dashed border + <strong>?</strong> = unproven/probable parent link</span>
  <span>· Left bar & pill = canonical surname color</span>
</div>
<div class="layout">
  <main class="canvas-wrap"><div id="columns" class="columns"></div></main>
  <aside id="detail" aria-live="polite"><p style="color:var(--muted)">Select any person card (or use arrow keys) to inspect per-fact evidence, doubts, missing documents, and clickable relatives.</p></aside>
</div>
<section class="summaries">
  <div class="sum-box"><h3>Main Findings</h3><ul id="findingsList"></ul></div>
  <div class="sum-box"><h3>Next Documents To Get</h3><ul id="nextDocsList"></ul></div>
</section>
<script>
const TREE = __DATA_JSON__;
const GEDCOM_TEXT = __GEDCOM_JSON__;
const STORAGE_KEY = 'genealogy_family_notes_' + TREE.title;
let scale = 1;
let activeNum = null;
const byNum = new Map(TREE.people.map(p => [p.ahnentafel, p]));

function esc(s) {
  return String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
}
function loadNotes() {
  try { return JSON.parse(localStorage.getItem(STORAGE_KEY) || '{}'); } catch { return {}; }
}
function saveNote(num, text) {
  const notes = loadNotes();
  if (text.trim()) notes[num] = text.trim(); else delete notes[num];
  localStorage.setItem(STORAGE_KEY, JSON.stringify(notes));
}
function factLine(label, f) {
  if (!f || (!f.date && !f.place && f.level === 'Missing')) return `<div class="fact-box"><strong>${esc(label)}:</strong> <span class="badge lvl-Missing">Missing</span></div>`;
  const src = f.url ? `<a href="${esc(f.url)}" target="_blank" rel="noopener noreferrer">${esc(f.source || f.url)}</a>` : esc(f.source || 'No source recorded');
  const prec = f.precision && f.precision !== 'exact' ? ` (${esc(f.precision)})` : '';
  return `<div class="fact-box"><div><strong>${esc(label)}:</strong> ${esc(f.date || '—')}${prec} · ${esc(f.place || '—')} <span class="badge lvl-${esc(f.level)}">${esc(f.level)}</span></div><div style="margin-top:4px;color:var(--muted)">Source: ${src}</div></div>`;
}
function renderTree(filter = '') {
  const q = filter.trim().toLowerCase();
  const cols = document.getElementById('columns');
  cols.innerHTML = '';
  const maxGen = Math.max(1, ...TREE.people.map(p => p.generation));
  for (let g = 1; g <= maxGen; g++) {
    const col = document.createElement('div');
    col.className = 'gen-col';
    col.innerHTML = `<div class="gen-head">Gen ${g}</div>`;
    const members = TREE.people.filter(p => p.generation === g).sort((a, b) => a.ahnentafel - b.ahnentafel);
    for (const p of members) {
      const searchable = p.living ? p.name.toLowerCase() : [p.name, ...(p.alt_names || []), p.birth?.place, p.death?.place, p.occupation].join(' ').toLowerCase();
      const matched = !q || searchable.includes(q);
      const card = document.createElement('div');
      card.className = 'card' + (p.link_to_child_proven ? '' : ' unproven') + (matched ? '' : ' hidden') + (activeNum === p.ahnentafel ? ' active' : '');
      card.style.setProperty('--sname-color', p.surname_color);
      card.tabIndex = 0;
      const years = p.living ? 'Living (details hidden)' : `${p.birth?.date || '?'} – ${p.death?.date || '?'}`;
      const place = p.living ? '' : (p.birth?.place || p.death?.place || '');
      const qmark = p.link_to_child_proven ? '' : ' <span title="Unproven / probable link" style="color:#fbbf24">?</span>';
      card.innerHTML = `
        <div class="card-top"><div class="card-name">${esc(p.name)}${qmark}</div><span class="ahn-tag">#${p.ahnentafel}</span></div>
        <div class="card-meta">${esc(years)}${place ? ' · ' + esc(place) : ''}</div>
        <div style="display:flex;justify-content:space-between;align-items:center;margin-top:4px;">
          <span class="sname-pill">${esc(p.surname)}</span>
          <span class="badge lvl-${esc(p.highest_level)}">${esc(p.highest_level)}</span>
        </div>`;
      card.onclick = () => selectPerson(p.ahnentafel);
      card.onkeydown = e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); selectPerson(p.ahnentafel); } };
      col.appendChild(card);
    }
    cols.appendChild(col);
  }
}
function selectPerson(num) {
  const p = byNum.get(num);
  if (!p) return;
  activeNum = num;
  renderTree(document.getElementById('search').value);
  const d = document.getElementById('detail');
  const rels = [];
  if (num > 1 && byNum.has(Math.floor(num / 2))) rels.push(['Child', Math.floor(num / 2)]);
  if (byNum.has(2 * num)) rels.push(['Father', 2 * num]);
  if (byNum.has(2 * num + 1)) rels.push(['Mother', 2 * num + 1]);
  const spouseNum = num > 1 ? (num % 2 === 0 ? num + 1 : num - 1) : null;
  if (spouseNum && byNum.has(spouseNum)) rels.push(['Partner', spouseNum]);
  const relHtml = rels.map(([lbl, id]) => `<button type="button" onclick="selectPerson(${id})">${esc(lbl)}: ${esc(byNum.get(id).name)}</button>`).join('');

  if (p.living) {
    d.innerHTML = `<h2>${esc(p.name)} <span class="ahn-tag">#${p.ahnentafel}</span></h2>
      <p style="color:var(--muted);font-size:.86rem">Living (or death status unconfirmed). By privacy rule, no dates, places, IDs, or personal notes are displayed or exported.</p>
      <div class="rel-btns">${relHtml}</div>`;
    return;
  }
  const notes = loadNotes();
  const extraSrc = (p.sources || []).map(s => `<li><span class="badge lvl-${esc(s.level)}">${esc(s.level)}</span> ${s.url ? `<a href="${esc(s.url)}" target="_blank" rel="noopener noreferrer">${esc(s.label)}</a>` : esc(s.label)}</li>`).join('');
  d.innerHTML = `
    <h2>${esc(p.name)} <span class="ahn-tag">#${p.ahnentafel} · Gen ${p.generation}</span></h2>
    <div style="margin-bottom:8px;"><span class="sname-pill" style="--sname-color:${esc(p.surname_color)}">${esc(p.surname)}</span> ${p.link_to_child_proven ? '<span class="badge lvl-Document">Proven Parent Link</span>' : '<span class="badge lvl-Family">? Probable / Unproven Link</span>'}</div>
    ${p.alt_names?.length ? `<div style="font-size:.8rem;color:var(--muted);margin-bottom:6px">Also spelled: ${esc(p.alt_names.join(', '))}</div>` : ''}
    <div class="rel-btns">${relHtml}</div>
    ${factLine('Birth', p.birth)}
    ${factLine('Marriage', p.marriage)}
    ${factLine('Death', p.death)}
    ${p.occupation ? `<div class="fact-box"><strong>Occupation:</strong> ${esc(p.occupation)}</div>` : ''}
    ${p.story ? `<div class="fact-box"><strong>Story:</strong> ${esc(p.story)}</div>` : ''}
    ${p.siblings?.length ? `<div class="fact-box"><strong>Siblings:</strong> ${esc(p.siblings.join('; '))}</div>` : ''}
    ${p.doubts ? `<div class="fact-box" style="border-color:#d97706"><strong>Doubts / Conflicts:</strong> ${esc(p.doubts)}</div>` : ''}
    ${p.missing_document ? `<div class="fact-box" style="border-color:#38bdf8"><strong>Missing Document Needed:</strong> ${esc(p.missing_document)}</div>` : ''}
    ${extraSrc ? `<div class="fact-box"><strong>Additional Sources:</strong><ul style="margin:6px 0 0;padding-left:18px">${extraSrc}</ul></div>` : ''}
    <div class="fact-box"><strong>Family Corrections / Notes (Stored Locally, Separate From Researched Data):</strong>
      <textarea id="famNote" rows="3" placeholder="Add a family memory or correction for this deceased ancestor...">${esc(notes[num] || '')}</textarea>
      <button type="button" style="margin-top:6px" onclick="saveNote(${num}, document.getElementById('famNote').value)">Save Local Note</button>
    </div>`;
}
function renderSummaries() {
  const fList = document.getElementById('findingsList');
  const nList = document.getElementById('nextDocsList');
  const maxGen = Math.max(1, ...TREE.people.map(p => p.generation));
  const docBacked = TREE.people.filter(p => !p.living && p.highest_level === 'Document');
  fList.innerHTML = `<li>Total people: <strong>${TREE.people.length}</strong> across <strong>${maxGen}</strong> generations (${docBacked.length} backed by primary original documents).</li>`
    + docBacked.slice(0, 8).map(p => `<li><button class="link-btn" onclick="selectPerson(${p.ahnentafel})">${esc(p.name)} (#${p.ahnentafel})</button> — ${esc(p.birth?.date || '?')} ${esc(p.birth?.place || '')}</li>`).join('');
  const needDocs = TREE.people.filter(p => !p.living && p.missing_document);
  nList.innerHTML = needDocs.length
    ? needDocs.map(p => `<li><button class="link-btn" onclick="selectPerson(${p.ahnentafel})">${esc(p.name)} (#${p.ahnentafel})</button>: ${esc(p.missing_document)}</li>`).join('')
    : '<li>No open missing-document prompts recorded yet.</li>';
}
document.getElementById('search').addEventListener('input', e => renderTree(e.target.value));
document.getElementById('zoomIn').onclick = () => { scale = Math.min(1.4, scale + 0.12); document.getElementById('columns').style.transform = `scale(${scale})`; };
document.getElementById('zoomOut').onclick = () => { scale = Math.max(0.55, scale - 0.12); document.getElementById('columns').style.transform = `scale(${scale})`; };
document.getElementById('zoomReset').onclick = () => { scale = 1; document.getElementById('columns').style.transform = 'scale(1)'; };
document.getElementById('exportGed').onclick = () => {
  const blob = new Blob([GEDCOM_TEXT], {type: 'text/plain;charset=utf-8'});
  const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = 'family_tree.ged'; a.click();
};
document.getElementById('exportNotes').onclick = () => {
  const blob = new Blob([JSON.stringify(loadNotes(), null, 2)], {type: 'application/json'});
  const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = 'family_corrections.json'; a.click();
};
renderTree();
renderSummaries();
if (byNum.has(1)) selectPerson(1);
</script>
</body>
</html>
"""


def cmd_build_html(args):
    raw = json.load(open(args.input, encoding='utf-8'))
    people_raw = raw.get('people') if isinstance(raw, dict) else raw
    title = args.title or (raw.get('title', 'Interactive Family Tree') if isinstance(raw, dict) else 'Interactive Family Tree')
    clean = [sanitize_person_for_output(p) for p in people_raw]
    payload = {'title': title, 'people': clean}
    ged_text = build_gedcom_text(clean, title)

    # Escape </script> safely inside embedded JSON strings
    data_json = json.dumps(payload, ensure_ascii=False).replace('</', '<\\/')
    ged_json = json.dumps(ged_text, ensure_ascii=False).replace('</', '<\\/')
    rendered = (
        HTML_TEMPLATE.replace('__TITLE__', html.escape(title))
        .replace('__DATA_JSON__', data_json)
        .replace('__GEDCOM_JSON__', ged_json)
    )
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, 'w', encoding='utf-8') as f:
        f.write(rendered)
    print(f'Wrote self-contained interactive HTML tree to {args.output} ({len(clean)} people; living redacted)')
    return None


EVENT_TYPES = {
    'migration': {'label': 'Migration & Settlement', 'color': '#38bdf8'},
    'refuge': {'label': 'Refuge & Reception', 'color': '#22c55e'},
    'persecution': {'label': 'Persecution & Expulsion', 'color': '#ef4444'},
    'war': {'label': 'War & Rebellion', 'color': '#f97316'},
    'community': {'label': 'Community & Institutions', 'color': '#14b8a6'},
    'sovereignty_shift': {'label': 'Rule & Border Shift', 'color': '#eab308'},
}


DEMO_MIGRATION_DATA = {
    'title': 'Sample Multi-Century Ancestral Migration & Diaspora Atlas (Synthetic Demo)',
    'places': [
        {
            'id': 'p1', 'name': 'Ayrshire Parish, Scotland', 'lat': 55.46, 'lon': -4.63,
            'year_start': 1620, 'year_end': 1710, 'count': 6, 'surname': 'Cuthbertson',
            'level': 'Published', 'precision': 'region', 'event_type': 'community',
            'source': 'Synthetic Demo — Lowland parish cluster', 'url': '',
        },
        {
            'id': 'p2', 'name': 'Enniskillen, Co. Fermanagh, Ireland', 'lat': 54.34, 'lon': -7.63,
            'year_start': 1690, 'year_end': 1850, 'count': 12, 'surname': 'Cuthbertson',
            'level': 'Document', 'precision': 'city', 'event_type': 'migration',
            'source': 'Synthetic Demo — Ulster Plantation & Registry of Deeds', 'url': '',
        },
        {
            'id': 'p3', 'name': 'Nocara, Cosenza, Calabria, Italy', 'lat': 40.10, 'lon': 16.48,
            'year_start': 1840, 'year_end': 1903, 'count': 8, 'surname': 'Di Leo',
            'level': 'Document', 'precision': 'city', 'event_type': 'community',
            'source': 'Synthetic Demo — Stato Civile Cosenza', 'url': '',
        },
        {
            'id': 'p4', 'name': 'Eboli, Salerno, Campania, Italy', 'lat': 40.62, 'lon': 15.06,
            'year_start': 1860, 'year_end': 1906, 'count': 7, 'surname': 'Napoletano',
            'level': 'Document', 'precision': 'city', 'event_type': 'community',
            'source': 'Synthetic Demo — Stato Civile Salerno', 'url': '',
        },
        {
            'id': 'p5', 'name': 'Galicia / Lviv Borderlands', 'lat': 49.84, 'lon': 24.03,
            'year_start': 1820, 'year_end': 1941, 'count': 14, 'surname': 'Goldstein',
            'level': 'Document', 'precision': 'estimated_border', 'event_type': 'sovereignty_shift',
            'source': 'Synthetic Demo — Austrian Galicia -> Poland -> USSR shift', 'url': '',
        },
        {
            'id': 'p6', 'name': 'Philadelphia, Pennsylvania, USA', 'lat': 39.95, 'lon': -75.16,
            'year_start': 1848, 'year_end': 1965, 'count': 24, 'surname': 'Cuthbertson',
            'level': 'Document', 'precision': 'city', 'event_type': 'refuge',
            'source': 'Synthetic Demo — NARA manifests & US Censuses', 'url': '',
        },
        {
            'id': 'p7', 'name': 'New York Harbor / Ellis Island, USA', 'lat': 40.70, 'lon': -74.04,
            'year_start': 1903, 'year_end': 1950, 'count': 15, 'surname': 'Di Leo',
            'level': 'Document', 'precision': 'city', 'event_type': 'migration',
            'source': 'Synthetic Demo — Port of New York passenger lists', 'url': '',
        },
    ],
    'migrations': [
        {
            'from_id': 'p1', 'to_id': 'p2', 'year': 1690, 'event_type': 'migration',
            'surname': 'Cuthbertson', 'label': 'Lowland Scotland -> Ulster (1690)',
            'level': 'Published', 'uncertain': True, 'source': 'Synthetic Demo',
        },
        {
            'from_id': 'p2', 'to_id': 'p6', 'year': 1848, 'event_type': 'refuge',
            'surname': 'Cuthbertson', 'label': 'Famine-era Ulster -> Philadelphia (1848)',
            'level': 'Document', 'uncertain': False, 'source': 'Synthetic Demo',
        },
        {
            'from_id': 'p3', 'to_id': 'p7', 'year': 1903, 'event_type': 'migration',
            'surname': 'Di Leo', 'label': 'Nocara -> New York / Philadelphia (1903)',
            'level': 'Document', 'uncertain': False, 'source': 'Synthetic Demo',
        },
        {
            'from_id': 'p4', 'to_id': 'p6', 'year': 1906, 'event_type': 'migration',
            'surname': 'Napoletano', 'label': 'Eboli -> Pennsylvania (1906)',
            'level': 'Document', 'uncertain': False, 'source': 'Synthetic Demo',
        },
        {
            'from_id': 'p5', 'to_id': 'p7', 'year': 1939, 'event_type': 'persecution',
            'surname': 'Goldstein', 'label': 'Forced displacement / escape from Europe (1939)',
            'level': 'Document', 'uncertain': False, 'source': 'Synthetic Demo',
        },
    ],
}


MIGRATION_MAP_TEMPLATE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<style>
  :root {
    --bg: #0b1120; --panel: #111827; --card: #172033; --border: #25324a;
    --text: #f1f5f9; --muted: #94a3b8; --gold: #f5c542;
  }
  * { box-sizing: border-box; }
  body { margin: 0; font-family: system-ui, -apple-system, sans-serif; background: var(--bg); color: var(--text); display: flex; flex-direction: column; height: 100vh; overflow: hidden; }
  header { padding: 10px 16px; background: var(--panel); border-bottom: 1px solid var(--border); display: flex; flex-wrap: wrap; gap: 10px; align-items: center; justify-content: space-between; }
  header h1 { margin: 0; font-size: 1.02rem; }
  .controls { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
  button, select { background: var(--card); color: var(--text); border: 1px solid var(--border); border-radius: 7px; padding: 6px 10px; font-size: 0.82rem; cursor: pointer; }
  button:hover { border-color: #64748b; }
  button.primary { background: #1d4ed8; border-color: #3b82f6; }
  .layout { display: grid; grid-template-columns: 1fr 310px; flex: 1; min-height: 0; }
  .stage { position: relative; background: radial-gradient(circle at 50% 45%, #111c33 0%, #070b14 100%); display: flex; flex-direction: column; min-height: 0; }
  #mapSvg { width: 100%; height: 100%; display: block; flex: 1; }
  .scrubber { padding: 8px 14px; background: rgba(17,24,39,0.92); border-top: 1px solid var(--border); display: flex; align-items: center; gap: 10px; }
  .scrubber input[type=range] { flex: 1; accent-color: var(--gold); }
  .legend-bar { padding: 7px 14px; background: #090e1a; border-top: 1px solid var(--border); display: flex; flex-wrap: wrap; gap: 12px; font-size: 0.72rem; color: var(--muted); align-items: center; }
  .leg-item { display: inline-flex; align-items: center; gap: 5px; }
  .leg-swatch { width: 10px; height: 10px; border-radius: 50%; display: inline-block; }
  .leg-ring { width: 11px; height: 11px; border-radius: 50%; border: 1.5px dashed var(--gold); display: inline-block; }
  aside { background: var(--panel); border-left: 1px solid var(--border); padding: 14px; overflow-y: auto; display: flex; flex-direction: column; gap: 12px; }
  .year-hero { font-size: 2.5rem; font-weight: 800; letter-spacing: -0.03em; line-height: 1; color: var(--gold); }
  .stat-sub { font-size: 0.82rem; color: var(--muted); margin-top: 4px; }
  .panel-box { background: var(--card); border: 1px solid var(--border); border-radius: 9px; padding: 10px; font-size: 0.8rem; }
  .panel-box h3 { margin: 0 0 6px; font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.05em; color: var(--muted); }
  .ticker { list-style: none; padding: 0; margin: 0; display: grid; grid-template-columns: 1fr; gap: 4px; max-height: 210px; overflow-y: auto; }
  .ticker li { padding: 4px 6px; border-radius: 5px; background: rgba(255,255,255,0.03); cursor: pointer; display: flex; justify-content: space-between; gap: 6px; }
  .ticker li:hover { background: rgba(56,189,248,0.12); }
  .badge { font-size: 0.68rem; padding: 1px 6px; border-radius: 999px; font-weight: 600; }
  .lvl-Document { background: #14532d; color: #86efac; }
  .lvl-Published { background: #1e3a8a; color: #93c5fd; }
  .lvl-Family { background: #78350f; color: #fde68a; }
  .lvl-Missing { background: #450a0a; color: #fca5a5; }
  .privacy-note { font-size: 0.7rem; color: #64748b; }
  @media (max-width: 900px) { .layout { grid-template-columns: 1fr; } aside { max-height: 40vh; border-left: 0; border-top: 1px solid var(--border); } }
</style>
</head>
<body>
<header>
  <h1>__TITLE__</h1>
  <div class="controls">
    <button id="playBtn" class="primary" type="button">Play</button>
    <button id="stepBack" type="button">-10y</button>
    <button id="stepFwd" type="button">+10y</button>
    <select id="speedSel" aria-label="Playback speed">
      <option value="1">1x</option><option value="2" selected>2x</option><option value="5">5x</option>
    </select>
    <select id="colorMode" aria-label="Color mode">
      <option value="event">Color by Event Type</option>
      <option value="surname">Color by Surname</option>
    </select>
    <label style="font-size:0.78rem;color:var(--muted);display:flex;align-items:center;gap:4px;">
      <input type="checkbox" id="clusterToggle" checked> Merge nearby places
    </label>
  </div>
</header>
<div class="layout">
  <div class="stage">
    <svg id="mapSvg" viewBox="0 0 1000 500" preserveAspectRatio="xMidYMid meet" role="img" aria-label="Animated historical migration map">
      <defs>
        <filter id="glow"><feGaussianBlur stdDeviation="2.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
      </defs>
      <g id="graticule" stroke="#1e293b" stroke-width="0.6" opacity="0.5"></g>
      <g id="landmasses" fill="#1e293b" stroke="#334155" stroke-width="0.8">
        <!-- Lightweight offline world continent silhouettes (equirectangular 1000x500) -->
        <path d="M90,75 L155,60 L235,68 L290,95 L280,145 L245,175 L220,210 L195,215 L175,180 L145,160 L110,120 Z"/>
        <path d="M235,230 L285,235 L335,280 L315,355 L285,415 L260,410 L255,335 L235,275 Z"/>
        <path d="M455,62 L530,52 L575,72 L565,120 L525,135 L485,138 L462,118 Z"/>
        <path d="M460,152 L535,148 L595,180 L610,245 L580,335 L540,365 L515,310 L495,245 L455,205 Z"/>
        <path d="M565,65 L695,55 L825,75 L865,125 L830,185 L765,220 L705,215 L655,190 L595,160 L565,125 Z"/>
        <path d="M785,295 L865,295 L885,345 L845,380 L785,355 Z"/>
      </g>
      <g id="arcsLayer"></g>
      <g id="nodesLayer"></g>
    </svg>
    <div class="scrubber">
      <span id="minYrLbl" style="font-size:0.78rem;color:var(--muted)"></span>
      <input id="yearSlider" type="range" step="1">
      <span id="maxYrLbl" style="font-size:0.78rem;color:var(--muted)"></span>
    </div>
    <div class="legend-bar">
      <span class="leg-item"><span class="leg-swatch" style="background:#38bdf8"></span>Migration</span>
      <span class="leg-item"><span class="leg-swatch" style="background:#22c55e"></span>Refuge</span>
      <span class="leg-item"><span class="leg-swatch" style="background:#ef4444"></span>Persecution/Expulsion</span>
      <span class="leg-item"><span class="leg-swatch" style="background:#f97316"></span>War/Rebellion</span>
      <span class="leg-item"><span class="leg-swatch" style="background:#14b8a6"></span>Community</span>
      <span class="leg-item"><span class="leg-swatch" style="background:#eab308"></span>Border Shift</span>
      <span class="leg-item"><span class="leg-ring"></span>Region only</span>
      <span class="leg-item"><span style="color:#f5c542">✦</span>Low certainty (Tier C/D)</span>
      <span class="leg-item"><span style="border-bottom:1.5px dotted #eab308;width:12px;display:inline-block"></span>Estimated border</span>
    </div>
  </div>
  <aside>
    <div>
      <div class="year-hero" id="yearDisplay">—</div>
      <div class="stat-sub" id="summaryStat">—</div>
    </div>
    <div class="panel-box">
      <h3>Places Active / Added By Year</h3>
      <ul class="ticker" id="tickerList"></ul>
    </div>
    <div class="panel-box" id="inspector">
      <h3>Selected Place / Arc</h3>
      <div style="color:var(--muted)">Click any circle, ring, or migration arc on the map to inspect GPS tier, source citation, and uncertainty flags.</div>
    </div>
    <div class="privacy-note">Living people & unknown-death individuals are strictly excluded from all coordinates, events, and embedded JSON.</div>
  </aside>
</div>
<script>
const ATLAS = __ATLAS_JSON__;
const EVENT_COLORS = {
  migration: '#38bdf8', refuge: '#22c55e', persecution: '#ef4444',
  war: '#f97316', community: '#14b8a6', sovereignty_shift: '#eab308'
};
function esc(s) {
  return String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
}
function proj(lat, lon) {
  return { x: ((lon + 180) / 360) * 1000, y: ((90 - lat) / 180) * 500 };
}
// Draw subtle lat/lon grid
(function drawGrid(){
  const g = document.getElementById('graticule');
  let html = '';
  for (let lon = -150; lon <= 150; lon += 30) {
    const x = ((lon + 180) / 360) * 1000;
    html += `<line x1="${x}" y1="0" x2="${x}" y2="500"/>`;
  }
  for (let lat = -60; lat <= 60; lat += 30) {
    const y = ((90 - lat) / 180) * 500;
    html += `<line x1="0" y1="${y}" x2="1000" y2="${y}"/>`;
  }
  g.innerHTML = html;
})();

const years = [];
for (const p of ATLAS.places) { if (p.year_start) years.push(p.year_start); if (p.year_end) years.push(p.year_end); }
for (const m of ATLAS.migrations) { if (m.year) years.push(m.year); }
const minYear = years.length ? Math.min(...years) : 1700;
const maxYear = years.length ? Math.max(...years) : 1960;
const slider = document.getElementById('yearSlider');
slider.min = minYear; slider.max = maxYear; slider.value = maxYear;
document.getElementById('minYrLbl').textContent = minYear;
document.getElementById('maxYrLbl').textContent = maxYear;

let currentYear = maxYear;
let timer = null;

function clusterPlaces(active, enableCluster) {
  if (!enableCluster) return active.map(p => ({ ...proj(p.lat, p.lon), count: p.count || 1, members: [p], primary: p }));
  const clusters = [];
  const THRESH = 24;
  for (const p of active) {
    const pt = proj(p.lat, p.lon);
    let hit = null;
    for (const c of clusters) {
      if (Math.hypot(c.x - pt.x, c.y - pt.y) <= THRESH) { hit = c; break; }
    }
    if (hit) {
      const w = (p.count || 1);
      hit.x = (hit.x * hit.count + pt.x * w) / (hit.count + w);
      hit.y = (hit.y * hit.count + pt.y * w) / (hit.count + w);
      hit.count += w;
      hit.members.push(p);
    } else {
      clusters.push({ x: pt.x, y: pt.y, count: p.count || 1, members: [p], primary: p });
    }
  }
  return clusters;
}

function inspectItem(title, metaHtml) {
  document.getElementById('inspector').innerHTML = `<h3>${esc(title)}</h3><div>${metaHtml}</div>`;
}

function renderYear(yr) {
  currentYear = yr;
  slider.value = yr;
  document.getElementById('yearDisplay').textContent = yr;
  const colorMode = document.getElementById('colorMode').value;
  const doCluster = document.getElementById('clusterToggle').checked;
  const activePlaces = ATLAS.places.filter(p => (p.year_start ?? minYear) <= yr && (p.year_end == null || p.year_end >= yr - 5));
  const seenPlaces = ATLAS.places.filter(p => (p.year_start ?? minYear) <= yr);
  const totalCount = activePlaces.reduce((a, p) => a + (p.count || 1), 0);
  document.getElementById('summaryStat').textContent = `${activePlaces.length} active place(s) · ${totalCount} attested record(s) · ${seenPlaces.length}/${ATLAS.places.length} entered`;

  // Render arcs active up to yr
  const byId = new Map(ATLAS.places.map(p => [p.id, p]));
  const arcsLayer = document.getElementById('arcsLayer');
  arcsLayer.innerHTML = '';
  for (const m of ATLAS.migrations) {
    if ((m.year ?? minYear) > yr) continue;
    const a = byId.get(m.from_id), b = byId.get(m.to_id);
    if (!a || !b) continue;
    const p1 = proj(a.lat, a.lon), p2 = proj(b.lat, b.lon);
    const mx = (p1.x + p2.x) / 2, my = (p1.y + p2.y) / 2 - Math.min(90, Math.hypot(p2.x - p1.x, p2.y - p1.y) * 0.25);
    const col = colorMode === 'surname' ? (m.surname_color || '#38bdf8') : (EVENT_COLORS[m.event_type] || '#38bdf8');
    const age = yr - (m.year ?? minYear);
    const opacity = age <= 15 ? 0.95 : 0.35;
    const path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
    path.setAttribute('d', `M ${p1.x.toFixed(1)} ${p1.y.toFixed(1)} Q ${mx.toFixed(1)} ${my.toFixed(1)} ${p2.x.toFixed(1)} ${p2.y.toFixed(1)}`);
    path.setAttribute('fill', 'none');
    path.setAttribute('stroke', col);
    path.setAttribute('stroke-width', age <= 10 ? '2.4' : '1.4');
    path.setAttribute('opacity', String(opacity));
    if (m.uncertain) path.setAttribute('stroke-dasharray', '5 4');
    path.style.cursor = 'pointer';
    path.onclick = () => inspectItem(m.label || 'Migration Arc', `
      <div><strong>Year:</strong> ${esc(m.year)} · <strong>Type:</strong> ${esc(m.event_type)}</div>
      <div><strong>Surname:</strong> ${esc(m.surname || '—')}</div>
      <div><strong>Evidence:</strong> <span class="badge lvl-${esc(m.level)}">${esc(m.level)}</span> ${m.uncertain ? ' · ✦ Uncertain route' : ''}</div>
      <div style="margin-top:4px;color:var(--muted)">Source: ${esc(m.source || '—')}</div>`);
    arcsLayer.appendChild(path);
  }

  // Render clustered proportional rings
  const nodesLayer = document.getElementById('nodesLayer');
  nodesLayer.innerHTML = '';
  const clusters = clusterPlaces(activePlaces, doCluster);
  for (const c of clusters) {
    const p = c.primary;
    const r = Math.min(28, 4.5 + Math.sqrt(c.count) * 3.1);
    const col = colorMode === 'surname' ? (p.surname_color || '#f5c542') : (EVENT_COLORS[p.event_type] || '#f5c542');
    const g = document.createElementNS('http://www.w3.org/2000/svg', 'g');
    g.style.cursor = 'pointer';
    const circ = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
    circ.setAttribute('cx', c.x.toFixed(1)); circ.setAttribute('cy', c.y.toFixed(1)); circ.setAttribute('r', r.toFixed(1));
    const isRegion = p.precision === 'region';
    const isEstBorder = p.precision === 'estimated_border';
    const isLowCert = p.level === 'Family' || p.level === 'Missing' || p.uncertain;
    circ.setAttribute('fill', isRegion ? 'none' : col);
    circ.setAttribute('fill-opacity', isRegion ? '0' : '0.78');
    circ.setAttribute('stroke', isEstBorder ? '#eab308' : col);
    circ.setAttribute('stroke-width', isRegion || isEstBorder ? '1.8' : '1.1');
    if (isRegion) circ.setAttribute('stroke-dasharray', '4 3');
    if (isEstBorder) circ.setAttribute('stroke-dasharray', '2 2');
    circ.setAttribute('filter', 'url(#glow)');
    g.appendChild(circ);
    if (isLowCert) {
      const star = document.createElementNS('http://www.w3.org/2000/svg', 'text');
      star.setAttribute('x', (c.x + r + 2).toFixed(1)); star.setAttribute('y', (c.y - 2).toFixed(1));
      star.setAttribute('fill', '#f5c542'); star.setAttribute('font-size', '10');
      star.textContent = '✦';
      g.appendChild(star);
    }
    g.onclick = () => {
      const rows = c.members.map(m => `<div style="margin-bottom:6px;padding-bottom:6px;border-bottom:1px solid var(--border)">
        <strong>${esc(m.name)}</strong> (${esc(m.year_start || '?')}–${esc(m.year_end || '…')})<br>
        Surname: ${esc(m.surname || '—')} · Precision: ${esc(m.precision || 'city')} · <span class="badge lvl-${esc(m.level)}">${esc(m.level)}</span><br>
        <span style="color:var(--muted)">Source: ${m.url ? `<a href="${esc(m.url)}" target="_blank" rel="noopener noreferrer" style="color:#7dd3fc">${esc(m.source || m.url)}</a>` : esc(m.source || '—')}</span>
      </div>`).join('');
      inspectItem(c.members.length > 1 ? `Cluster (${c.members.length} places)` : p.name, rows);
    };
    nodesLayer.appendChild(g);
  }

  // Rolling ticker of most recently added places
  const ticker = document.getElementById('tickerList');
  const sortedSeen = [...seenPlaces].sort((a, b) => (b.year_start ?? 0) - (a.year_start ?? 0));
  ticker.innerHTML = sortedSeen.slice(0, 18).map(p =>
    `<li data-id="${esc(p.id)}"><span>${esc(p.name)}</span><span style="color:var(--gold)">${esc(p.year_start ?? '?')}</span></li>`
  ).join('');
  ticker.querySelectorAll('li').forEach(li => {
    li.onclick = () => {
      const p = byId.get(li.dataset.id);
      if (p) inspectItem(p.name, `<div>${esc(p.year_start || '?')}–${esc(p.year_end || '…')} · ${esc(p.surname || '—')} · <span class="badge lvl-${esc(p.level)}">${esc(p.level)}</span></div><div style="margin-top:4px;color:var(--muted)">Source: ${esc(p.source || '—')}</div>`);
    };
  });
}

function stopPlay() { if (timer) { clearInterval(timer); timer = null; } document.getElementById('playBtn').textContent = 'Play'; }
document.getElementById('playBtn').onclick = () => {
  if (timer) { stopPlay(); return; }
  if (currentYear >= maxYear) currentYear = minYear;
  document.getElementById('playBtn').textContent = 'Pause';
  const step = () => {
    const spd = Number(document.getElementById('speedSel').value || 2);
    const next = currentYear + spd;
    if (next >= maxYear) { renderYear(maxYear); stopPlay(); } else { renderYear(next); }
  };
  timer = setInterval(step, 120);
};
document.getElementById('stepBack').onclick = () => { stopPlay(); renderYear(Math.max(minYear, currentYear - 10)); };
document.getElementById('stepFwd').onclick = () => { stopPlay(); renderYear(Math.min(maxYear, currentYear + 10)); };
slider.oninput = e => { stopPlay(); renderYear(Number(e.target.value)); };
document.getElementById('colorMode').onchange = () => renderYear(currentYear);
document.getElementById('clusterToggle').onchange = () => renderYear(currentYear);
renderYear(maxYear);
</script>
</body>
</html>
"""


def _extract_atlas_payload(raw: dict) -> dict:
    """Build living-redacted spatio-temporal places & migrations payload from either explicit atlas JSON or tree.json."""
    title = raw.get('title', 'Ancestral Spatio-Temporal Migration Atlas')
    places = []
    migrations = []

    if isinstance(raw.get('places'), list):
        for i, pl in enumerate(raw['places']):
            if pl.get('living') is True:
                continue
            lat, lon = pl.get('lat'), pl.get('lon')
            if lat is None or lon is None:
                continue
            sname = str(pl.get('surname') or 'Unknown')
            places.append({
                'id': str(pl.get('id') or f'p{i+1}'),
                'name': str(pl.get('name') or 'Unknown place'),
                'lat': float(lat),
                'lon': float(lon),
                'year_start': pl.get('year_start'),
                'year_end': pl.get('year_end'),
                'count': max(1, int(pl.get('count') or 1)),
                'surname': sname,
                'surname_color': surname_color(sname),
                'level': pl.get('level') if pl.get('level') in VALID_LEVELS else 'Published',
                'precision': pl.get('precision') if pl.get('precision') in {'city', 'region', 'estimated_border'} else 'city',
                'event_type': pl.get('event_type') if pl.get('event_type') in EVENT_TYPES else 'community',
                'uncertain': bool(pl.get('uncertain', False)),
                'source': str(pl.get('source') or ''),
                'url': safe_url(pl.get('url')),
            })
        for m in raw.get('migrations') or []:
            sname = str(m.get('surname') or 'Unknown')
            migrations.append({
                'from_id': str(m.get('from_id') or ''),
                'to_id': str(m.get('to_id') or ''),
                'year': m.get('year'),
                'event_type': m.get('event_type') if m.get('event_type') in EVENT_TYPES else 'migration',
                'surname': sname,
                'surname_color': surname_color(sname),
                'label': str(m.get('label') or ''),
                'level': m.get('level') if m.get('level') in VALID_LEVELS else 'Published',
                'uncertain': bool(m.get('uncertain', False)),
                'source': str(m.get('source') or ''),
            })
    elif isinstance(raw.get('people'), list):
        # Derive places & parent->child migration arcs automatically from geocoded deceased people in tree.json
        by_num = {}
        for p in raw['people']:
            if is_living_or_unknown(p):
                continue
            clean = sanitize_person_for_output(p)
            by_num[clean['ahnentafel']] = clean
            b = p.get('birth') or {}
            d = p.get('death') or {}
            sname = clean['surname']
            if b.get('lat') is not None and b.get('lon') is not None:
                pid = f"b_{clean['ahnentafel']}"
                by_yr = parse_year(b.get('date'))
                dy_yr = parse_year(d.get('date'))
                places.append({
                    'id': pid,
                    'name': f"{b.get('place') or clean['name']} ({clean['name']})",
                    'lat': float(b['lat']),
                    'lon': float(b['lon']),
                    'year_start': by_yr,
                    'year_end': dy_yr,
                    'count': 1,
                    'surname': sname,
                    'surname_color': surname_color(sname),
                    'level': b.get('level') if b.get('level') in VALID_LEVELS else 'Published',
                    'precision': b.get('place_precision', 'city'),
                    'event_type': b.get('event_type', 'community'),
                    'uncertain': not clean['link_to_child_proven'],
                    'source': str(b.get('source') or ''),
                    'url': safe_url(b.get('url')),
                })
                if d.get('lat') is not None and d.get('lon') is not None and (d['lat'] != b['lat'] or d['lon'] != b['lon']):
                    did = f"d_{clean['ahnentafel']}"
                    places.append({
                        'id': did,
                        'name': f"{d.get('place') or clean['name']} ({clean['name']})",
                        'lat': float(d['lat']),
                        'lon': float(d['lon']),
                        'year_start': dy_yr or by_yr,
                        'year_end': dy_yr,
                        'count': 1,
                        'surname': sname,
                        'surname_color': surname_color(sname),
                        'level': d.get('level') if d.get('level') in VALID_LEVELS else 'Published',
                        'precision': d.get('place_precision', 'city'),
                        'event_type': d.get('event_type', 'migration'),
                        'uncertain': not clean['link_to_child_proven'],
                        'source': str(d.get('source') or ''),
                        'url': safe_url(d.get('url')),
                    })
                    migrations.append({
                        'from_id': pid,
                        'to_id': did,
                        'year': dy_yr or by_yr,
                        'event_type': d.get('event_type', 'migration'),
                        'surname': sname,
                        'surname_color': surname_color(sname),
                        'label': f"{clean['name']}: {b.get('place') or '?'} -> {d.get('place') or '?'}",
                        'level': d.get('level') if d.get('level') in VALID_LEVELS else 'Published',
                        'uncertain': not clean['link_to_child_proven'],
                        'source': str(d.get('source') or b.get('source') or ''),
                    })

    return {'title': title, 'places': places, 'migrations': migrations}


def cmd_build_migration_map(args):
    if args.demo:
        raw = DEMO_MIGRATION_DATA
    else:
        raw = json.load(open(args.input, encoding='utf-8'))
    payload = _extract_atlas_payload(raw)
    title = args.title or payload['title']
    payload['title'] = title
    atlas_json = json.dumps(payload, ensure_ascii=False).replace('</', '<\\/')
    rendered = MIGRATION_MAP_TEMPLATE.replace('__TITLE__', html.escape(title)).replace('__ATLAS_JSON__', atlas_json)
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, 'w', encoding='utf-8') as f:
        f.write(rendered)
    print(
        f"Wrote animated spatio-temporal migration map to {args.output} "
        f"({len(payload['places'])} places, {len(payload['migrations'])} arcs; living redacted)"
    )
    return None


def cmd_audit_bottlenecks(args):
    """Find load-bearing parent->child links where one unproven link props up an entire ancestral subtree."""
    raw = json.load(open(args.input, encoding='utf-8'))
    people_raw = raw.get('people') if isinstance(raw, dict) else raw
    by_num = {}
    for p in people_raw:
        n = int(p['ahnentafel'])
        by_num[n] = sanitize_person_for_output(p)

    # Recursively count upstream ancestors depending on slot n (including n itself)
    memo: dict[int, int] = {}

    def subtree_size(n: int) -> int:
        if n in memo:
            return memo[n]
        if n not in by_num:
            return 0
        cnt = 1 + subtree_size(2 * n) + subtree_size(2 * n + 1)
        memo[n] = cnt
        return cnt

    bottlenecks = []
    for n, p in sorted(by_num.items()):
        if n == 1:
            continue
        dep_count = subtree_size(n)
        proven = bool(p.get('link_to_child_proven', False))
        level = p.get('highest_level', 'Missing')
        needs_proof = (not proven) or (level != 'Document')
        if needs_proof and (dep_count >= args.min_dependents):
            child = by_num.get(n // 2)
            bottlenecks.append({
                'ahnentafel': n,
                'generation': p['generation'],
                'ancestor_name': p['name'],
                'child_ahnentafel': n // 2,
                'child_name': child['name'] if child else f'#{n // 2}',
                'dependent_ancestors_count': dep_count,
                'link_to_child_proven': proven,
                'highest_level': level,
                'missing_document': p.get('missing_document', ''),
                'priority_reason': (
                    f"Gen {p['generation']} load-bearing link supports {dep_count} ancestor(s) "
                    f"but lacks primary Document proof (proven={proven}, level={level})."
                ),
            })

    bottlenecks.sort(key=lambda x: (x['generation'], -x['dependent_ancestors_count'], x['ahnentafel']))
    return {
        'tool': 'audit-bottlenecks',
        'status': 'DETERMINISTIC_VERIFIED',
        'total_people': len(by_num),
        'bottleneck_count': len(bottlenecks),
        'bottlenecks': bottlenecks[:max(1, args.limit)],
        'rule': (
            'Verify low-generation load-bearing links BEFORE chasing deeper generations: '
            'if an unproven Gen 3-4 parent link is wrong, every ancestor in its upstream subtree collapses.'
        ),
    }


def cmd_verify_privacy(args):
    """Hard post-export privacy gate verifying exported GEDCOM/HTML leaks zero living-person PII or names."""
    import sys

    exported_text = open(args.exported, encoding='utf-8', errors='replace').read()
    leaks = []

    # 1. Check against source tree.json living/unknown-death people if supplied
    living_checked = 0
    if args.source_tree:
        raw = json.load(open(args.source_tree, encoding='utf-8'))
        people_raw = raw.get('people') if isinstance(raw, dict) else raw
        for p in people_raw:
            if not is_living_or_unknown(p):
                continue
            living_checked += 1
            for field in ('birth', 'marriage', 'death'):
                f = p.get(field) or {}
                if isinstance(f, dict):
                    for k in ('date', 'place'):
                        val = str(f.get(k) or '').strip()
                        if len(val) >= 4 and val in exported_text:
                            leaks.append({
                                'kind': f'living_{field}_{k}_leak',
                                'person': p.get('name', 'Unknown'),
                                'leaked_value': val,
                            })
            if args.strict_hide_names:
                nm = str(p.get('name') or '').strip()
                if len(nm) >= 3 and nm.lower() in exported_text.lower():
                    leaks.append({
                        'kind': 'living_name_present',
                        'person': nm,
                        'leaked_value': nm,
                    })

    # 2. Check GEDCOM masked records ("Living /Private/" or "Vivant /Privé/") for leaked vital/contact tags
    if args.exported.lower().endswith('.ged'):
        blocks = re.split(r'(?m)^0 ', exported_text)
        for blk in blocks:
            lines = blk.splitlines()
            if not lines or 'INDI' not in lines[0]:
                continue
            body = '\n'.join(lines[1:])
            if re.search(r'(Living\s*/Private/|Vivant\s*/Priv)', body, re.I):
                bad_tags = [
                    ln.strip() for ln in lines[1:]
                    if re.match(r'^[12]\s+(BIRT|DEAT|DATE|PLAC|RESI|EMAIL|PHON|SSN|ADDR)\b', ln.strip())
                ]
                if bad_tags:
                    leaks.append({
                        'kind': 'masked_gedcom_tag_leak',
                        'record': lines[0].strip(),
                        'leaked_tags': bad_tags[:10],
                    })

    # 3. Scan for raw SSN / email / phone patterns in exported artifact
    for pat, label in PII_PATTERNS:
        hits = pat.findall(exported_text)
        if hits:
            leaks.append({'kind': 'pii_pattern_leak', 'pattern': label, 'count': len(hits)})

    passed = len(leaks) == 0
    result = {
        'tool': 'verify-privacy',
        'exported_file': args.exported,
        'living_checked': living_checked,
        'leak_count': len(leaks),
        'status': 'PASS_ZERO_LEAKS' if passed else 'FAIL_PRIVACY_LEAK_DETECTED',
        'leaks': leaks,
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(f"Wrote {args.output} (verify-privacy: {result['status']})")
    if not passed:
        sys.exit(1)
    return None


def main():
    p = argparse.ArgumentParser(description='Interactive Ahnentafel family tree builder, migration atlas, bottleneck/privacy auditor & GEDCOM 5.5.1 exporter')
    sub = p.add_subparsers(dest='cmd', required=True)

    p1 = sub.add_parser('ahnentafel', help='Compute generation, parent, child, and lineage path for an Ahnentafel number')
    p1.add_argument('--number', type=int, required=True)
    p1.add_argument('--output', required=True)

    p2 = sub.add_parser('audit', help='Audit JSON tree for date/biology errors, missing sources, weakest links & living PII')
    p2.add_argument('--input', required=True)
    p2.add_argument('--output', required=True)

    p3 = sub.add_parser('build-html', help='Build a single-file, living-redacted, surname-colored interactive HTML tree')
    p3.add_argument('--input', required=True)
    p3.add_argument('--title', default='')
    p3.add_argument('--output', required=True)

    p4 = sub.add_parser('export-gedcom', help='Export a strictly living-redacted GEDCOM 5.5.1 file')
    p4.add_argument('--input', required=True)
    p4.add_argument('--output', required=True)

    p5 = sub.add_parser('build-migration-map', help='Build an animated spatio-temporal migration & diaspora map (uncertainty-encoded, event-typed arcs, proximity clustering)')
    grp5 = p5.add_mutually_exclusive_group(required=True)
    grp5.add_argument('--input', help='Path to geocoded tree.json or places/migrations atlas JSON')
    grp5.add_argument('--demo', action='store_true', help='Generate built-in multi-century synthetic migration demo map')
    p5.add_argument('--title', default='')
    p5.add_argument('--output', required=True)

    p6 = sub.add_parser('audit-bottlenecks', help='Rank load-bearing unproven parent links by upstream dependent ancestor count')
    p6.add_argument('--input', required=True, help='Path to tree.json')
    p6.add_argument('--min-dependents', type=int, default=1, help='Minimum dependent ancestors supported by link (default 1)')
    p6.add_argument('--limit', type=int, default=30, help='Max bottlenecks to return (default 30)')
    p6.add_argument('--output', required=True)

    p7 = sub.add_parser('verify-privacy', help='Hard post-export privacy gate verifying exported GEDCOM/HTML leaks zero living PII (exits 1 on leak)')
    p7.add_argument('--exported', required=True, help='Path to exported .ged or .html file')
    p7.add_argument('--source-tree', default='', help='Optional source tree.json to cross-check living dates/places/names')
    p7.add_argument('--strict-hide-names', action='store_true', help='Also fail if any living person name appears in exported file')
    p7.add_argument('--output', required=True)

    args = p.parse_args()
    handlers = {
        'ahnentafel': cmd_ahnentafel,
        'audit': cmd_audit,
        'audit-bottlenecks': cmd_audit_bottlenecks,
        'verify-privacy': cmd_verify_privacy,
        'build-html': cmd_build_html,
        'build-migration-map': cmd_build_migration_map,
        'export-gedcom': cmd_export_gedcom,
    }
    result = handlers[args.cmd](args)
    if result is not None:
        os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
        with open(args.output, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        print(f'Wrote {args.output} ({args.cmd})')


if __name__ == '__main__':
    main()
