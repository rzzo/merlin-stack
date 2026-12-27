---
name: genealogy-research
description: >-
  Use when conducting or organizing genealogical research, verifying ancestor
  identities and relationships, transcribing historical handwriting, validating
  or exporting GEDCOM 5.5.1 trees, logging negative archival searches, or
  designing evidence-first family trees and offline HTML atlases.
license: Apache-2.0
---

# Genealogy Research

Evidence-first, Genealogical Proof Standard (GPS) workflow for multi-archive family-history research, diplomatic handwriting reading, GEDCOM 5.5.1 validation and privacy isolation, and proof-forward presentation.

Reference doc: [docs/research/genealogy/genealogy-research.md](https://github.com/rzzo/merlin-stack/blob/master/docs/research/genealogy/genealogy-research.md)

## Core GPS Research Workflow

1. **Start with one bounded question and exhaust home-country records first.**
   - Pull federal/state censuses, civil vital indexes, naturalization petitions, draft cards, ship manifests, and city directories before jumping overseas.
   - Trace **all emigrant siblings**, not just the direct ancestor — a sibling's death certificate, marriage license, or census schedule frequently reveals the exact origin village and mother's maiden name.
2. **Reverse-engineer surnames and expand record classes before searching.**
   - Generate phonetic, Americanized, and regional-dialect surname variants with `scripts/surname_variants.py` before querying any archive.
   - Never assume records were destroyed; escalate across civil, parish, probate/wills, land deeds, tax/valuation rolls, military conscription books, newspapers, gazettes, and directories.
3. **Separate mentions from people and record observations before conclusions.**
   - Every record occurrence starts as an unlinked *mention* with a source, exact locator, literal text, and field-level uncertainty.
   - Read the primary scan whenever accessible; an index row, OCR snippet, or user tree is a locator, never final proof.
   - Keep identity merges reversible; never overwrite raw values with guesses.
4. **Grade every link on the A–D confidence scale (primary scale).**
   - **`A · Direct account`** — Primary record directly naming the relationship, corroborated across at least two independent sources (different independence groups).
   - **`B · Probable`** — Strong multi-point convergence (names, ages, exact locality, witnesses, siblings) with minor residual verification room.
   - **`C · Possible`** — Plausible lead from a compilation, indirect clue, naming cluster, or single record with a minor date/spelling discrepancy.
   - **`D · Unresolved`** — Material conflict or missing documentary bridge; keep competing hypotheses separated and state what single record would resolve them.
5. **Log negative searches honestly.**
   - Record archive, call number/collection, years, roles indexed, name variants tried, control query, and outcome (`no_match` ≠ absence). Run a positive control query and check role coverage before trusting a zero-hit search.
6. **Fan out high-volume reading in small parallel waves (agent-agnostic).**
   - When your environment supports subagents or parallel workers, use small waves of 2–4 lightweight workers for bulk keyword scanning, card harvesting, and single-family trail checks, writing structured JSON/notes to disk.
   - Reserve primary reasoning for cross-record conflict resolution, homonym separation, exclusion logic, and GPS proof synthesis. Avoid massive simultaneous bursts that hit rate limits.
7. **Report clearly with a plain progress card.**
   - End research updates with: **Finding**, **Why** (with exact citations), **Still uncertain**, and **Next step**. Never omit a material conflict to keep a summary short.

## Strict Guardrails

- **Living-person privacy ON by default (110-year rule):** Never publish or expose names, birth dates, places, notes, or media of living or potentially living people (anyone marked `RESN privacy` / living, or anyone without a death/burial record born fewer than 110 years ago). Keep redaction enabled on all exports and atlases unless working strictly locally.
- **No fabrication or folklore:** Reject unsourced noble/royal jumps, debunked myths, and index glitches (such as an archive name misfiled as a parent). Never invent a citation, source, or tool result.
- **Respect access controls and permission scopes:** Never bypass CAPTCHAs, bot checks, or logins — log the exact unreachable call number/URL as a next step. Keep separate explicit user approvals before messaging people, paying fees, uploading data/DNA, or publishing trees.

## Reference Guides (Progressive Disclosure)

Load only the reference file needed for the current step:

| Need | Reference |
| --- | --- |
| Open European/UK/IA APIs, 15 brick-wall playbooks, and exact CLI flags | [references/open-archives-and-playbooks.md](references/open-archives-and-playbooks.md) |
| European national, state, church, and newspaper archives across 29 countries + Pan-European portals | [references/european-digital-archives.md](references/european-digital-archives.md) |
| Evidence chain, mentions vs. people, claim statuses, search outcomes, permission scopes, progress card | [references/evidence-model.md](references/evidence-model.md) |
| 4-method diplomatic handwriting reading, uncertainty markers, frame-vs-folio rule | [references/handwriting-reading.md](references/handwriting-reading.md) |
| GEDCOM 5.5.1 validation, independence groups, rejected-match registry, negative-search checks, media manifests, 110-year privacy | [references/gedcom-and-privacy.md](references/gedcom-and-privacy.md) |
| Proof-forward tree UI, connector grammar, multi-view layouts, person dossiers, Leads/Mystery/Contradiction cards, A4 print & palettes | [references/presentation-and-atlas-ui.md](references/presentation-and-atlas-ui.md) |

## Bundled Standard-Library CLIs (`scripts/`)

All scripts use the Python 3 standard library only (zero third-party packages):

| Script | Purpose | Quick Example |
| --- | --- | --- |
| `scripts/surname_variants.py` | Generate phonetic/dialect surname variants (`variants`) and archive routing (`route`) | `python3 scripts/surname_variants.py variants --surname "Cuthbertson" --origin scots-ulster --output /tmp/variants.json` |
| `scripts/us_vital_census_cli.py` | Query NARA 1950 US Census (`census1950`), download IIIF scans (`iiif-download`), or binary-search local alphabetical vital-index PDFs (`pdf-bsearch`) | `python3 scripts/us_vital_census_cli.py census1950 --state PA --county Philadelphia --name "Doe" --limit 10 --output /tmp/c1950.json` |
| `scripts/open_archives_cli.py` | Query OpenArchieven.nl (`openarch`), UK Gazettes (`uk-gazette`), Internet Archive full-text (`ia-fulltext`) & reverse street-address OCR (`ia-address`), Europeana (`europeana`), and Wikidata (`wikidata`) | `python3 scripts/open_archives_cli.py ia-address --number "5745" --street "Vine" --city "Philadelphia" --limit 10 --output /tmp/addr.json` |
| `scripts/gedcom_tool.py` | Validate GEDCOM 5.5.1 (`validate`), build/verify SHA-256+MD5 media manifests (`manifest`, `verify-manifest`), export/bundle with 110-year living redaction (`export`, `bundle`), convert Julian/Gregorian dates (`calendar`), and log negative searches (`research-log`) | `python3 scripts/gedcom_tool.py validate family.ged --summary` |
| `scripts/build_atlas.py` | Build a self-contained offline HTML family atlas with strict CSP/DOM construction and default 110-year living-person redaction | `python3 scripts/build_atlas.py family.ged --out atlas.html --title "Family Atlas"` |

## Attribution & License

Released under **Apache-2.0** (see `LICENSE` and `NOTICE`). Synthesizes public work from Jacob Cuthbertson (`@ItsCuthulhu` / `ItIsCuthNotCup/genealogy-agent-skills`, Apache-2.0), `wiltodelta/genealogy-research-skill` (MIT, including anti-trap rules adapted from Denis Shiryaev's `ex-ussr-kinship-research`, MIT), Rodrigo Braz (`rfsbraz/genealogy-agent-skills`, MIT), and UI/presentation patterns compiled by `@danmunz` and Tyler Beauchamp (`@TylerJBeauchamp`). The European archives directory (`references/european-digital-archives.md`) is compiled from Kenneth R. Marks / The Ancestor Hunt.
