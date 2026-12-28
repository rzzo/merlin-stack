---
name: "genealogy-research"
description: "Use when conducting or organizing genealogical research, verifying ancestor identities and relationships, transcribing historical handwriting, searching regional, military, newspaper, and cemetery archives, validating or exporting GEDCOM 5.5.1 trees, logging negative archival searches, or designing evidence-first family trees and offline HTML atlases."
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

## Bundled Specialist CLIs

Load only the specialist tool and guide needed for the current research step. These 11 standard-library CLIs are pinned to the audited upstream commit; see [provenance](references/upstream-cuth/PROVENANCE.md), [upstream LICENSE](references/upstream-cuth/LICENSE), and [upstream NOTICE](references/upstream-cuth/NOTICE). Run `python3 <script> --help` or `python3 <script> <subcommand> --help` for exact flags; many commands require `--output`. Write outputs to the research workspace, not into the skill folder.

| Script | Purpose | Key subcommands | Guide |
| --- | --- | --- | --- |
| `scripts/upstream-cuth/ulster_scots_cli.py` | Search Ulster and Irish wills, deeds, and graves | `proni-wills`, `irish-deeds`, `historic-graves`, `igp-scan` | [Ulster-Scots](references/upstream-cuth/guides/ulster-scots-genealogy.md) |
| `scripts/upstream-cuth/irish_all32_cli.py` | Research all 32 Irish counties, place hierarchies, and name variants | `historicgraves`, `ia-irish`, `wikidata-irish-places`, `decode-irish-hierarchy`, `expand-irish-names`, `route-all32` | [Ireland](references/upstream-cuth/guides/irish-catholic-and-all-ireland-32-county-genealogy.md) |
| `scripts/upstream-cuth/military_records_cli.py` | Find military and pension records and reconstruct records lost to archive fires | `nara-search`, `ia-military`, `fire-reconstruction-plan`, `draft-eligibility`, `va-master-and-wwi-ny`, `state-military-archives` | [Military](references/upstream-cuth/guides/military-service-and-pension-forensics.md) |
| `scripts/upstream-cuth/newspaper_mining_cli.py` | Generate OCR-tolerant newspaper queries and extract obituary clues | `ocr-fuzz-query`, `loc-chronam`, `ia-newspapers`, `open-oni-news`, `extract-obituary-clues` | [Newspapers](references/upstream-cuth/guides/historic-newspaper-ocr-and-obituary-mining.md) |
| `scripts/upstream-cuth/land_probate_cli.py` | Search city directories and maps, map associates, and plan probate research | `ia-directories`, `sanborn-maps`, `fan-matrix`, `probate-playbook`, `heir-devolution` | [Land and probate](references/upstream-cuth/guides/land-probate-and-fan-club-archaeology.md) |
| `scripts/upstream-cuth/us_colonial_states_cli.py` | Check US state and colonial record availability and search local archives | `state-vital-and-census`, `nara-colonial-states`, `ia-us-local`, `soundex-and-miracode` | [US states](references/upstream-cuth/guides/colonial-american-and-us-state-records.md) |
| `scripts/upstream-cuth/commonwealth_cli.py` | Route Canadian, Australian, and New Zealand research and search digitized collections | `commonwealth-route`, `ia-commonwealth`, `uk-gazette-commonwealth`, `wikidata-commonwealth`, `privacy-window` | [Commonwealth](references/upstream-cuth/guides/canadian-australian-nz-commonwealth-genealogy.md) |
| `scripts/upstream-cuth/migration_corridors_cli.py` | Trace passenger lists, border crossings, and migration routes | `nara-passengers`, `ia-shipping`, `manifest-columns`, `decode-ins-stamp`, `corridor-router` | [Migration](references/upstream-cuth/guides/migration-ship-manifests-and-border-crossings.md) |
| `scripts/upstream-cuth/family_tree_cli.py` | Build Ahnentafel HTML trees and animated migration maps from JSON; rank weak links | `audit`, `audit-bottlenecks`, `build-html`, `build-migration-map`, `export-gedcom`, `verify-privacy` | [Trees and migration maps](references/upstream-cuth/guides/interactive-family-tree-builder.md) |
| `scripts/upstream-cuth/photo_heirloom_cli.py` | Date photographs from described physical features, audit heirlooms, and prepare oral-history interviews | `date-photo-format`, `fashion-date-clues`, `bible-provenance-audit`, `interview-kit` | [Photos and oral history](references/upstream-cuth/guides/oral-history-heirloom-and-photo-dating.md) |
| `scripts/upstream-cuth/cemetery_forensics_cli.py` | Search burial records, calculate dates from headstones, and decode epitaphs | `historicgraves`, `archive-cemetery`, `tombstone-calc`, `decode-epitaph`, `cemetery-escalation` | [Cemeteries](references/upstream-cuth/guides/cemetery-headstone-and-burial-forensics.md) |

