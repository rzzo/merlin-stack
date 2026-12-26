#!/usr/bin/env python3
# Copyright 2026 Jacob Cuthbertson (@ItsCuthulhu / https://github.com/ItIsCuthNotCup)
# Licensed under the Apache License, Version 2.0 (see ../LICENSE and ../NOTICE).
# Vendored from ItIsCuthNotCup/genealogy-agent-skills (commit 45d0ff8): surname-reverse-engineering/scripts/surname_variants.py
# Copyright 2026 Jacob Cuthbertson (@ItsCuthulhu)
# Licensed under the Apache License, Version 2.0 (see LICENSE and NOTICE).
#
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""CLI for reverse-engineering Americanized/Ellis-Island/dialect surnames
and routing surname origins to primary European & North American archives.
"""

import argparse
import json
import re
import sys

# Verified phonetic, paleographic, and Ellis-Island/census drift rules by origin
ORIGIN_RULES = {
    'italian': {
        'notes': (
            'Pre-1861 Italy spoke regional languages (Neapolitan, Sicilian, Calabrian). '
            'Terminal vowels (-o/-a/-i/-e) drop or swap in US censuses and PA/NY indexes; '
            'intervocalic p/b, c/g, t/d, l/r, f/ph drift; articles (Di/De/La/Lo) merge or drop.'
        ),
        'substitutions': [
            (r'^(Di|De)\s+', ['Di ', 'De ', 'Di', 'De', '']),
            (r'politano$', ['politano', 'poletano', 'politan', 'politand', 'politans']),
            (r'^Napoletan\w*$', ['Napoletano', 'Napolitano', 'Neapolitan', 'Neopolitan', 'Nofalitany']),
            (r'^Napolitan\w*$', ['Napolitano', 'Napoletano', 'Neapolitan', 'Neopolitan', 'Nofalitany']),
            (r'^Ne[ao]politan\w*$', ['Napoletano', 'Napolitano', 'Neapolitan', 'Neopolitan']),
            (r'^Trapani\w*$', ['Trapani', 'Trappen', 'Trappan', 'Traffan', 'Trappano', 'Tropeano']),
            (r'^Trapp[ae]n\w*$', ['Trapani', 'Trappen', 'Trappan', 'Traffan', 'Trappano']),
            (r'^Franc(ia|o)\w*$', ['Francia', 'Franco', 'Francio', 'Fuonica', 'Frioce', 'France']),
            (r'^Papia$', ['Papia', 'Pasia', 'Pappia', 'Papi']),
            (r'^Calderar\w*$', ['Calderaro', 'Calderora', 'Calderaio', 'Calderar', 'Calderone']),
            (r'o$', ['o', 'a', 'i', 'e', '']),
            (r'i$', ['i', 'e', 'o', 'y', '']),
            (r'a$', ['a', 'e', 'o', '']),
            (r'pp', ['pp', 'p', 'ff']),
            (r'cc', ['cc', 'c', 'ch', 'k']),
            (r'zz', ['zz', 'z', 'ts', 's']),
            (r'gli', ['gli', 'li', 'll', 'ly']),
            (r'gn', ['gn', 'n', 'ni', 'ny']),
            (r'c([ei])', [r'c\1', r'ch\1', r's\1']),
        ],
        'archives': [
            'Archivio di Stato provincial portals (e.g., Salerno assa.cultura.gov.it, Cosenza postercosenza.cultura.gov.it, Messina asmessina.cultura.gov.it)',
            'ItalianParishRecords.org (public Google Drive civil & parish index spreadsheets)',
            'Portale Antenati (antenati.cultura.gov.it — Stato Civile 1809-1929)',
            'NARA Passenger Lists (T715 / PAS_IT) & US Naturalization Petitions (check pre-1865 renamed comuni & post-1920 carved-out comuni)',
            'US State Vital Indexes (e.g., PHMC Pennsylvania Birth 1906-1919 & Death 1906-1975 PDFs)',
        ],
    },
    'scots-ulster': {
        'notes': (
            'Lowland Scots and Ulster-Scots clerks alternated -th-/-l-/-lv- and inserted/dropped '
            'epenthetic vowels (Cuthbertson/Culbertson/Culvertson/Cutherbertson). '
            'Always search all spellings in the same parish and census.'
        ),
        'substitutions': [
            (r'Cuth?bert', ['Cuthbertson', 'Culbertson', 'Culvertson', 'Cutherbertson', 'Cudbertson', 'Cuthbertsone', 'Cudbertsoune']),
            (r'Culbert', ['Culbertson', 'Cuthbertson', 'Culvertson', 'Cutherbertson', 'Cudbertson']),
            (r'F[yi]ff?e?$', ['Fife', 'Fyfe', 'Fyffe', 'Fiffe']),
            (r'Nick?le|Nicholl?', ['Nickle', 'Nicholl', 'Nichole', 'Nicol', 'Nicoll', 'McNicholl', 'McNickle']),
            (r'Rea?d|Rie?d', ['Read', 'Reid', 'Ried', 'Reed']),
            (r'Corscad+en|Coscadden', ['Corscaden', 'Corscadden', 'Coscadden', 'Corsecadden', 'Corskadden']),
            (r'McGrath|Magrath', ['McGrath', 'Magrath', 'McGra', 'McGraw']),
            (r'Robb?$', ['Robb', 'Rob', 'Robe']),
            (r'^(Mc|Mac)', ['Mc', 'Mac', 'M\'', '']),
        ],
        'archives': [
            'PRONI Will Calendars & Will Books (apps.proni.gov.uk/WillsCalendar_IE/ — survived 1922 fire)',
            'PRONI 1912 Ulster Covenant & Valuation Revision Books (VAL/12/B)',
            'IGP-Web county church/burial/census transcripts (igp-web.com) & FailteRomhat (Griffith Valuation & 1796 Flaxgrowers)',
            'Scottish Record Society Commissariot Testaments (Glasgow CC9/7, Edinburgh, Ayr, St Andrews, Dumfries, Lauder)',
            '1608-1631 Ulster Plantation & Muster Rolls, 1641 Depositions (TCD), 1663-66 Hearth Money Rolls, 1740 Protestant Householders',
            'North American/Australian emigrant-sibling death & marriage certificates (name parents & mothers maiden names)',
        ],
    },
    'german': {
        'notes': (
            'German umlauts (ä/ö/ü) anglicize to ae/oe/ue or a/e/ee/i; -hausen -> -house; '
            'd/t, b/p, k/g, v/f/w interchange in Pennsylvania Dutch & Palatine registers.'
        ),
        'substitutions': [
            (r'Hübner|Huebner|Heebner', ['Hübner', 'Huebner', 'Heebner', 'Hubner', 'Hibner']),
            (r'Rittinghausen|Rittenhouse', ['Rittinghausen', 'Rittershausen', 'Rittenhouse', 'Rittenhuysen']),
            (r'Beideman|Beitenman', ['Beideman', 'Bideman', 'Beitenman', 'Beidemann', 'Biedermann']),
            (r'Häger|Hager', ['Häger', 'Haeger', 'Hager', 'Hagar']),
            (r'Jäckel|Yeakel', ['Jäckel', 'Jaeckel', 'Yeakel', 'Yaeckel', 'Jeckel']),
            (r'ä', ['ä', 'ae', 'a', 'e']),
            (r'ö', ['ö', 'oe', 'o', 'e']),
            (r'ü', ['ü', 'ue', 'u', 'ee', 'i']),
            (r'hausen$', ['hausen', 'house', 'huysen']),
            (r'mann$', ['mann', 'man']),
            (r'tz', ['tz', 'z', 'ts', 's']),
        ],
        'archives': [
            'Regional German Kirchenbücher (Archion, Matricula, FamilySearch Rhineland/Baden/Württemberg/Silesia/Hesse)',
            'Pennsylvania German Reformed, Lutheran & Schwenkfelder registers (Tohickon, Falkner Swamp, Trumbauersville, Brecht 1923)',
            'Strassburger & Hinke Pennsylvania German Pioneers (1727-1808 ship lists)',
            'Allgemeine Deutsche Biographie (Wikisource) & regional Ortssippenbücher / Ortsfamilienbücher',
        ],
    },
    'french': {
        'notes': (
            'Huguenot & Walloon surnames migrating via the Netherlands/England to NY/NJ/PA '
            'often gain trailing -e or phonetic r/d shifts (Bodin -> Bodine/Bordine; Le Conte -> Lecount).'
        ),
        'substitutions': [
            (r'Bodine?|Bordine', ['Bodin', 'Bodine', 'Bordine', 'Boudin', 'Baudin']),
            (r'^(Le|La|De|Du)\s*', ['Le ', 'La ', 'De ', 'Du ', 'Le', 'De', '']),
            (r'eau$', ['eau', 'eaux', 'o', 'ow']),
            (r'in$', ['in', 'ine', 'ein']),
        ],
        'archives': [
            'Archives Départementales (Charente-Maritime/Saintonge, Bas-Rhin, etc. — État Civil & registres protestants)',
            'Walloon & French Reformed church books in Leiden, Amsterdam, London (Threadneedle St), Staten Island, and Somerset Co., NJ',
            'New Jersey Archives Calendar of Wills (NJ Colonial Probate Files)',
        ],
    },
    'dutch': {
        'notes': (
            'Dutch patronymics (-sen/-sz/-dr) and locative prefixes (Van/Op den/Ter) fuse or anglicize in NY/NJ/PA.'
        ),
        'substitutions': [
            (r'Van\s+L(iew|eeuwen|ewe)', ['Van Liew', 'Van Lewe', 'Van Leeuwen', 'Van Lieuw', 'Van Lew']),
            (r'Op\s+den\s+Graeff', ['Op den Graeff', 'Updegraff', 'Updegrove', 'Opdengraeff']),
            (r'^(Van|Vander|Van der)\s+', ['Van ', 'Van der ', 'Vander ', 'Van', '']),
            (r'ij', ['ij', 'y', 'ei']),
            (r'oe', ['oe', 'oo', 'u']),
            (r'eeu', ['eeu', 'ew', 'iew']),
        ],
        'archives': [
            'OpenArchieven.nl & WieWasWie.nl (DTB doop/trouw/begraaf registers)',
            'Provincial portals (AlleGroningers, Zeeuws Archief, Gelders Archief, Noord-Hollands Archief)',
            'Dutch Reformed Church records of New Amsterdam, Brooklyn, Flatbush, Raritan & Readington (NJ)',
        ],
    },
    'jewish': {
        'notes': (
            'Ashkenazi & Sephardi surnames shift across Yiddish/Polish/Russian/German transliterations '
            '(w/v, sz/sh/sch, cz/ch/tsch, c/tz/z, -wicz/-vitch/-witz, -ski/-sky) and anglicized shortenings.'
        ),
        'substitutions': [
            (r'wicz$|witz$|vitch$', ['wicz', 'witz', 'vitch', 'vich', 'wits']),
            (r'ski$|sky$', ['ski', 'sky', 'skiy']),
            (r'sch|sh|sz', ['sch', 'sh', 'sz']),
            (r'cz|ch|tsch', ['cz', 'ch', 'tsch']),
            (r'stein$', ['stein', 'stine', 'steyn', 'shtein']),
            (r'berg$', ['berg', 'burg', 'bark']),
            (r'v', ['v', 'w', 'f']),
        ],
        'archives': [
            'JRI-Poland (jri-poland.org), JewishGen (Unified Search, Town Finder, JOWBR, Yizkor Books)',
            'NARA Passenger Lists (Ellis Island, Philadelphia, Baltimore — inspect "nearest relative in old country" & town)',
            'US Naturalization Declarations/Petitions, WWI/WWII Draft Cards, Hebrew/Yiddish headstone patronymics ("ben/bat ...")',
        ],
    },
}


def generate_variants(surname: str, origin: str = 'auto') -> dict:
    clean = surname.strip()
    origins_to_use = list(ORIGIN_RULES.keys()) if origin == 'auto' else [origin]
    variants = {clean}

    for orig in origins_to_use:
        spec = ORIGIN_RULES.get(orig)
        if not spec:
            continue
        for pat, repls in spec['substitutions']:
            if re.search(pat, clean, re.I):
                for r in repls:
                    # Handle backreferences cleanly
                    try:
                        cand = re.sub(pat, r, clean, flags=re.I)
                    except re.error:
                        cand = r
                    cand = re.sub(r'\s+', ' ', cand).strip()
                    if cand:
                        variants.add(cand)

    # Generic consonant/vowel fuzz (double letters)
    if re.search(r'([bcdfghjklmnpqrstvwxz])\1', clean, re.I):
        variants.add(re.sub(r'([bcdfghjklmnpqrstvwxz])\1', r'\1', clean, flags=re.I))

    sorted_vars = sorted(variants, key=lambda x: (x.lower() != clean.lower(), len(x), x))
    regex_str = r'\b(' + '|'.join(re.escape(v) for v in sorted_vars) + r')\b'

    return {
        'input_surname': clean,
        'origin': origin,
        'variant_count': len(sorted_vars),
        'variants': sorted_vars,
        'search_regex': regex_str,
        'boolean_query': ' OR '.join(f'"{v}"' for v in sorted_vars[:10]),
        'notes': [ORIGIN_RULES[o]['notes'] for o in origins_to_use if o in ORIGIN_RULES],
    }


def route_archives(surname: str, origin: str, region: str = '') -> dict:
    origins_to_use = list(ORIGIN_RULES.keys()) if origin == 'auto' else [origin]
    archives = []
    notes = []
    for o in origins_to_use:
        if o in ORIGIN_RULES:
            archives.extend(ORIGIN_RULES[o]['archives'])
            notes.append({o: ORIGIN_RULES[o]['notes']})
    return {
        'surname': surname,
        'origin': origin,
        'region': region,
        'recommended_variants': generate_variants(surname, origin)['variants'][:12],
        'archive_routing_order': [
            '1. Exhaust home-country (US/CA/AU) state/provincial vital indices, censuses, draft cards, and naturalization petitions first — including emigrant siblings.',
            '2. Reverse-engineer Americanized spellings and historical town name changes BEFORE querying overseas portals.',
            '3. Query provincial/diocesan military, probate, tax, and parish registries (these often survive where civil births are missing or offline).',
            '4. Tag every unconfirmed candidate honestly with A (Direct) / B (Probable) / C (Possible) / D (Unresolved) — never conflate regional surname context with direct father-to-son proof.',
        ],
        'target_archives': archives,
        'linguistic_notes': notes,
    }


def main():
    parser = argparse.ArgumentParser(
        description='Reverse-engineer Americanized/dialect surnames and route to primary archives.'
    )
    sub = parser.add_subparsers(dest='command', required=True)

    p_var = sub.add_parser('variants', help='Generate Americanized, Ellis-Island, and dialect surname variants')
    p_var.add_argument('--surname', required=True, help='Input surname (Americanized or original)')
    p_var.add_argument('--origin', default='auto', choices=['auto'] + list(ORIGIN_RULES.keys()), help='Linguistic/regional origin')
    p_var.add_argument('--output', required=True, help='Output JSON file path')

    p_route = sub.add_parser('route', help='Map surname origin to prioritized primary archives')
    p_route.add_argument('--surname', required=True, help='Target surname')
    p_route.add_argument('--origin', default='auto', choices=['auto'] + list(ORIGIN_RULES.keys()), help='Linguistic/regional origin')
    p_route.add_argument('--region', default='', help='Optional province/county/town hint')
    p_route.add_argument('--output', required=True, help='Output JSON file path')

    args = parser.parse_args()
    if args.command == 'variants':
        result = generate_variants(args.surname, args.origin)
    else:
        result = route_archives(args.surname, args.origin, args.region)

    with open(args.output, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    print(f'Success! Data written to: {args.output}')


if __name__ == '__main__':
    main()
