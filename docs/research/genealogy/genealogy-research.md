# Genealogy Research — Unified Agent Skill

- **Sources:**
  - [ItIsCuthNotCup/genealogy-agent-skills](https://github.com/ItIsCuthNotCup/genealogy-agent-skills) (commit `45d0ff8`, Apache-2.0) — Jacob Cuthbertson (`@ItsCuthulhu`)
  - [wiltodelta/genealogy-research-skill](https://github.com/wiltodelta/genealogy-research-skill) (commit `71031799e4f2d1f328909327b9b2cbb97452aa26`, MIT; includes anti-trap verification rules adapted from Denis Shiryaev's [ex-ussr-kinship-research](https://github.com/DenisSergeevitch/ex-ussr-kinship-research), MIT) — wiltodelta & contributors
  - [rfsbraz/genealogy-agent-skills](https://github.com/rfsbraz/genealogy-agent-skills) (commit `351f9b4fce78867491481b3abbfd055110e9aaf9`, MIT) — Rodrigo Braz
  - [Family Tree Design Inspiration Gallery](https://claude.ai/artifact/RahqtSsT2xMoRWbK4c59yt) — `@danmunz` (featuring interactive tree, document viewer, and timeline concepts by Tyler Beauchamp / `@TylerJBeauchamp`)
  - [95 European Digital Archives for Free Genealogy Records](https://theancestorhunt.com/blog/95-european-digital-archives-for-free-genealogy-records/) — Kenneth R. Marks, The Ancestor Hunt (Dec 26, 2026); directory source for `references/european-digital-archives.md`
- **Unified skill license:** Apache-2.0 (preserving all upstream Apache-2.0 `NOTICE` and MIT copyright/license notices in `skills/research/genealogy-research/LICENSE` and `NOTICE`)
- **Date added:** 2026-12-26
- **Skill:** `skills/research/genealogy-research/SKILL.md`

## Summary

Synthesizes four public genealogy research and presentation sources into one agent-agnostic, evidence-first skill covering the Genealogical Proof Standard (GPS), open archival APIs, diplomatic handwriting reading, GEDCOM 5.5.1 validation with 110-year living-person privacy isolation, and proof-forward family atlas UI patterns.
All bundled Python utilities use only the Python 3 standard library and exclude region-locked, third-party-dependency, and external-CA scripts.

## Architecture & Synthesis Overview

| Source | Included in `genealogy-research` | Intentionally Excluded |
| --- | --- | --- |
| `ItIsCuthNotCup/genealogy-agent-skills` (`45d0ff8`) | GPS protocol with A–D confidence grading, negative-search logging, parallel worker fan-out, anti-hallucination guardrails, 15 brick-wall playbooks, open archival APIs, and stdlib CLIs (`surname_variants.py`, `us_vital_census_cli.py`, `open_archives_cli.py`). | Region-specific `italian-state-archives-genealogy` and `ulster-scots-genealogy` skills. |
| `rfsbraz/genealogy-agent-skills` (`351f9b4`) | Evidence chain (`source → citation → observation → conclusion → relationship`), mention-vs-person separation, reversible merges, 6 claim statuses, 6 search outcomes (`no_match` ≠ absence), 4 separate permission scopes, plain progress card, and 4-method diplomatic handwriting reading + frame-vs-folio rule. | 27-skill coordinator, Portugal-specific guide, Pillow packet scripts, and CI/eval harnesses. |
| `wiltodelta/genealogy-research-skill` (`7103179`) | GEDCOM 5.5.1 validation, independence-group rule, rejected-match registry, negative-search role-coverage/control-query checks, SHA-256/MD5 media manifests, 110-year living-person redaction, and trimmed standalone stdlib `gedcom_tool.py` + `build_atlas.py`. | `gwar.py`, Russian CA `.pem` certs, `frontier_crawler.py`, `restore_photos.py`, `maintain.sh`, Pillow dependency, and ex-USSR installer/regional scripts. |
| `@danmunz` gallery + Tyler Beauchamp | 5-level connector proof grammar, downstream dashed-border propagation, build-time truth-downgrade guard, sibling-inclusive fan chart, pedigree generation completeness rulers (`G4 · 8/8`), timeline/map year scrubber (solid vs. dashed moves), monograph dossiers with plain-English document callouts and uncertainties before transcription, Leads tab + Mystery & Contradiction (`old → new → why`) cards, A4 print heirloom layout, and warm paper palettes. | Raw screenshots and video clips (referenced via source link only). |

note: The unified skill uses progressive disclosure — a concise `SKILL.md` routes to six focused files under `references/` and five standalone stdlib CLIs under `scripts/`.

note: `references/european-digital-archives.md` lists 97 direct official archive URLs grouped into Pan-European portals and 29 countries (Austria through the United Kingdom), with a short coverage note and access caveats (registration, membership, paid images) for each. Directory source: Kenneth R. Marks / The Ancestor Hunt.

## Step-by-Step Workflow

1. **Exhaust home-country records & trace emigrant siblings:** Pull federal/state censuses, civil vital indexes, naturalization records, draft cards, ship manifests, and city directories for the direct ancestor *and* all siblings before jumping overseas.
2. **Generate surname variants & expand record classes:** Run `scripts/surname_variants.py variants` before searching; escalate across civil, parish, probate, land deeds, tax/valuation rolls, military conscription books, gazettes, and directories.
3. **Extract cited observations as unlinked mentions:** Read primary scans (never treat OCR or indexes as proof). For difficult handwriting, apply the 4-method diplomatic reading protocol (A: stroke analysis, B: same-hand exemplars, C: whole-line sequence, D: context decoding) in isolated contexts with `[word?]`, `[a / b]`, `[illegible]` markers and never enhance contrast.
4. **Grade links on the A–D scale & track claim statuses:**
   - **A · Direct account** (`supported`) — primary record corroborated across ≥ 2 distinct independence groups.
   - **B · Probable** (`source_supported`) — strong multi-point convergence with minor residual verification room.
   - **C · Possible** (`provisional`) — plausible indirect lead or single record with minor discrepancy.
   - **D · Unresolved** (`unresolved`) — material conflict or missing bridge; log disproven namesakes as `rejected` in the rejected-match registry.
5. **Validate canonical GEDCOM 5.5.1 & verify media:** Run `scripts/gedcom_tool.py validate` (pointers, chronology, homonyms, independence groups, living-person audit) and `manifest` / `verify-manifest` (SHA-256 + MD5). Log negative searches with `research-log` after checking role coverage and running a positive control query.
6. **Build proof-forward outputs with 110-year privacy isolation:** Generate an offline CSP-protected HTML atlas via `scripts/build_atlas.py` (living-person redaction ON by default) and present findings with the plain progress card (**Finding / Why / Still uncertain / Next step**).

## Bundled CLI Reference

note: Upstream README typos in `ItIsCuthNotCup/genealogy-agent-skills` were corrected below to match the actual `argparse` definitions: use the `variants` subcommand, `--origin scots-ulster`, the `census1950` subcommand, and `--surname` (not `--name`) on `surname_variants.py` and `pdf-bsearch`.

```bash
# 1. Surname variants & archive routing
python3 scripts/surname_variants.py variants --surname "Cuthbertson" --origin scots-ulster --output /tmp/variants.json
python3 scripts/surname_variants.py route --surname "Calderaro" --origin italian --region "Sicily" --output /tmp/route.json

# 2. US 1950 Census API, IIIF scan download, & alphabetical PDF binary search
python3 scripts/us_vital_census_cli.py census1950 --state PA --county Philadelphia --name "Doe" --limit 10 --output /tmp/c1950.json
python3 scripts/us_vital_census_cli.py iiif-download --image "<nara-path>" --output-jpg /tmp/scan.jpg --output /tmp/meta.json
python3 scripts/us_vital_census_cli.py pdf-bsearch --pdf /path/to/index.pdf --surname "Calderaro" --window 2 --output /tmp/hit.json

# 3. Open European/UK/IA APIs (1 req/s rate limit)
python3 scripts/open_archives_cli.py openarch --name "Keukelaere" --place "Hoek" --limit 10 --output /tmp/oa.json
python3 scripts/open_archives_cli.py uk-gazette --query "Cuthbertson Fermanagh" --edition Belfast --limit 15 --output /tmp/gz.json
python3 scripts/open_archives_cli.py ia-fulltext --query '"Drumlongfield" Cuthbertson' --limit 10 --output /tmp/ia.json
python3 scripts/open_archives_cli.py ia-address --number "5745" --street "Vine" --city "Philadelphia" --limit 10 --output /tmp/addr.json
python3 scripts/open_archives_cli.py europeana --query "Cuthbertson" --limit 15 --output /tmp/eu.json
python3 scripts/open_archives_cli.py wikidata --entity "Drumlongfield" --limit 5 --output /tmp/wd.json

# 4. GEDCOM 5.5.1 validation, Julian/Gregorian conversion, media manifests, & research log
python3 scripts/gedcom_tool.py validate family.ged --summary
python3 scripts/gedcom_tool.py calendar 1899-03-01 --to gregorian
python3 scripts/gedcom_tool.py manifest path/to/media --out media-manifest.json
python3 scripts/gedcom_tool.py verify-manifest media-manifest.json --media-dir path/to/media
python3 scripts/gedcom_tool.py research-log rlog.json --archive "County Archive" --call-number "Vol. 1" --years "1880-1900" --roles-indexed "child,parents" --control-query "Doe 1880" --outcome no_match

# 5. Offline HTML atlas (CSP + 110-year living-person redaction ON by default)
python3 scripts/build_atlas.py family.ged --title "Family History Atlas" --lang en --out atlas.html
```

## Gotchas

- **Independence-group inflation:** A parish scan, its online index row, a mirror site, and four user trees copying it equal **1 source**, not 6. Declare `1 NOTE Independence-Group: <id>` on `0 @S...@ SOUR` records.
- **`no_match` is not absence:** Always verify which roles an index transcribes and run a positive control query in the same collection/year before trusting zero hits.
- **OpenArchieven.nl `--place` split:** Putting a town inside `--name` returns 0 results; always pass `--place` separately.
- **Never enhance handwriting contrast:** Contrast/sharpening turns JPEG blocks into fake pen strokes; always read neutral original pixels and keep viewer frame numbers separate from printed archival folios.
- **Living-person privacy:** Never pass `--include-living` to `gedcom_tool.py` or `build_atlas.py` for any shared or public output.
- **Separate permission scopes:** Read-only research never implies approval to message people, pay archive fees, upload DNA/GEDCOMs, or publish trees.

## Related

- [`skills/research/genealogy-research/SKILL.md`](https://github.com/rzzo/merlin-stack/blob/master/skills/research/genealogy-research/SKILL.md)
- [`skills/research/genealogy-research/NOTICE`](https://github.com/rzzo/merlin-stack/blob/master/skills/research/genealogy-research/NOTICE)