Treat specialist search results as leads until the primary record is checked. A successful HTTP response does not prove that results are relevant or complete; run a positive control for zero-hit searches. Some regional archives are documented browser-only portals rather than live APIs.

## Additional Archive and Document Review Tools

Use these when the existing tools do not cover the task. See the [usage guide](references/upstream-ethical/guide.md) and [provenance](references/upstream-ethical/PROVENANCE.md). State defaults to the private genealogy workspace; `--workspace` overrides it. Put global options before the subcommand.

| Script | Purpose |
| --- | --- |
| `scripts/upstream-ethical/loc_mirrors_cli.py` | Harvard AmericanStories newspaper OCR, Sanborn maps on AWS, and Internet Archive copies of Library of Congress material |
| `scripts/upstream-ethical/govinfo_nypl_cli.py` | GovInfo federal publications and NYPL Digital Collections searches |
| `scripts/upstream-ethical/blind_transcription.py` | Prepare a metadata-free image for an independent second transcription and compare the two readings |
| `scripts/upstream-ethical/handwriting_queue.py` | Queue uncertain handwriting with neutral word and line crops for visual review |
| `scripts/upstream-ethical/scan_cleanup.py` | Create separate cleanup or OCR derivatives; transcribe from the original or neutral crops |

### Mandatory Final Gate for Specialist Trees and Exports

Any HTML tree, migration map, or GEDCOM output **MUST** pass the stricter living-person name redaction check (`verify-privacy --strict-hide-names`) **and** the canonical GEDCOM privacy and pointer checks before sharing. Apply the same privacy rules to other specialist outputs containing personal data. Keep all intermediate files local.

1. Keep the canonical UTF-8 GEDCOM 5.5.1 file as the source of truth. Validate it with `python3 scripts/gedcom_tool.py validate family.ged --summary` and fix every error. If a specialist GEDCOM export is proposed for sharing, also run the same canonical validation on that exported file; never overwrite the canonical file with it.
2. Apply the canonical 110-year privacy rule to every person, including people marked restricted and people with unknown birth dates who may be living. The specialist tree builder retains living names by default and uses a different age threshold, so its default redaction is not sufficient.
3. Before building specialist HTML or GEDCOM, replace each protected person's name, surname, and identifying details in a separate input copy with generic placeholders, and remove that person's events, coordinates, and migration arcs. Scrub references to protected people from other records, notes, titles, and labels. Set `link_to_child_proven` explicitly for every relationship; the specialist builder otherwise defaults omitted values to proven.
4. Run the following check on each final `.html` or `.ged` file. `--source-tree` must be the **original, unredacted** JSON tree in the specialist `people` format, marking every canonically protected person as `"living": true`. Keep this input and the verification report private.

```bash
python3 scripts/upstream-cuth/family_tree_cli.py verify-privacy \
  --exported /path/to/export.html --source-tree /path/to/original-tree.json \
  --strict-hide-names --output /path/to/private-privacy-check.json
```

5. Inspect the final file, including embedded JSON, for protected names, aliases, and details. The specialist verifier only compares names when `--source-tree` is supplied, and canonical `validate` reports living-person counts without by itself failing on their presence. If any check fails or any protected data remains, do not share the file; rebuild it or use the canonical `scripts/build_atlas.py` or redacted `scripts/gedcom_tool.py` export/bundle instead. Never use `--include-living` for shared output. Repeat the checks after any change, and share only with the user's explicit approval.

## Attribution & License

Released under **Apache-2.0** (see `LICENSE` and `NOTICE`). Synthesizes public work from Jacob Cuthbertson (`@ItsCuthulhu` / `ItIsCuthNotCup/genealogy-agent-skills`, Apache-2.0), `wiltodelta/genealogy-research-skill` (MIT, including anti-trap rules adapted from Denis Shiryaev's `ex-ussr-kinship-research`, MIT), Rodrigo Braz (`rfsbraz/genealogy-agent-skills`, MIT), and UI/presentation patterns compiled by `@danmunz` and Tyler Beauchamp (`@TylerJBeauchamp`). The European archives directory (`references/european-digital-archives.md`) is compiled from Kenneth R. Marks / The Ancestor Hunt.

The bundled specialist CLIs and their guides are unmodified copies from Jacob Cuthbertson's repository at commit `651517d`; see [references/upstream-cuth/PROVENANCE.md](references/upstream-cuth/PROVENANCE.md).

Additional archive and document review tools are adapted from `starl3xx/ethical-genealogy-agent-kit` (MIT, commit `30c3b2107a5716f774829b099ccde2a21cf7419a`); see [provenance](references/upstream-ethical/PROVENANCE.md) and [third-party notices](THIRD_PARTY_NOTICES).
