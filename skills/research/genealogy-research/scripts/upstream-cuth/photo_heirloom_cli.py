#!/usr/bin/env python3
# Copyright 2026 Jacob Cuthbertson (@ItsCuthulhu)
# Licensed under the Apache License, Version 2.0 (see LICENSE and NOTICE).
#
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Stdlib-only CLI for Oral History, Heirloom Provenance & Historical Photo Dating.

Subcommands:
  date-photo-format     Deterministic dating across 11 heirloom photo formats (1839-2000s),
                        US Civil War revenue tax stamps (Aug 1, 1864 - Aug 1, 1866), cabinet
                        card mount styles, RPPC stamp boxes (AZO, VELOX, KRUXO, CYKO, EKKO,
                        ARTURA, DOPS, Undivided/Divided back), and apparent-age birth windows.
  fashion-date-clues    Deterministic 30-milestone historical fashion, hair, and studio-prop
                        dating table (1840-1965) with multi-clue overlap narrowing and
                        anachronism / copy-photo detection.
  bible-provenance-audit GPS Family Bible & heirloom provenance auditor flagging pre-imprint
                        derivative entries and >15-year single-handwriting batch transcriptions.
  interview-kit         Trauma-informed living-elder oral-history interview kit with 3-column
                        testimony triage, clue-to-primary-record mapping, and archival rules.

100% Python 3.10+ stdlib-only (dependencies = []), UTF-8 JSON output.
"""

from __future__ import annotations

import argparse
import difflib
import json
import os
import sys
from typing import Any


# =============================================================================
# Helpers
# =============================================================================

def write_output(data: dict[str, Any], path: str | None) -> None:
    if path:
        out_abs = os.path.abspath(path)
        os.makedirs(os.path.dirname(out_abs), exist_ok=True)
        with open(out_abs, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write('\n')
        print(f'Wrote {path}')
    else:
        print(json.dumps(data, ensure_ascii=False, indent=2))


# =============================================================================
# 1. Historical Photographic Formats, Mounts, Tax Stamps & RPPC Stamp Boxes
# =============================================================================

PHOTO_FORMATS: dict[str, dict[str, Any]] = {
    'daguerreotype': {
        'name': 'Daguerreotype',
        'start_year': 1839,
        'end_year': 1860,
        'peak_years': '1840–1856',
        'process': 'Iodine-sensitized silver-plated copper developed with mercury vapor',
        'physical_identifiers': [
            'Mirror-like metallic silver surface that switches between positive and negative depending on viewing angle.',
            'Housed inside a hinged velvet-lined case (wood/leather or thermoplastic Union case) behind glass and brass mat/preserver.',
            'Image is laterally reversed (mirror image — buttons/parts appear backwards) unless a reversing prism was used.',
            'No negative exists; each plate is a one-of-a-kind original.',
        ],
        'preservation_warning': (
            'NEVER wipe, polish, or open the sealed glass-plate packet; silver tarnish cleaning requires '
            'a professional photo conservator and wiping irreversibly scratches the delicate mercury-silver amalgam.'
        ),
        'tax_stamp_applicable': False,
        'mount_style_applicable': False,
        'stamp_box_applicable': False,
    },
    'ambrotype': {
        'name': 'Ambrotype (Collodion Positive on Glass)',
        'start_year': 1854,
        'end_year': 1866,
        'peak_years': '1855–1862',
        'process': 'Underexposed wet-collodion glass negative backed with black varnish, velvet, or paper',
        'physical_identifiers': [
            'Housed in a hinged case like a daguerreotype, but lacks a reflective mirror glare from any angle.',
            'Highlights appear creamy grey/off-white; glass thickness often shows subtle 3D depth over the dark backing.',
            'If black backing lacquer has flaked off, bright spots reveal clear glass and the image looks negative in transmitted light.',
            'Ruby-glass ambrotypes (deep red glass) omit separate black backing.',
        ],
        'preservation_warning': 'Keep dry and cushioned against shock; flaking black varnish should not be scraped or re-painted.',
        'tax_stamp_applicable': True,
        'mount_style_applicable': False,
        'stamp_box_applicable': False,
    },
    'tintype': {
        'name': 'Tintype (Ferrotype / Melainotype)',
        'start_year': 1856,
        'end_year': 1935,
        'peak_years': '1860–1885 (cased 1856–1865; paper-sleeve/gem 1863–1890; carnival/street 1890–1930s)',
        'process': 'Wet or dry collodion emulsion coated on thin japanned (lacquered) iron sheet',
        'physical_identifiers': [
            'Mildly attracts a magnet (test gently near a protective archival sleeve — NEVER drag a bare magnet across the emulsion!).',
            'Not reflective like silver; darker grey highlights; edges may show clipped corners or slight rust.',
            '1856–1865 plates often cased or chocolate-tinted; 1863–1880s often cut to CDV size in embossed paper sleeves; tiny "Gem" tintypes (~0.75"x1") date 1863–1880s.',
            'Later 1890–1930s tintypes frequently lack cases and appear as boardwalk/carnival portraits.',
        ],
        'preservation_warning': 'Prevent moisture/rust and bending; store flat in inert polyester sleeves.',
        'tax_stamp_applicable': True,
        'mount_style_applicable': False,
        'stamp_box_applicable': False,
    },
    'cdv': {
        'name': 'Carte de Visite (CDV)',
        'start_year': 1859,
        'end_year': 1905,
        'peak_years': '1860–1875',
        'process': 'Paper albumen print (~2.125" × 3.5") mounted on ~2.5" × 4" cardstock',
        'physical_identifiers': [
            'Thin ~2.5" × 4" cardstock mount (much smaller than a Cabinet Card).',
            '1860–1866: thin white/cream card, square corners, simple double-line gold/red front border, small plain studio stamp on back.',
            'Aug 1, 1864 – Aug 1, 1866 (US): often bears a 1¢–5¢ Internal Revenue "Playing Cards / Proprietary / Sun Picture" tax stamp initialed/canceled on reverse.',
            '1870–1890s: thicker cream/colored cardstock, rounded corners, elaborate full-back lithographed studio advertising.',
        ],
        'preservation_warning': 'Do not peel prints from warped mounts; check studio backmark in historic city directories for exact address-year windows.',
        'tax_stamp_applicable': True,
        'mount_style_applicable': True,
        'stamp_box_applicable': False,
    },
    'cabinet-card': {
        'name': 'Cabinet Card',
        'start_year': 1866,
        'end_year': 1925,
        'peak_years': '1870–1900',
        'process': 'Albumen, collodion, or gelatin-silver print (~4" × 5.5") mounted on ~4.25" × 6.5" heavy card',
        'physical_identifiers': [
            'Standard ~4.25" × 6.5" heavy cardstock mount with studio name printed below image and/or on reverse.',
            'Mount color, thickness, corner cut, and edge gilding narrow the decade deterministically (use --mount-style).',
            '1866–1880s albumen prints show warm sepia/brown tones; 1890s–1910s collodion/silver-gelatin prints show cool charcoal/black tones or glossy finishes.',
        ],
        'preservation_warning': 'Cross-check the studio address and partnership name on the mount against local city directories to narrow to 1–3 years.',
        'tax_stamp_applicable': False,
        'mount_style_applicable': True,
        'stamp_box_applicable': False,
    },
    'rppc': {
        'name': 'Real Photo Postcard (RPPC)',
        'start_year': 1901,
        'end_year': 1955,
        'peak_years': '1905–1930',
        'process': 'True photographic silver-gelatin print exposed directly onto postcard-stock photo paper (~3.5" × 5.5")',
        'physical_identifiers': [
            'Under a 10x loupe, image shows continuous photographic tones (NO halftone Ben-Day printing dots like lithographed postcards).',
            'Reverse side carries "POST CARD" header, message/address layout, and a manufacturer stamp box (AZO, VELOX, KRUXO, CYKO, etc.).',
            'USPS authorized Divided Backs on March 1, 1907 — any US undivided-back RPPC predates March 1, 1907!',
        ],
        'preservation_warning': 'Scan both front AND back at 600+ DPI; never cover or erase faint postmarks or stamp-box corners.',
        'tax_stamp_applicable': False,
        'mount_style_applicable': False,
        'stamp_box_applicable': True,
    },
    'stereoview': {
        'name': 'Stereoview (Stereograph / Stereocard)',
        'start_year': 1851,
        'end_year': 1935,
        'peak_years': '1858–1915',
        'process': 'Two side-by-side images (~3" each) shot with a twin-lens camera on ~3.5" × 7" cardstock',
        'physical_identifiers': [
            'Twin nearly identical images side by side on ~3.5" × 7" card (1858–1870 flat cream/yellow square corners; 1870s–1880s bright orange/red/peach mounts).',
            '1890s–1930s mass-market views (Keystone, Underwood & Underwood) use dark grey/buff curved ("warped") mounts to enhance 3D depth.',
            'Occasionally carries US Civil War revenue tax stamp if sold commercially Aug 1864 – Aug 1866.',
        ],
        'preservation_warning': 'Do NOT flatten curved 1890s–1930s stereocards — the curve was intentionally manufactured.',
        'tax_stamp_applicable': True,
        'mount_style_applicable': False,
        'stamp_box_applicable': False,
    },
    'cyanotype': {
        'name': 'Cyanotype (Prussian Blue Print)',
        'start_year': 1842,
        'end_year': 1930,
        'peak_years': '1885–1915 (amateur & family snapshots)',
        'process': 'Iron-salt contact print (ferric ammonium citrate + potassium ferricyanide) producing Prussian-blue tones',
        'physical_identifiers': [
            'Unmistakable vivid cyan/Prussian-blue monochrome image on matte paper or fabric.',
            'While invented by Sir John Herschel in 1842, consumer amateur family cyanotypes surged 1885–1915 as cheap home-printed proofs.',
        ],
        'preservation_warning': 'Keep OUT of buffered alkaline paper enclosures (alkali bleaches Prussian blue!); use unbuffered archival folders and avoid prolonged light.',
        'tax_stamp_applicable': False,
        'mount_style_applicable': False,
        'stamp_box_applicable': False,
    },
    'brownie-snapshot': {
        'name': 'Kodak Brownie / Amateur Roll-Film Snapshot',
        'start_year': 1900,
        'end_year': 1965,
        'peak_years': '1900–1955 (1888–1895 for Kodak No. 1 circular snapshots)',
        'process': 'Silver-gelatin contact print or machine print from roll film (120, 116, 620, 127)',
        'physical_identifiers': [
            '1888–1895 Kodak No. 1/No. 2 snapshots are distinctive 2.5" or 3.5" circles on buff card; 1900+ Brownie prints are rectangular/square.',
            '1900–1929: smooth white borders or borderless contact prints (2.25"×2.25", 2.25"×3.25", 2.5"×4.25").',
            '1930s–1950s: scalloped or deckle white borders, often with drugstore/photo-finisher date stamps on back (e.g., "JUN 18 1943").',
        ],
        'preservation_warning': 'Remove carefully from crumbling black-paper scrapbooks only if loose; never peel glued prints without humidification.',
        'tax_stamp_applicable': False,
        'mount_style_applicable': False,
        'stamp_box_applicable': False,
    },
    'kodachrome': {
        'name': 'Kodachrome (Color Slide / Color Print Era)',
        'start_year': 1935,
        'end_year': 2009,
        'peak_years': '1938–1985',
        'process': 'Subtractive color reversal slide film (1935+ 16mm/35mm) & dye-coupler color prints (1941–1942+)',
        'physical_identifiers': [
            '35mm slides in 2"×2" cardboard (1939–1980s) or plastic (1980s–2009) mounts; cardboard mounts carry embossed Kodak processing month/year or batch codes.',
            'Rich, saturated archival reds/blues that resist fading far better than 1960s–1970s Ektachrome or early Kodacolor prints.',
            'Paper prints from Kodachrome/Kodacolor often carry back-printed "KODAK" watermarks, month/year printing dates (1955+), or rounded corners (1969–1970s).',
        ],
        'preservation_warning': 'Store slides in archival polypropylene pages in cool, dark, low-humidity storage; avoid glass mounts trapped with moisture.',
        'tax_stamp_applicable': False,
        'mount_style_applicable': False,
        'stamp_box_applicable': False,
    },
    'polaroid': {
        'name': 'Polaroid Instant Print',
        'start_year': 1948,
        'end_year': 2008,
        'peak_years': '1950–1995',
        'process': 'Self-developing diffusion-transfer instant photographic print',
        'physical_identifiers': [
            '1948–1963: sepia or B&W peel-apart roll film (Type 40/42) with deckled/perforated top/bottom edges and often curly print-coater residue.',
            '1963–1972: Polacolor peel-apart prints (Type 108/88) with thin white borders.',
            '1972–2008: Integral SX-70 / 600 square print (~3.5"×4.25") encased in white plastic-coated frame with characteristic thick white bottom chin.',
        ],
        'preservation_warning': 'Never cut open Polaroid borders (caustic reagent pods); keep away from heat and high humidity.',
        'tax_stamp_applicable': False,
        'mount_style_applicable': False,
        'stamp_box_applicable': False,
    },
}

MOUNT_STYLES: dict[str, dict[str, Any]] = {
    'thin-square': {
        'label': 'Thin Cream/White Card with Square Corners',
        'start_year': 1866,
        'end_year': 1879,
        'typical_formats': ['cabinet-card', 'cdv'],
        'description': (
            'Lightweight cream or off-white cardstock with sharp 90-degree square corners and simple ruled '
            'red/gold borders (CDVs 1860–1872; Cabinet Cards 1866–1879).'
        ),
    },
    'thick-beveled-gold': {
        'label': 'Thick Beveled Gold-Edged or Colored Mount',
        'start_year': 1880,
        'end_year': 1895,
        'typical_formats': ['cabinet-card', 'cdv'],
        'description': (
            'Heavy multi-ply cardstock with 45-degree beveled edges gilded in gold or silver, often featuring '
            'maroon, buff, sage, or cream faces and elaborate lithographed reverse studio marks (1880–1895).'
        ),
    },
    'dark-maroon-black': {
        'label': 'Dark Green, Maroon, Olive, or Black Embossed Mount',
        'start_year': 1890,
        'end_year': 1906,
        'typical_formats': ['cabinet-card'],
        'description': (
            'Deep dark green, charcoal-black, chocolate-brown, or maroon mounts with blind-embossed Art Nouveau / '
            'gilded borders or deckled/scalloped edges (1890–1906).'
        ),
    },
    'embossed-folder': {
        'label': 'Studio Slip-In Folder / Tissue-Overlay Mat',
        'start_year': 1900,
        'end_year': 1925,
        'typical_formats': ['cabinet-card'],
        'description': (
            'Folded heavy-paper or textured-cardboard studio folio with slip-in window mat, embossed crest, and '
            'translucent glassine/tissue guard sheet (1900–1925).'
        ),
    },
}

STAMP_BOXES: dict[str, dict[str, Any]] = {
    'UNDIVIDED-BACK': {
        'label': 'Undivided Postcard Back (No Vertical Center Line)',
        'manufacturer': 'USPS / Universal Postal Union regulation',
        'start_year': 1901,
        'end_year': 1907,
        'notes': (
            'Strictly pre-March 1, 1907 in the United States! Postal regulations forbade writing messages on the '
            'address side until March 1, 1907 (UK allowed divided backs in 1902; Canada in 1903).'
        ),
    },
    'DIVIDED-BACK': {
        'label': 'Divided Postcard Back (Vertical Line Splitting Message & Address)',
        'manufacturer': 'USPS regulation (eff. March 1, 1907)',
        'start_year': 1907,
        'end_year': 1955,
        'notes': (
            'Post-March 1, 1907 in the US (1902+ in UK, 1903+ in Canada). Combines with paper stamp-box design '
            'to narrow further.'
        ),
    },
    'AZO-4UP': {
        'label': 'Kodak AZO — 4 Triangles Pointing UP',
        'manufacturer': 'Eastman Kodak Co.',
        'start_year': 1904,
        'end_year': 1918,
        'notes': (
            'Word "AZO" inside stamp box with four corner triangles ALL pointing UP. Classic early-20th-century '
            'RPPC marker (1904–1918; if paired with a divided back, 1907–1918).'
        ),
    },
    'AZO-2UP2DOWN': {
        'label': 'Kodak AZO — 2 Triangles UP, 2 Triangles DOWN',
        'manufacturer': 'Eastman Kodak Co.',
        'start_year': 1918,
        'end_year': 1930,
        'notes': (
            'Word "AZO" inside stamp box with top two triangles pointing UP and bottom two triangles pointing DOWN '
            '(1918–1930).'
        ),
    },
    'AZO-SQUARES': {
        'label': 'Kodak AZO — 4 Squares in Corners',
        'manufacturer': 'Eastman Kodak Co.',
        'start_year': 1926,
        'end_year': 1949,
        'notes': (
            'Word "AZO" inside stamp box with four solid/open squares in the corners (1926–1949; open-outline '
            'squares cluster 1926–1940s, "E" / Kodak back-printing extends to late 1940s).'
        ),
    },
    'VELOX': {
        'label': 'Kodak VELOX Stamp Box',
        'manufacturer': 'Eastman Kodak Co. (Nepera Chemical)',
        'start_year': 1907,
        'end_year': 1940,
        'notes': (
            '"VELOX" inside stamp box (diamonds in corners ~1907–1914; triangles/squares ~1914–1940). '
            'Check triangle orientation for tighter sub-dating.'
        ),
    },
    'KRUXO': {
        'label': 'Kilborn KRUXO Stamp Box',
        'manufacturer': 'Kilborn Photo Paper Co. (Cedar Rapids, Iowa)',
        'start_year': 1907,
        'end_year': 1930,
        'notes': (
            'Distinctive "KRUXO" stamp box (clover/cross/triangle/diamond corner marks). Heavily used in the US '
            'Midwest & Plains states 1907–1930.'
        ),
    },
    'CYKO': {
        'label': 'Ansco CYKO Stamp Box',
        'manufacturer': 'Ansco / Anthony & Scovill',
        'start_year': 1904,
        'end_year': 1925,
        'notes': (
            '"CYKO" inside stamp box with corner squares, triangles, or wavy lines; if divided back, 1907–1925.'
        ),
    },
    'EKKO': {
        'label': 'EKKO Stamp Box',
        'manufacturer': 'Kodak / Defender / Haloid RPPC stock',
        'start_year': 1920,
        'end_year': 1940,
        'notes': '"EKKO" inside stamp box — interwar RPPC era (1920–1940).',
    },
    'ARTURA': {
        'label': 'ARTURA Stamp Box',
        'manufacturer': 'Artura Photo Paper Co. (acquired by Kodak 1909)',
        'start_year': 1908,
        'end_year': 1924,
        'notes': (
            'Premium portrait-grade silver-chloride postcard stock ("ARTURA" in box with diamonds/squares), '
            'widely used by studio photographers 1908–1924.'
        ),
    },
    'DOPS': {
        'label': 'DOPS (Developed Out Paper) Stamp Box',
        'manufacturer': 'Various / Eastman Kodak',
        'start_year': 1925,
        'end_year': 1942,
        'notes': '"DOPS" inside stamp box — mid-1920s to WWII RPPC stock (1925–1942).',
    },
}

TAX_STAMP_WINDOW = {
    'start_year': 1864,
    'end_year': 1866,
    'exact_start_date': '1864-08-01',
    'exact_end_date': '1866-08-01',
    'statute': 'US Internal Revenue Act of June 30, 1864 (eff. August 1, 1864; repealed effective August 1, 1866)',
    'notes': (
        'Schedule C imposed a 2¢–5¢ stamp duty on "photographs, ambrotypes, daguerreotypes, or any other '
        'sun-pictures" sold in the United States. Photographers typically pasted a 1¢–5¢ Proprietary/Playing '
        'Cards/Express revenue stamp on the card back and canceled it with initials and date.'
    ),
}


def cmd_date_photo_format(args: argparse.Namespace) -> dict[str, Any]:
    fmt_key = args.format.strip().lower()
    if fmt_key == 'list':
        return {
            'formats': [
                {
                    'code': k,
                    'name': v['name'],
                    'date_range': f"{v['start_year']}–{v['end_year']}",
                    'peak_years': v['peak_years'],
                    'tax_stamp_applicable': v['tax_stamp_applicable'],
                    'mount_style_applicable': v['mount_style_applicable'],
                    'stamp_box_applicable': v['stamp_box_applicable'],
                }
                for k, v in PHOTO_FORMATS.items()
            ],
            'mount_styles': {
                k: {
                    'label': v['label'],
                    'date_range': f"{v['start_year']}–{v['end_year']}",
                    'typical_formats': v['typical_formats'],
                }
                for k, v in MOUNT_STYLES.items()
            },
            'stamp_boxes': {
                k: {
                    'label': v['label'],
                    'date_range': f"{v['start_year']}–{v['end_year']}",
                    'manufacturer': v['manufacturer'],
                }
                for k, v in STAMP_BOXES.items()
            },
        }

    if fmt_key not in PHOTO_FORMATS:
        raise ValueError(f'Unknown format "{fmt_key}". Valid options: {", ".join(PHOTO_FORMATS.keys())}, list')

    fmt = PHOTO_FORMATS[fmt_key]
    start_year = fmt['start_year']
    end_year = fmt['end_year']
    exact_start_date: str | None = None
    exact_end_date: str | None = None
    applied_constraints: list[dict[str, Any]] = [
        {
            'constraint': 'format_baseline',
            'value': fmt_key,
            'window': f'{start_year}–{end_year}',
            'note': fmt['name'],
        }
    ]
    warnings: list[str] = []

    # 1. US Civil War Revenue Tax Stamp
    if args.tax_stamp:
        if fmt_key in ('cdv', 'tintype', 'ambrotype', 'stereoview', 'daguerreotype'):
            new_start = max(start_year, 1864)
            new_end = min(end_year, 1866)
            if new_start <= new_end:
                start_year, end_year = new_start, new_end
                exact_start_date = TAX_STAMP_WINDOW['exact_start_date']
                exact_end_date = TAX_STAMP_WINDOW['exact_end_date']
                applied_constraints.append({
                    'constraint': 'us_civil_war_tax_stamp',
                    'value': True,
                    'window': f'{exact_start_date} to {exact_end_date}',
                    'note': TAX_STAMP_WINDOW['statute'],
                })
                if fmt_key == 'daguerreotype':
                    warnings.append(
                        'Daguerreotypes were largely obsolete by 1864; a tax-stamped daguerreotype represents '
                        'either late holdover studio stock or a cased ambrotype/tintype misidentified as a daguerreotype.'
                    )
            else:
                warnings.append(
                    f'Format {fmt_key} ({start_year}–{end_year}) does not overlap the US Civil War tax window (1864–1866).'
                )
        elif fmt_key == 'cabinet-card':
            warnings.append(
                'ANACHRONISM / TRANSITIONAL WARNING: Cabinet Cards debuted in late summer/fall 1866 right as the '
                'US Civil War Sun-Picture Tax was repealed on August 1, 1866. Verify whether the stamp is a genuine '
                'summer-1866 transition, a non-US/later revenue stamp, or a re-mounted older CDV print.'
            )
            applied_constraints.append({
                'constraint': 'us_civil_war_tax_stamp_anachronism',
                'value': True,
                'window': '1864-08-01 to 1866-08-01',
                'note': 'Overlaps only on 1866 repeal boundary; inspect stamp denomination & cancellation date.',
            })
        else:
            warnings.append(
                f'INCOMPATIBLE TAX STAMP: Format "{fmt_key}" ({fmt["start_year"]}–{fmt["end_year"]}) postdates '
                f'the 1864–1866 US Civil War Sun-Picture Revenue Tax. Check if stamp is a foreign postal/tax stamp '
                'or if the image is a modern copy of an 1864–1866 original.'
            )

    # 2. Mount Style
    mount_info: dict[str, Any] | None = None
    if args.mount_style:
        ms_key = args.mount_style.strip().lower()
        if ms_key not in MOUNT_STYLES:
            raise ValueError(f'Unknown mount-style "{ms_key}". Valid options: {", ".join(MOUNT_STYLES.keys())}')
        ms = MOUNT_STYLES[ms_key]
        mount_info = {'code': ms_key, **ms}
        if fmt_key in ms['typical_formats']:
            new_start = max(start_year, ms['start_year'])
            new_end = min(end_year, ms['end_year'])
            if new_start <= new_end:
                start_year, end_year = new_start, new_end
                applied_constraints.append({
                    'constraint': 'mount_style',
                    'value': ms_key,
                    'window': f"{ms['start_year']}–{ms['end_year']}",
                    'note': ms['label'],
                })
            else:
                warnings.append(
                    f'Mount style "{ms_key}" ({ms["start_year"]}–{ms["end_year"]}) does not overlap current '
                    f'narrowed window ({start_year}–{end_year}) — e.g., an 1864–1866 tax stamp cannot sit on an 1880s+ mount unless remounted.'
                )
        else:
            warnings.append(
                f'MOUNT STYLE MISMATCH: Mount style "{ms_key}" ({ms["start_year"]}–{ms["end_year"]}) applies to '
                f'{", ".join(ms["typical_formats"])}, not "{fmt_key}". If an older print sits on a later mount, '
                'treat the mount date as a terminus post quem for the copy/re-mount, NOT the original sitting!'
            )

    # 3. RPPC Stamp Box / Back Layout
    stamp_box_info: dict[str, Any] | None = None
    if args.stamp_box:
        sb_key = args.stamp_box.strip().upper()
        if sb_key == 'LIST':
            return {
                'stamp_boxes': STAMP_BOXES,
                'note': 'Pass one of the keys above to --stamp-box with --format rppc.',
            }
        if sb_key not in STAMP_BOXES:
            raise ValueError(f'Unknown stamp-box "{sb_key}". Valid options: {", ".join(STAMP_BOXES.keys())}')
        sb = STAMP_BOXES[sb_key]
        stamp_box_info = {'code': sb_key, **sb}
        if fmt_key == 'rppc':
            new_start = max(start_year, sb['start_year'])
            new_end = min(end_year, sb['end_year'])
            if new_start <= new_end:
                start_year, end_year = new_start, new_end
                if sb_key == 'UNDIVIDED-BACK':
                    exact_end_date = '1907-03-01'
                elif sb_key == 'DIVIDED-BACK':
                    exact_start_date = '1907-03-01'
                applied_constraints.append({
                    'constraint': 'rppc_stamp_box',
                    'value': sb_key,
                    'window': f"{sb['start_year']}–{sb['end_year']}",
                    'note': sb['label'],
                })
                if sb_key == 'AZO-4UP':
                    applied_constraints.append({
                        'constraint': 'divided_back_check_tip',
                        'value': '1907-03-01 boundary',
                        'window': '1904–1907 (undivided) vs. 1907–1918 (divided)',
                        'note': 'Check if the AZO-4UP back also has a vertical divider line: undivided = 1904–Mar 1, 1907; divided = Mar 1, 1907–1918.',
                    })
            else:
                warnings.append(
                    f'Stamp box "{sb_key}" ({sb["start_year"]}–{sb["end_year"]}) conflicts with current window ({start_year}–{end_year}).'
                )
        else:
            warnings.append(
                f'STAMP BOX MISMATCH: Stamp box "{sb_key}" ({sb["start_year"]}–{sb["end_year"]}) is a Real Photo Postcard '
                f'(rppc) feature and does not belong on "{fmt_key}". If you see a postcard stamp box, set --format rppc.'
            )

    # 4. Apparent Age -> Estimated Subject Birth-Year Window
    birth_estimate: dict[str, Any] | None = None
    if args.apparent_age is not None:
        age = args.apparent_age
        if age < 0 or age > 120:
            raise ValueError(f'--apparent-age must be between 0 and 120 (got {age})')
        core_earliest = start_year - age
        core_latest = end_year - age
        uncertainty_years = 5
        widened_earliest = core_earliest - uncertainty_years
        widened_latest = core_latest + uncertainty_years
        birth_estimate = {
            'apparent_age_input': age,
            'uncertainty_margin_years': '±3 to ±5 years (conservative ±5 yr padding applied)',
            'core_birth_year_range': f'{core_earliest}–{core_latest}',
            'estimated_birth_year_range': f'{widened_earliest}–{widened_latest}',
            'earliest_birth_year': widened_earliest,
            'latest_birth_year': widened_latest,
            'status': 'CLUE_NEEDS_PRIMARY_VERIFICATION',
            'warning': (
                'Visual age estimation is subject to ±3–5+ year error from nutrition, outdoor labor, hair/beards, '
                'illness, and clothing. Treat this birth range strictly as a search filter, NEVER as primary proof.'
            ),
        }

    result: dict[str, Any] = {
        'format_code': fmt_key,
        'format_name': fmt['name'],
        'baseline_date_range': f"{fmt['start_year']}–{fmt['end_year']}",
        'peak_years': fmt['peak_years'],
        'narrowed_date_range': f'{start_year}–{end_year}',
        'narrowed_start_year': start_year,
        'narrowed_end_year': end_year,
        'exact_start_date': exact_start_date,
        'exact_end_date': exact_end_date,
        'process': fmt['process'],
        'physical_identifiers': fmt['physical_identifiers'],
        'preservation_warning': fmt['preservation_warning'],
        'applied_constraints': applied_constraints,
        'mount_style_details': mount_info,
        'stamp_box_details': stamp_box_info,
        'subject_birth_year_estimate': birth_estimate,
        'warnings': warnings,
        'photographer_imprint_tip': (
            'If a studio name and street address appear on the mount or back, look up that exact address in local '
            'city directories or newspaper ads — photographer partnerships and studio moves routinely narrow a '
            'portrait to a 1–3 year window!'
        ),
    }
    return result


# =============================================================================
# 2. Historical Fashion, Hair & Studio-Prop Milestones (1840-1965)
# =============================================================================

FASHION_MILESTONES: dict[str, dict[str, Any]] = {
    'center-part-sausage-curls': {
        'label': 'Strict Center Part with Smooth Ear-Wings or Sausage Curls',
        'category': 'womens_hair',
        'start_year': 1840,
        'end_year': 1865,
        'description': 'Hair parted cleanly down the middle, smoothed flat over ears or clustered into side ringlets.',
    },
    'sloping-pagoda-sleeves': {
        'label': 'Sloping Shoulder Line & Wide Bell/Pagoda Sleeves',
        'category': 'womens_dress',
        'start_year': 1850,
        'end_year': 1864,
        'description': 'Dropped shoulder seams with flaring pagoda sleeves revealing white cotton/lace undersleeves (engageantes).',
    },
    'hoop-crinoline': {
        'label': 'Cage Crinoline / Dome Hoop Skirt',
        'category': 'womens_silhouette',
        'start_year': 1856,
        'end_year': 1868,
        'description': 'Wide bell- or dome-shaped full skirt supported by steel hoop cage (widest ~1858–1864, flattening forward after 1865).',
    },
    'bustle-early': {
        'label': 'Early Soft/Draped Bustle (1st Bustle Era)',
        'category': 'womens_silhouette',
        'start_year': 1869,
        'end_year': 1876,
        'description': 'Skirt fullness gathered up at the back into soft cascading drapes/polonaise overskirts with high ruffled collars.',
    },
    'natural-form-sheath': {
        'label': 'Natural Form / Cuirass Bodice (Between Bustles)',
        'category': 'womens_silhouette',
        'start_year': 1877,
        'end_year': 1882,
        'description': 'Long tight torso bodice extending over hips with slim tied-back skirt and pleated train, lacking protruding bustle.',
    },
    'bustle-late': {
        'label': 'Hard Shelf Bustle (2nd Bustle Era)',
        'category': 'womens_silhouette',
        'start_year': 1883,
        'end_year': 1889,
        'description': 'Sharp horizontal "shelf" bustle jutting cleanly at a right angle from the lower back with tight plain sleeves.',
    },
    'high-boned-collar': {
        'label': 'High Boned Standing Lace/Fabric Collar',
        'category': 'womens_dress',
        'start_year': 1890,
        'end_year': 1905,
        'description': 'Tall stiff collar rising cleanly up to the chin/jawline, often trimmed with lace or vertical stays.',
    },
    'leg-of-mutton-sleeves': {
        'label': 'Leg-of-Mutton (Gigot) Balloon Sleeves',
        'category': 'womens_dress',
        'start_year': 1893,
        'end_year': 1897,
        'description': 'Dramatically puffed upper sleeves tapering tightly from elbow to wrist (peak 1894–1896). One of the sharpest 5-year fashion markers.',
    },
    'gibson-girl-pompadour': {
        'label': 'Gibson Girl Bouffant Pompadour Hair',
        'category': 'womens_hair',
        'start_year': 1895,
        'end_year': 1910,
        'description': 'Softly teased, voluminous pompadour piled high around the face and pinned into a loose topknot/chignon.',
    },
    'pigeon-breast-blouse': {
        'label': 'Edwardian S-Bend / Pigeon-Breast Monobosom Blouse',
        'category': 'womens_silhouette',
        'start_year': 1900,
        'end_year': 1908,
        'description': 'Full gathered blouse front blousing low over the waistbelt above a flared bell-shaped floor-length skirt.',
    },
    'edwardian-boater-hat': {
        'label': 'Flat-Crowned Straw Boater Hat (Men, Women & Youth)',
        'category': 'hat',
        'start_year': 1890,
        'end_year': 1925,
        'description': 'Stiff flat-topped, straight-brimmed straw boater worn in summer outings, bicycle clubs, and seaside portraits.',
    },
    'hobble-skirt': {
        'label': 'Pre-WWI Narrow Hobble Skirt & Tunic Silhouette',
        'category': 'womens_silhouette',
        'start_year': 1910,
        'end_year': 1914,
        'description': 'High-waisted tubular skirt tapering narrowly toward the ankles, replacing the S-bend curve.',
    },
    'dropped-waist': {
        'label': '1920s Tubular Dropped-Waist Shift Dress',
        'category': 'womens_silhouette',
        'start_year': 1920,
        'end_year': 1929,
        'description': 'Straight boyish silhouette with waistline dropped to the hips and hemlines rising from mid-calf (1922) to knee (1926–1928).',
    },
    'flapper-cloche-bob': {
        'label': 'Short Bobbed Hair & Bell-Shaped Cloche Hat',
        'category': 'womens_hair',
        'start_year': 1922,
        'end_year': 1929,
        'description': 'Chin-length bob or shingle haircut worn under a snug, low-browed bell-shaped cloche hat.',
    },
    'marcel-wave': {
        'label': 'Deep Marcel / Finger-Wave Curls',
        'category': 'womens_hair',
        'start_year': 1920,
        'end_year': 1932,
        'description': 'Deep regular S-shaped waves pressed tightly close to the scalp.',
    },
    'padded-shoulders': {
        'label': 'Squared Padded Shoulders & Knee-Length A-Line Skirt',
        'category': 'womens_silhouette',
        'start_year': 1938,
        'end_year': 1949,
        'description': 'Broad architectural shoulder pads, tailored wartime/immediate-postwar suit jackets, and practical mid-knee hems.',
    },
    'victory-rolls': {
        'label': 'WWII Victory Rolls & Pompadour Curls',
        'category': 'womens_hair',
        'start_year': 1940,
        'end_year': 1946,
        'description': 'Rolled, pinned hair tubes framing the temples/crown alongside snoods or headscarf wraps.',
    },
    'new-look-cinched-waist': {
        'label': 'Postwar "New Look" Cinched Waist & Full Mid-Calf Skirt',
        'category': 'womens_silhouette',
        'start_year': 1947,
        'end_year': 1957,
        'description': 'Soft rounded shoulders, nipped-in corset waist, and voluminous full skirt dropping well below the knee.',
    },
    'poodle-skirt-saddle-shoes': {
        'label': '1950s Full Felt/Circle Skirt & Saddle Shoes',
        'category': 'womens_dress',
        'start_year': 1950,
        'end_year': 1959,
        'description': 'Youthful wide knee/mid-calf circle skirts paired with white ankle socks and two-tone saddle oxfords.',
    },
    'beehive-bouffant': {
        'label': 'Teased Beehive / Tall Bouffant Coiffure',
        'category': 'womens_hair',
        'start_year': 1958,
        'end_year': 1965,
        'description': 'Back-combed, hairsprayed tall crown beehive or flipped-end Jackie-Kennedy bouffant.',
    },
    'frock-coat-high-button': {
        'label': 'Men\'s High-Buttoned Victorian Frock Coat',
        'category': 'mens_dress',
        'start_year': 1860,
        'end_year': 1895,
        'description': 'Knee-length tailored coat buttoned nearly to the throat (leaving only tiny lapel V) with narrow bow/string tie.',
    },
    'mutton-chop-sideburns': {
        'label': 'Men\'s Heavy Mutton-Chop Sideburns / Burnside Whiskers',
        'category': 'mens_hair',
        'start_year': 1860,
        'end_year': 1885,
        'description': 'Full bushy side-whiskers flaring across the cheeks, often with shaved chin or linked into a mustache.',
    },
    'detachable-stiff-collar': {
        'label': 'Men\'s Detachable Starched Celluloid/Linen Collar',
        'category': 'mens_dress',
        'start_year': 1865,
        'end_year': 1925,
        'description': 'Crisp separate white stand-up, winged, or high-turnover collar fastened with brass studs to a collarless shirt.',
    },
    'handlebar-mustache': {
        'label': 'Men\'s Waxed Handlebar / Walrus Mustache',
        'category': 'mens_hair',
        'start_year': 1880,
        'end_year': 1914,
        'description': 'Clean-shaven chin paired with a sweeping waxed handlebar or thick drooping walrus mustache.',
    },
    'sack-suit-soft-collar': {
        'label': 'Men\'s Lounge/Sack Suit with Attached Soft Fold Collar',
        'category': 'mens_dress',
        'start_year': 1920,
        'end_year': 1945,
        'description': 'Single-breasted sack suit with higher trousers and soft attached shirt collar (replacing stiff celluloid collars post-WWI).',
    },
    'wide-lapel-double-breasted': {
        'label': 'Men\'s Broad-Shouldered Wide-Lapel Suit & Wide Tie',
        'category': 'mens_dress',
        'start_year': 1935,
        'end_year': 1952,
        'description': 'Double-breasted or bold-chalkstripe suit with wide peaked lapels and shorter broad silk necktie.',
    },
    'breeching-toddler-dress': {
        'label': 'Unbreeched Young Boy (Ages ~1–5) in White Dress/Kilt',
        'category': 'childrens_dress',
        'start_year': 1840,
        'end_year': 1915,
        'description': 'CRITICAL GENEALOGY TRAP: Boys under ~4–6 regularly wore white dresses/skirts before "breeching"; check center-vs-side hair part (side part often = boy, though not absolute)!',
    },
    'sailor-suit-child': {
        'label': 'Child\'s Sailor Suit / Middy Blouse',
        'category': 'childrens_dress',
        'start_year': 1870,
        'end_year': 1920,
        'description': 'Square sailor collar with stripes and whistle lanyard worn by both boys and girls.',
    },
    'studio-fringe-chair': {
        'label': 'Heavy Tasseled/Fringed Studio Posing Chair & Iron Stand',
        'category': 'studio_prop',
        'start_year': 1860,
        'end_year': 1890,
        'description': 'Victorian studio prop furniture with long bullion fringe and occasional cast-iron head/neck brace base peeking behind shoes.',
    },
    'painted-backdrop-balustrade': {
        'label': 'Painted Scenic Backdrop with Stone/Wood Balustrade',
        'category': 'studio_prop',
        'start_year': 1865,
        'end_year': 1915,
        'description': 'Canvas painted garden/parlor backdrop paired with carved pedestal column or wooden balustrade prop.',
    },
    'rustic-fence-backdrop': {
        'label': 'Studio Rustic Bark Fence / Tree Stump / Winter Backdrop',
        'category': 'studio_prop',
        'start_year': 1880,
        'end_year': 1910,
        'description': 'Outdoor illusion inside a daylight studio featuring rustic birch/bark fencing, artificial boulders, or painted woods.',
    },
    'auto-prop': {
        'label': 'Brass-Era Touring Automobile / Studio Car Cutout Prop',
        'category': 'studio_prop',
        'start_year': 1905,
        'end_year': 1925,
        'description': 'Real open-top touring car (check license plate year!) or painted studio car prop; brass headlights & hand-crank predate ~1916.',
    },
}


def cmd_fashion_date_clues(args: argparse.Namespace) -> dict[str, Any]:
    if args.list or not args.clues:
        return {
            'milestone_count': len(FASHION_MILESTONES),
            'milestones': [
                {
                    'code': k,
                    'label': v['label'],
                    'category': v['category'],
                    'date_range': f"{v['start_year']}–{v['end_year']}",
                    'description': v['description'],
                }
                for k, v in FASHION_MILESTONES.items()
            ],
        }

    raw_clues = [c.strip().lower() for c in args.clues.split(',') if c.strip()]
    if not raw_clues:
        raise ValueError('Provide at least one clue slug via --clues or pass --list.')

    matched: list[dict[str, Any]] = []
    seen: set[str] = set()
    for slug in raw_clues:
        if slug not in FASHION_MILESTONES:
            close = difflib.get_close_matches(slug, FASHION_MILESTONES.keys(), n=3, cutoff=0.4)
            hint = f' Did you mean: {", ".join(close)}?' if close else ''
            raise ValueError(f'Unknown fashion/prop clue "{slug}".{hint} Run with --list to see all {len(FASHION_MILESTONES)} slugs.')
        if slug not in seen:
            seen.add(slug)
            item = FASHION_MILESTONES[slug]
            matched.append({'code': slug, **item})

    overlap_start = max(m['start_year'] for m in matched)
    overlap_end = min(m['end_year'] for m in matched)
    union_start = min(m['start_year'] for m in matched)
    union_end = max(m['end_year'] for m in matched)

    if overlap_start <= overlap_end:
        return {
            'status': 'CONSISTENT_OVERLAP',
            'clues_evaluated': [
                {
                    'code': m['code'],
                    'label': m['label'],
                    'category': m['category'],
                    'date_range': f"{m['start_year']}–{m['end_year']}",
                    'description': m['description'],
                }
                for m in matched
            ],
            'narrowed_date_range': f'{overlap_start}–{overlap_end}',
            'narrowed_start_year': overlap_start,
            'narrowed_end_year': overlap_end,
            'narrowed_span_years': overlap_end - overlap_start,
            'unrestricted_union_range': f'{union_start}–{union_end}',
            'genealogical_caution': (
                'Rural, working-class, and elderly subjects often wore older fashions 5–10 years past urban peaks; '
                'hairstyles and children\'s clothing usually track the true photograph date more closely than formal heirloom dresses.'
            ),
        }

    # Incompatible clues detected: find specific pairwise non-overlapping pairs
    conflicts: list[dict[str, Any]] = []
    for i in range(len(matched)):
        for j in range(i + 1, len(matched)):
            a, b = matched[i], matched[j]
            if max(a['start_year'], b['start_year']) > min(a['end_year'], b['end_year']):
                gap = max(a['start_year'], b['start_year']) - min(a['end_year'], b['end_year'])
                conflicts.append({
                    'clue_a': f"{a['code']} ({a['start_year']}–{a['end_year']})",
                    'clue_b': f"{b['code']} ({b['start_year']}–{b['end_year']})",
                    'gap_years': gap,
                })

    return {
        'status': 'ANACHRONISM_OR_COPY_PHOTO_SUSPECTED',
        'clues_evaluated': [
            {
                'code': m['code'],
                'label': m['label'],
                'category': m['category'],
                'date_range': f"{m['start_year']}–{m['end_year']}",
                'description': m['description'],
            }
            for m in matched
        ],
        'narrowed_date_range': None,
        'conflicting_pairs': conflicts,
        'diagnostic_hypotheses': [
            '1. Copy photo / studio reprint: An older original portrait (or negative) was re-photographed onto a later card/mount/print.',
            '2. Multi-generational heirloom garment: Subject wore an ancestor\'s wedding dress or coat decades later — trust hairstyle, collars, and photographic paper/mount over the dress.',
            '3. Historical costume / pageant / theatrical portrait: Colonial, Victorian, or centennial dress-up worn in a modern decade.',
            '4. Misidentified silhouette: E.g., a 1950s stiff crinoline petticoat mistaken for an 1860s cage hoop, or 1940s puffed sleeves mistaken for 1895 leg-of-mutton sleeves.',
        ],
    }


# =============================================================================
# 3. GPS Family Bible & Heirloom Provenance Audit
# =============================================================================

def _parse_events_arg(raw: str | None) -> list[dict[str, Any]]:
    if not raw:
        return []
    text = raw.strip()
    if text.startswith('@'):
        file_path = text[1:]
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    else:
        data = json.loads(text)
    if not isinstance(data, list):
        raise ValueError('--events must decode to a JSON array of event objects.')
    return data


def _extract_event_year(ev: dict[str, Any], idx: int) -> int:
    if 'year' in ev and ev['year'] is not None:
        return int(ev['year'])
    date_str = str(ev.get('date', '')).strip()
    for token in date_str.replace('/', '-').split('-'):
        if len(token) == 4 and token.isdigit():
            return int(token)
    for part in date_str.split():
        cleaned = part.strip(',.;')
        if len(cleaned) == 4 and cleaned.isdigit():
            return int(cleaned)
    raise ValueError(f'Event at index {idx} lacks an integer "year" or 4-digit year in "date": {ev}')


def cmd_bible_provenance_audit(args: argparse.Namespace) -> dict[str, Any]:
    imprint_year = args.imprint_year
    if imprint_year < 1450 or imprint_year > 2026:
        raise ValueError(f'--imprint-year must be between 1450 and 2026 (got {imprint_year})')

    raw_events = _parse_events_arg(args.events)
    parsed_events: list[dict[str, Any]] = []
    for idx, ev in enumerate(raw_events):
        if not isinstance(ev, dict):
            raise ValueError(f'Event at index {idx} must be a JSON object.')
        yr = _extract_event_year(ev, idx)
        parsed_events.append({
            'index': idx + 1,
            'event_type': str(ev.get('type') or ev.get('event_type') or 'vital_event'),
            'person': str(ev.get('person') or ev.get('name') or 'Unspecified'),
            'date': str(ev.get('date') or yr),
            'year': yr,
            'handwriting': str(ev.get('handwriting') or ('uniform_single_hand' if args.same_handwriting else 'unspecified')),
            'notes': str(ev.get('notes') or ''),
        })

    if parsed_events:
        ev_years = [e['year'] for e in parsed_events]
        earliest = args.earliest_event if args.earliest_event is not None else min(ev_years)
        latest = args.latest_event if args.latest_event is not None else max(ev_years)
    else:
        if args.earliest_event is None or args.latest_event is None:
            raise ValueError('Provide --earliest-event and --latest-event (or pass --events JSON array).')
        earliest = args.earliest_event
        latest = args.latest_event

    if earliest > latest:
        raise ValueError(f'--earliest-event ({earliest}) cannot be greater than --latest-event ({latest}).')

    span_years = latest - earliest
    has_pre_imprint = earliest < imprint_year
    has_post_or_at_imprint = latest >= imprint_year
    batch_transcription = bool(args.same_handwriting and span_years > 15)

    flags: list[str] = []
    if has_pre_imprint:
        flags.append('PRE_IMPRINT_DERIVATIVE_ENTRIES_PRESENT')
    if batch_transcription:
        flags.append('BATCH_TRANSCRIPTION_DETECTED')
    elif args.same_handwriting and span_years > 5:
        flags.append('UNIFORM_HANDWRITING_SPAN_CAUTION')

    # Build Evidence Analysis Table
    evidence_table: list[dict[str, Any]] = []
    if parsed_events:
        for ev in parsed_events:
            yr = ev['year']
            if yr < imprint_year:
                delta = imprint_year - yr
                evidence_table.append({
                    'entry': f"#{ev['index']} {ev['event_type']}: {ev['person']} ({ev['date']})",
                    'year': yr,
                    'relative_to_imprint': f'{delta} year(s) BEFORE {imprint_year} imprint',
                    'source_classification': 'Authored / Derivative (retrospective family register)',
                    'information_classification': 'Secondary (unless living eyewitness transcribed own birth/marriage, still uncorroborated retrospective memory)',
                    'evidence_classification': 'Direct (if explicit relationship/date stated)',
                    'gps_tier_ceiling': 'C · Possible (B · Probable only if corroborated by independent records)',
                    'verdict': 'DERIVATIVE / SECONDARY — CANNOT be a contemporary primary record',
                    'action_required': 'Locate contemporary church baptism, civil birth/marriage/death, or census records to verify.',
                })
            elif batch_transcription:
                evidence_table.append({
                    'entry': f"#{ev['index']} {ev['event_type']}: {ev['person']} ({ev['date']})",
                    'year': yr,
                    'relative_to_imprint': f'{yr - imprint_year} year(s) on/after {imprint_year} imprint',
                    'source_classification': 'Original physical Bible page, BUT retrospective batch inscription',
                    'information_classification': 'Primary only for events near the transcription sitting (~>= ' + str(latest) + '); Secondary/memory for earlier years',
                    'evidence_classification': 'Direct',
                    'gps_tier_ceiling': 'B · Probable (pending corroboration for earlier entries)',
                    'verdict': 'BATCH_TRANSCRIPTION_DETECTED — written in one sitting at/after ' + str(latest),
                    'action_required': 'Verify ink/handwriting breaks under oblique light and corroborate pre-' + str(latest) + ' dates independently.',
                })
            else:
                evidence_table.append({
                    'entry': f"#{ev['index']} {ev['event_type']}: {ev['person']} ({ev['date']})",
                    'year': yr,
                    'relative_to_imprint': f'{yr - imprint_year} year(s) on/after {imprint_year} imprint',
                    'source_classification': 'Original (contemporary family record candidate)',
                    'information_classification': 'Primary candidate (if recorded near event by parent/witness with varying ink/handwriting)',
                    'evidence_classification': 'Direct',
                    'gps_tier_ceiling': 'B · Probable (A · Direct account once corroborated >= 1 independent primary record)',
                    'verdict': 'POTENTIALLY_CONTEMPORARY_PRIMARY — verify ink/pen variation and informant identity',
                    'action_required': 'Inspect title/New Testament colophon year, compare pen/ink shifts across entries, and corroborate via civil/parish vital records.',
                })
    else:
        if has_pre_imprint:
            pre_end = min(latest, imprint_year - 1)
            evidence_table.append({
                'entry': f'All entries dated {earliest}–{pre_end} (before {imprint_year} imprint)',
                'relative_to_imprint': f'Up to {imprint_year - earliest} year(s) BEFORE {imprint_year} imprint',
                'source_classification': 'Derivative / Authored family transcription',
                'information_classification': 'Secondary (copied from memory, oral history, or an earlier lost Bible/slip)',
                'evidence_classification': 'Direct',
                'gps_tier_ceiling': 'C · Possible (until independently corroborated)',
                'verdict': 'DERIVATIVE / SECONDARY — CANNOT be a contemporary primary record',
                'action_required': 'Treat strictly as clues; verify each pre-' + str(imprint_year) + ' event in contemporary civil, parish, or census records.',
            })
        if has_post_or_at_imprint:
            post_start = max(earliest, imprint_year)
            if batch_transcription:
                evidence_table.append({
                    'entry': f'Entries dated {post_start}–{latest} (on/after {imprint_year} imprint, uniform handwriting)',
                    'relative_to_imprint': f'{post_start - imprint_year} to {latest - imprint_year} year(s) on/after imprint',
                    'source_classification': 'Original artifact, retrospective single-sitting transcription',
                    'information_classification': 'Secondary for earlier years; Primary only near final inscription date (>= ' + str(latest) + ')',
                    'evidence_classification': 'Direct',
                    'gps_tier_ceiling': 'B · Probable (requires corroboration for earlier entries)',
                    'verdict': f'BATCH_TRANSCRIPTION_DETECTED — single hand over {span_years}-year span implies entry at/after {latest}',
                    'action_required': 'Identify the single scribe (via probate/letters/signatures) and corroborate all events prior to ' + str(latest) + '.',
                })
            else:
                evidence_table.append({
                    'entry': f'Entries dated {post_start}–{latest} (on/after {imprint_year} imprint)',
                    'relative_to_imprint': f'{post_start - imprint_year} to {latest - imprint_year} year(s) on/after imprint',
                    'source_classification': 'Original (potentially contemporary family record)',
                    'information_classification': 'Primary candidate (when recorded in shifting inks/hands as events occurred)',
                    'evidence_classification': 'Direct',
                    'gps_tier_ceiling': 'B · Probable (A · Direct account when corroborated)',
                    'verdict': 'POTENTIALLY_CONTEMPORARY_PRIMARY — confirm distinct inks/hands across decades',
                    'action_required': 'Verify New Testament title page date too, photograph page edges/pencil notes, and corroborate independently.',
                })

    summary_verdict = (
        'MIXED_PROVENANCE_AND_BATCH_TRANSCRIPTION'
        if (has_pre_imprint and batch_transcription)
        else 'BATCH_TRANSCRIPTION_DETECTED'
        if batch_transcription
        else 'MIXED_PRE_IMPRINT_AND_POST_IMPRINT'
        if (has_pre_imprint and has_post_or_at_imprint)
        else 'ALL_ENTRIES_PRE_IMPRINT_DERIVATIVE'
        if has_pre_imprint
        else 'POTENTIALLY_CONTEMPORARY_PENDING_INK_AUDIT'
    )

    return {
        'imprint_year': imprint_year,
        'earliest_event_year': earliest,
        'latest_event_year': latest,
        'total_event_span_years': span_years,
        'same_handwriting': bool(args.same_handwriting),
        'summary_verdict': summary_verdict,
        'flags': flags,
        'gps_provenance_rules_applied': [
            f'Any entry dated before the {imprint_year} imprint/publication year CANNOT be a contemporary primary record and is classified DERIVATIVE / SECONDARY.',
            'Entries dated on or after the imprint year qualify as potentially contemporary primary records ONLY when written incrementally across varying inks, nib widths, or hands.',
            f'Uniform handwriting across a >15-year span (observed: {span_years} yrs, same_handwriting={bool(args.same_handwriting)}) triggers BATCH_TRANSCRIPTION_DETECTED — proving all entries were written in one sitting at or after {latest}.',
        ],
        'evidence_analysis_table': evidence_table,
        'title_page_and_binding_checks': [
            'Inspect BOTH the Old Testament and New Testament title pages (publishers sometimes bound earlier-dated stereotype plates years later; use the LATEST date found).',
            'Check copyright notice, publisher street address, and dedication/presentation inscription date on the flyleaf.',
            'Examine tucked-in newspaper clippings, funeral cards, pressed flowers, and lockets inside the binding — always photograph them in situ before gentle archival sleeving.',
        ],
        'archival_preservation_checklist': [
            'Handle over a clean book cradle/foam wedge; never force a fragile leather spine flat on a flatbed scanner (use an overhead camera/book-edge scanner).',
            'Scan front cover, presentation flyleaf, BOTH title pages, and every family-record page (plus loose slips) at 600 DPI uncompressed TIFF/PNG.',
            'Store in a custom-fitted acid-free, lignin-free phase box at stable room temperature/humidity; NEVER use cellophane tape or PVC plastic sleeves on torn pages.',
            'Log full custodial chain (who owned the Bible from publication to present) for GPS Provenance.',
        ],
    }


# =============================================================================
# 4. Trauma-Informed Living-Elder Oral-History Interview Kit
# =============================================================================

TESTIMONY_TRIAGE_SCHEMA: list[dict[str, str]] = [
    {
        'column': '1. Direct Eyewitness',
        'definition': 'Events the interviewee personally saw, heard, signed, or lived through ("I stood on the pier...", "I helped Grandma bake...").',
        'gps_handling': 'Highest oral reliability for places, people, and lived details; exact dates/ages still require documentary verification.',
    },
    {
        'column': '2. Heard From Named Relative',
        'definition': 'Information learned directly from a specific named ancestor/relative ("My Uncle Joe told me in 1968 that...").',
        'gps_handling': 'Record the named informant, when/where they spoke, and their proximity to the event; tag CLUE_NEEDS_PRIMARY_VERIFICATION.',
    },
    {
        'column': '3. Family Lore / Guess',
        'definition': 'Unattributed legends, assumptions, or vague traditions ("They always said we were Cherokee/royalty/three brothers").',
        'gps_handling': 'Log strictly as a hypothesis to test or falsify — NEVER cite as genealogical evidence or copy into a proven tree.',
    },
]

PRESERVATION_RULES: dict[str, Any] = {
    'photo_labeling_rule': (
        'NEVER write on the back of photographs with ballpoint pen, gel pen, or Sharpie/felt-tip markers '
        '(pressure dents the emulsion and acidic ink bleeds through over time). Use a soft #2B or archival '
        'graphite pencil lightly along the outer margin on a hard smooth surface — or write only on acid-free '
        'archival sleeves/enclosures.'
    ),
    'prohibited_materials': [
        'Scotch / cellophane / masking / duct tape (yellows, embrittles, and leaves irreversible resin stains).',
        'Magnetic "peel-and-stick" self-adhesive photo albums (acidic cardboard and sticky ridges permanently fuse to prints).',
        'PVC vinyl sleeves (off-gas plasticizers that soften emulsions and turn prints sticky).',
        'Metal paperclips, staples, rubber bands (rust, tear paper, or melt into prints).',
    ],
    'digitization_standards': [
        'Scan at 600+ DPI (1200 DPI for small CDVs, tintypes, or negatives) in uncompressed TIFF or lossless PNG.',
        'Scan BOTH front AND back of every photo — backs hold studio imprints, RPPC stamp boxes, civil war tax stamps, finisher date stamps, and pencil notes.',
        'Capture physical heirlooms (samplers, Bibles, medals, silverware) with a small metric/inch scale bar and record maker\'s marks/hallmarks close up.',
        'Store master files with 3-2-1 backup and embed IPTC/XMP metadata (subject names, informant name, interview date, custodial owner) in derivative copies.',
    ],
}

INTERVIEW_FOCUS_KITS: dict[str, dict[str, Any]] = {
    'general': {
        'title': 'General Family & Community Oral History Kit',
        'trauma_and_ethics_notes': [
            'Obtain signed/recorded informed consent specifying whether the audio/video may be shared with relatives, deposited in an archive, or kept private.',
            'Ask open-ended sensory questions ("What did the kitchen smell like on Sundays?") instead of leading yes/no questions.',
            'Never correct an elder mid-story if you notice a date mismatch — let the narrative flow and gently cross-check later.',
        ],
        'open_ended_prompts': [
            'Where did your family live when you were eight or nine, and who lived on the same street or road?',
            'Who was the oldest relative you ever met in person, and what do you remember about their voice, hands, or accent?',
            'What holidays, foods, songs, or church/community events brought extended cousins together?',
            'Did anyone in the household speak another language, read a foreign-language newspaper, or receive letters from far away?',
            'Who was talked about quietly or only when the children left the room?',
            'What jobs did the adults hold over the years, and did anyone ever get hurt at work, strike, or change trades?',
            'Where were family weddings, baptisms, or funerals held, and which cemetery did your grandparents visit on Decoration Day?',
            'What family story did you hear over and over — and who was the person who told it most often?',
            'If we opened a box of your parents\' old photographs together, who is the first person you would point to?',
            'Which relatives stayed behind, moved away, or fell out of touch, and when did people last hear from them?',
        ],
        'clue_to_primary_record_map': [
            {'spoken_clue': '"Grandpa worked for the railroad / streetcar"', 'primary_records': 'US Railroad Retirement Board (RRB) pension/claim files (NARA), company employee magazines, union rosters.'},
            {'spoken_clue': '"We had a farm out by the creek / gravel road"', 'primary_records': 'County recorder deeds & mortgages, county plat atlases, Sanborn fire insurance maps (town), agricultural schedules.'},
            {'spoken_clue': '"He worked at the shoe factory / steel mill"', 'primary_records': 'City directories, WWI/WWII draft registration cards (list exact employer!), SSA Form SS-5 application.'},
            {'spoken_clue': '"Aunt Rose was buried out by the old chapel"', 'primary_records': 'Cemetery sexton lot cards (not just Find a Grave!), funeral home ledgers, state death certificates.'},
        ],
    },
    'immigration': {
        'title': 'Immigration, Port Arrival & Old-Country Village Recovery Kit',
        'trauma_and_ethics_notes': [
            'Record foreign town, province, and surname pronunciations phonetically (audio recording is essential — don\'t rely on English spelling alone!).',
            'Ask gently about fears of deportation, "paper" discrepancies, or why someone never naturalized — reassure living relatives before probing legal status.',
        ],
        'open_ended_prompts': [
            'What words, prayers, lullabies, or curses did your parents or grandparents use in their native language?',
            'What town, parish, port, or nearby big city did they say they were near when talking to neighbors from "the old country"?',
            'Which cousin, *landsman*, or sponsor already lived in America/Canada/Australia and met them or sent the steamship ticket?',
            'What did the family eat on feast days — were dishes specific to a coastal, mountain, or northern/southern region?',
            'Did anyone travel back for a visit, send money orders (*qiaopi*/postal drafts), or leave siblings behind?',
            'How was your surname spelled or pronounced before schoolteachers, bosses, or clerks changed it?',
            'Do you remember seeing naturalization papers, an alien registration card (1940 AR-2), a passport, or steamship baggage tags?',
            'Which mutual-aid lodge, church parish, synagogue *landsmanshaft*, or ethnic club did they belong to?',
            'Who came over first — a brother, father, or aunt — and how many years later did the rest of the family follow?',
            'Were there any border crossings through Canada (St. Albans) or Mexico, or ships that landed in Boston, Baltimore, Philadelphia, or Galveston instead of New York?',
        ],
        'clue_to_primary_record_map': [
            {'spoken_clue': '"He changed his name at Ellis Island"', 'primary_records': 'Original passenger manifests (recorded at foreign departure port!), post-1906 Certificate of Arrival & Naturalization C-File, 1940 AR-2 Alien Registration.'},
            {'spoken_clue': '"She always sent packages back to the village near X"', 'primary_records': '1917–1950s passport applications, Red Cross / HIAS / NARA RG 85 correspondence, church marriage banns & foreign-language newspapers.'},
            {'spoken_clue': '"They came down through Montreal / Canada"', 'primary_records': 'NARA St. Albans Canadian Border Crossing manifests (M1464/M1461) & Canadian Ocean Arrivals (RG 76).'},
            {'spoken_clue': '"He had to get his citizenship papers to keep his union/city job"', 'primary_records': 'USCIS Genealogy Program C-Files, federal/county Declarations of Intention & Petitions for Naturalization.'},
        ],
    },
    'military': {
        'title': 'Military Service, Veterans & Home-Front Oral History Kit',
        'trauma_and_ethics_notes': [
            'NEVER press veterans or survivors on combat violence, PTSD, captivity, or trauma — focus on daily life, buddies, training camps, letters, and home-front memories unless they choose to share.',
            'Offer breaks if emotion rises; remind them they control what stays on or off the record.',
        ],
        'open_ended_prompts': [
            'How did he/she enter service — drafted, volunteered with local friends, or enlisted in a specific National Guard / Territorial unit?',
            'What training camps, forts, ships, or overseas ports do you remember hearing named?',
            'What letters, V-Mail, postcards, dog tags, discharge papers, or uniform patches survived in drawers or trunks?',
            'Who were the buddies from the same unit who stayed in touch after the war, and did they hold reunions?',
            'Where was he/she living on the exact day the war ended or when discharged?',
            'Did anyone receive a veteran\'s pension, disability allowance, GI Bill housing/schooling, or a military headstone?',
            'What did the rest of the family do on the home front (rationing, factory shifts, Victory gardens, civil defense)?',
            'Did any older relative serve in an earlier war (Civil War, Spanish-American, WWI, Boer War) and attend GAR or Legion parades?',
            'Were any military papers lost in a house move, flood, or the 1973 St. Louis fire — and did he ever file a copy at the county courthouse?',
            'Which cemetery section or veterans\' organization conducted the funeral service?',
        ],
        'clue_to_primary_record_map': [
            {'spoken_clue': '"His WWII records burned in St. Louis"', 'primary_records': 'County Recorder DD-214 / discharge recordings, VA BIRLS/Cemetery claim files, WWII Draft Cards, state bonus applications, Morning Reports & hospital admission cards.'},
            {'spoken_clue': '"Grandma got a widow\'s pension after he died"', 'primary_records': 'NARA Civil War/WWI/Mexican/Spanish-American pension files (rich affidavits & marriage proofs!), state Confederate/soldier home files.'},
            {'spoken_clue': '"He served on a ship / in the Navy or Merchant Marine"', 'primary_records': 'USN muster rolls, Merchant Seamen Coast Guard files, UK ADM 188 Royal Navy continuous service.'},
        ],
    },
    'holocaust-displacement': {
        'title': 'Holocaust, Wartime Displacement & Refugee Tracing Kit',
        'trauma_and_ethics_notes': [
            'Strict trauma-informed protocol: let survivors set every boundary; do NOT ask graphic questions about camp atrocities or selections.',
            'Respect living privacy and trauma — seal sensitive testimony if requested and avoid publishing names of living searchers without explicit consent.',
            'Capture every pre-war town, street address, school, Yiddish/Polish/German/Hungarian name variant, and post-war DP camp name.',
        ],
        'open_ended_prompts': [
            'Before the war, what language was spoken at home, what street or neighborhood did the family live on, and what school did the children attend?',
            'What nicknames, Hebrew/Yiddish names, or maiden names were used inside the family?',
            'Which pre-war aunts, uncles, or cousins lived in nearby towns or had already emigrated before 1939?',
            'If the family fled east or into hiding, what towns, forests, train stations, or protective families do you remember hearing named?',
            'After liberation, which Displaced Persons (DP) camp, Red Cross shelter, orphanage, or transit city did they stay in?',
            'What newspapers (*Aufbau*, local survivor bulletins), relief agencies (JDC, HIAS, UNRRA, IRO), or restitution lawyers helped them reconnect?',
            'Did anyone submit Pages of Testimony, trace relatives through the International Tracing Service, or file postwar German/Austrian indemnification (BEG) claims?',
            'What photographs, pre-war postcards, *ketubah* fragments, or travel documents survived with a relative abroad?',
            'Who were the witnesses at postwar marriages in DP camps or newly arrived synagogues?',
            'Is there anyone still wondering what happened to a sibling or cousin last seen at a specific station or town?',
        ],
        'clue_to_primary_record_map': [
            {'spoken_clue': '"They were in a DP camp in Germany/Austria/Italy after 1945"', 'primary_records': 'Arolsen Archives (ITS) CM/1 DP registration cards, IRO care-and-maintenance files, HIAS/JDC ship lists.'},
            {'spoken_clue': '"Someone submitted a memorial page in Israel or contacted the Red Cross"', 'primary_records': 'Yad Vashem Pages of Testimony (check submitter addresses!), Magen David Adom, Red Cross / DRK Suchdienst.'},
            {'spoken_clue': '"They evacuated east into the USSR in 1941"', 'primary_records': 'Yad Vashem / Central Asia evacuation lists, Polish Anders Army / Sikorski files, ChGK Soviet commission lists.'},
        ],
    },
    'adoption-npe': {
        'title': 'Adoption, Foster Care & Misattributed Parentage (NPE) Kit',
        'trauma_and_ethics_notes': [
            'Handle identity revelations with extreme compassion and zero judgment; never out a living biological parent or surprise match without consent.',
            'Separate confirmed biological facts from adoptive/social family facts gently and protect living adoptee/donor privacy strictly.',
            'Check local/state statutory laws on original birth certificate (OBC) access and intermediary systems before making contact.',
        ],
        'open_ended_prompts': [
            'What was the earliest story you remember hearing about how you (or your parent) joined the family?',
            'Which city, hospital, maternity home, or church/agency was named on early baby books or household stories?',
            'Who was the family doctor, lawyer, pastor, or neighbor who helped arrange the placement?',
            'Were there "aunts" or "uncles" who visited privately or who weren\'t blood relatives of the adoptive parents?',
            'What physical traits, medical conditions, or sudden silences made you wonder earlier in life?',
            'Do any hospital bracelets, baby footprints, baptism certificates, or insurance policies survive from infancy?',
            'What names, towns, or occupations came up in whispered remarks among older aunts?',
            'If someone grew up in an orphanage or children\'s home, what was its exact name, religious denomination, and street?',
            'Which relatives are living today who might know the context of 1940s–1970s family moves or brief absences?',
            'What are your personal boundaries if records or DNA identify living biological half-siblings or parents?',
        ],
        'clue_to_primary_record_map': [
            {'spoken_clue': '"Born at a maternity home / St. Anne\'s / Florence Crittenton Home"', 'primary_records': 'State OBC release laws, diocesan Catholic Charities / agency non-identifying summaries, historical newspaper birth notices (pre-adoption!).'},
            {'spoken_clue': '"Raised by older sister / grandparents"', 'primary_records': '1930/1940/1950 census household shifts, school enrollment cards, Social Security SS-5 (lists parents\' names supplied by applicant!), hospital/church baptisms.'},
            {'spoken_clue': '"DNA shows an unknown surname cluster"', 'primary_records': 'Dana Leeds Method clustering (70–400 cM), WATO probability trees, reverse mirror trees in local directories & vital indexes.'},
        ],
    },
    'african-american': {
        'title': 'African American Family & Enslavement-Era Oral History Kit',
        'trauma_and_ethics_notes': [
            'Honor oral traditions with deep respect while applying GPS rigor: post-emancipation stories about plantation names, "Old Master," and family separations often encode real geographic clues.',
            'Expect surname shifts across 1865–1880 (former enslaver surnames vs. self-chosen surnames vs. father\'s surname) and verify every link across clustered households.',
        ],
        'open_ended_prompts': [
            'What county, plantation, big house, church, or "home place" did your grandparents say the oldest people came from?',
            'Did elders ever mention a surname the family used "before freedom" or a different surname used by an older brother or aunt?',
            'Which Black church (AME, CME, Baptist association), fraternal lodge (Prince Hall, Odd Fellows, Mosaic Templars), or school did the family help build?',
            'Who served in the Union Army (USCT) or joined the Great Migration north/west — and which northern city/rail line did cousins take first?',
            'Do you remember hearing about an ancestor being sold away, walking back after emancipation, or placing an ad to find family?',
            'What skills or trades (blacksmith, carpenter, midwife, laundress, sharecropper, Pullman porter) ran in the family?',
            'Where is the rural family cemetery or churchyard, and are there wooden markers, fieldstones, or funeral programs?',
            'Did anyone in the family inherit or farm "heir property" or buy land right after Reconstruction?',
            'Which relatives kept funeral programs, church anniversary booklets, or old family reunion books?',
            'Did anyone pass down stories about white neighbors or enslaving families who lived on the adjoining creek or road?',
        ],
        'clue_to_primary_record_map': [
            {'spoken_clue': '"Grandpa fought in the Civil War / was a Buffalo Soldier"', 'primary_records': 'USCT Civil War pension files (NARA — rich marriage, enslaver, and witness depositions!), Freedman\'s Bank signature cards.'},
            {'spoken_clue': '"They were separated during slavery and looked for each other"', 'primary_records': 'Freedmen\'s Bureau marriage/labor/ration registers, Last Seen newspaper ads (informationwanted.org), Southern Claims Commission.'},
            {'spoken_clue': '"Family lived near the X plantation / county"', 'primary_records': '1870 US Census (first universal naming of formerly enslaved people!), 1850/1860 Slave Schedules + enslaver probate wills & estate divisions.'},
        ],
    },
    'indigenous': {
        'title': 'Indigenous, First Nations & Boarding-School Oral History Kit',
        'trauma_and_ethics_notes': [
            'Respect Tribal Sovereignty and community data protocols: sacred stories, ceremonial details, and restricted family records belong to the Nation and family, not public publication.',
            'Approach Indian Boarding / Residential School, assimilation, and forced-removal memories with utmost sensitivity; follow survivor pacing.',
            'Maintain strict firewall against commercial DNA ethnicity percentages as "proof" of tribal citizenship.',
        ],
        'open_ended_prompts': [
            'What nation, band, clan, or traditional community did your grandparents belong to, and what traditional names (if shareable) were remembered?',
            'Which reservation, rancheria, allotment, agency, or off-reservation town did the family live near?',
            'Did any elders attend a federal Indian boarding school, mission school, or residential school (and which city/state was it in)?',
            'Which relatives kept allotment papers, BIA census roll numbers, treaty annuity receipts, or band cards?',
            'Did anyone relocate during 1950s–1960s Urban Relocation programs (Chicago, Los Angeles, Denver, Minneapolis, Oakland)?',
            'Which extended aunts, uncles, or grandparents raised children during periods of removal or hardship?',
            'What seasonal camps, waterways, or traditional gathering places appear in family memories?',
            'Were any family surnames translated into English, shortened, or assigned by an agency clerk or school superintendent?',
        ],
        'clue_to_primary_record_map': [
            {'spoken_clue': '"Grandma was sent away to boarding school in PA/KS/OK/SD"', 'primary_records': 'Carlisle Indian School Digital Resource Center, NARA RG 75 school student files, Catholic/mission school ledgers.'},
            {'spoken_clue': '"The family had an allotment or roll number"', 'primary_records': 'US BIA Indian Census Rolls (1885–1940), NARA RG 75 Heirship & Probate files, Dawes/Guion Miller/Baker rolls, LAC RG 10 / Métis Scrip (Canada).'},
        ],
    },
    'heirlooms': {
        'title': 'Physical Heirlooms, Samplers, Jewelry, Furniture & Photo-Box Audit Kit',
        'trauma_and_ethics_notes': [
            'Never clean, polish, revarnish, or repair fragile heirlooms before documenting maker\'s marks, repairs, and provenance; abrasive silver polish or glue can erase hallmarks and destroy value.',
            'Photograph every mark, tag, drawer underside, frame backing, and locket interior BEFORE separating items from storage.',
        ],
        'open_ended_prompts': [
            'Who gave you this specific object, on what occasion (wedding, funeral, house clearing), and who owned it before them?',
            'Was this piece brought from overseas in a trunk, or bought/made locally after the family settled?',
            'Do you know who stitched the sampler, carved the initials, or painted the portrait?',
            'Why was this particular object saved when other household goods were sold or discarded?',
            'Have any parts been repaired, reframed, re-engraved, or mounted later (e.g., a 1920s brooch reset from an 1870s ring)?',
            'Are there hidden compartments, backing boards behind framed prints, or notes tucked inside clock cases and Bible bindings?',
            'Who else in the extended family owns matching pieces from the same dinner set, quilt, or portrait sitting?',
        ],
        'clue_to_primary_record_map': [
            {'spoken_clue': '"Sterling silver / pewter / pocket watch with tiny stamped letters"', 'primary_records': 'British Assay Office date-letter & maker hallmarks (pinpoint exact year!), US/European silversmith directories, serial-number databases (Waltham/Elgin watch serials).'},
            {'spoken_clue': '"Hand-stitched quilt or needlework sampler with initials & date"', 'primary_records': 'Fabric/dye chemistry era, pattern publication dates, county fair/probate inventories, female academy student rolls.'},
            {'spoken_clue': '"Framed charcoal/crayon enlargement portrait"', 'primary_records': '1880–1925 solar enlargement / crayon portrait over faint original CDV/tintype — inspect frame backing for original receipt or penciled studio order!'},
            {'spoken_clue': '"Family wedding dress, uniform, or christening gown"', 'primary_records': 'Fabric weave, hook-and-eye/zipper patents (metal zippers post-1917/1930s), tailor woven labels with city-directory addresses.'},
        ],
    },
}


def cmd_interview_kit(args: argparse.Namespace) -> dict[str, Any]:
    focus = args.focus.strip().lower()
    if focus not in INTERVIEW_FOCUS_KITS:
        raise ValueError(f'Unknown focus "{focus}". Valid options: {", ".join(INTERVIEW_FOCUS_KITS.keys())}')

    kit = INTERVIEW_FOCUS_KITS[focus]
    return {
        'focus': focus,
        'title': kit['title'],
        'testimony_triage_framework': {
            'rule': (
                'Separate EVERY spoken statement into one of three provenance columns during note-taking and '
                'transcription. Only Column 1 approaches primary oral evidence; Columns 2 and 3 require independent '
                'documentary proof.'
            ),
            'columns': TESTIMONY_TRIAGE_SCHEMA,
        },
        'trauma_and_ethics_safeguards': kit['trauma_and_ethics_notes'],
        'open_ended_prompts': kit['open_ended_prompts'],
        'clue_to_primary_record_verification_mapper': kit['clue_to_primary_record_map'],
        'physical_heirloom_and_photo_preservation_rules': PRESERVATION_RULES,
        'session_metadata_checklist': [
            'Full name, birth year, and relationship of interviewee (plus any living-privacy embargo instructions).',
            'Name of interviewer, recording date, location, and recording device/file format.',
            'Exact custodial provenance of any photos or heirlooms discussed during the session.',
            'Phonetic transcription + audio timestamp for every foreign place name or surname.',
        ],
    }


# =============================================================================
# CLI Entrypoint
# =============================================================================

def main() -> None:
    parser = argparse.ArgumentParser(
        description='Oral History, Heirloom Provenance & Historical Photo Dating CLI (stdlib-only)'
    )
    sub = parser.add_subparsers(dest='command', required=True)

    # 1. date-photo-format
    p_fmt = sub.add_parser(
        'date-photo-format',
        help='Deterministic dating across 11 heirloom photo formats, Civil War tax stamps, mount styles & RPPC stamp boxes',
    )
    p_fmt.add_argument(
        '--format',
        default='list',
        choices=list(PHOTO_FORMATS.keys()) + ['list'],
        help='Photo format code (or "list" to show all formats, mount styles, and stamp boxes)',
    )
    p_fmt.add_argument(
        '--stamp-box',
        default=None,
        help='Optional RPPC stamp box / back code (AZO-4UP, AZO-2UP2DOWN, AZO-SQUARES, VELOX, KRUXO, CYKO, EKKO, ARTURA, DOPS, UNDIVIDED-BACK, DIVIDED-BACK)',
    )
    p_fmt.add_argument(
        '--tax-stamp',
        action='store_true',
        help='Flag presence of US Civil War Sun-Picture Revenue Tax Stamp (Aug 1, 1864 – Aug 1, 1866)',
    )
    p_fmt.add_argument(
        '--mount-style',
        default=None,
        choices=list(MOUNT_STYLES.keys()),
        help='Optional Cabinet Card / CDV mount style',
    )
    p_fmt.add_argument(
        '--apparent-age',
        type=int,
        default=None,
        help='Optional estimated apparent age of subject to compute ±3–5 yr birth-year search window',
    )
    p_fmt.add_argument('--output', default=None, help='Optional UTF-8 JSON output file path')

    # 2. fashion-date-clues
    p_fas = sub.add_parser(
        'fashion-date-clues',
        help='Narrow photo dates via 30+ historical fashion, hair & studio-prop milestones and detect anachronisms',
    )
    p_fas.add_argument(
        '--clues',
        default='',
        help='Comma-separated list of fashion/hair/prop clue slugs (e.g. "leg-of-mutton-sleeves,high-boned-collar")',
    )
    p_fas.add_argument('--list', action='store_true', help='List all available fashion, hair & studio-prop clue slugs')
    p_fas.add_argument('--output', default=None, help='Optional UTF-8 JSON output file path')

    # 3. bible-provenance-audit
    p_bib = sub.add_parser(
        'bible-provenance-audit',
        help='Audit Family Bible & heirloom entries against imprint year and >15-year single-handwriting batch copying',
    )
    p_bib.add_argument('--imprint-year', type=int, required=True, help='Bible title-page / publication imprint year (e.g. 1882)')
    p_bib.add_argument('--earliest-event', type=int, default=None, help='Earliest vital event year recorded (e.g. 1848)')
    p_bib.add_argument('--latest-event', type=int, default=None, help='Latest vital event year recorded (e.g. 1912)')
    p_bib.add_argument(
        '--events',
        default='',
        help='Optional JSON array of event dicts (or @file.json) for row-by-row Evidence Analysis table',
    )
    p_bib.add_argument(
        '--same-handwriting',
        action='store_true',
        help='Flag that all entries appear written in the same handwriting and ink',
    )
    p_bib.add_argument('--output', default=None, help='Optional UTF-8 JSON output file path')

    # 4. interview-kit
    p_int = sub.add_parser(
        'interview-kit',
        help='Generate trauma-informed living-elder oral-history interview kit & heirloom preservation protocol',
    )
    p_int.add_argument(
        '--focus',
        default='general',
        choices=list(INTERVIEW_FOCUS_KITS.keys()),
        help='Interview focus domain (default: general)',
    )
    p_int.add_argument('--output', default=None, help='Optional UTF-8 JSON output file path')

    args = parser.parse_args()
    try:
        if args.command == 'date-photo-format':
            data = cmd_date_photo_format(args)
        elif args.command == 'fashion-date-clues':
            data = cmd_fashion_date_clues(args)
        elif args.command == 'bible-provenance-audit':
            data = cmd_bible_provenance_audit(args)
        elif args.command == 'interview-kit':
            data = cmd_interview_kit(args)
        else:
            raise ValueError(f'Unknown command {args.command}')
        write_output(data, args.output)
    except Exception as exc:
        print(f'Error: {exc}', file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
