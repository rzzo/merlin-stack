# Open Archives, Unconventional APIs & 15 Brick-Wall Playbooks

When standard civil and church vital indexes stall, combine surname reverse-engineering, US vital/census bridging, wide-open archival APIs, and indirect record classes.

## 1. Open Archival APIs (`scripts/open_archives_cli.py`)

1. **OpenArchieven.nl (`openarch`)** — 260M+ Dutch, Flemish/Belgian, and Lower-Rhineland DTB (*Doop / Trouwen / Begraven*) and civil records back to the late 1500s.
   - **Rule:** Always pass the town via `--place` separately from `--name`. Putting the town inside `--name` returns zero hits.
2. **Official UK Gazettes (`uk-gazette`)** — Live JSON search across the **London, Edinburgh, and Belfast Gazettes (1665–present)** for statutory probate creditor notices (listing exact death date, townland/address, and executors/solicitors), military commissions, awards, bankruptcies, and name changes.
3. **Internet Archive Full-Text OCR & Reverse Street-Address Search (`ia-fulltext`, `ia-address`)** — Searches *inside* 40M+ digitized county histories, parliamentary statutes, directories, and newspapers via `service_backend=fts`.
   - `ia-address` automatically generates cardinal-direction variants (`"5745 Vine"`, `"5745 E Vine"`, `"5745 W Vine"`, etc.) to bypass garbled immigrant surnames.
   - **Rule:** Do not use `archive.org/advancedsearch.php` expecting inside-book OCR hits; that endpoint searches catalog metadata only.
4. **Europeana (`europeana`)** — Pan-European search across thousands of European libraries, archives, photographs, and manuscripts.
5. **Wikidata SPARQL (`wikidata`)** — Programmatic verification of historical places, parish/county boundary changes, and notable historical figures.

All network CLIs enforce a polite cross-process `1 req/s` rate limit.

## 2. Accurate CLI Usage Examples

> **Note on upstream flag fixes:** The commands below reflect the verified CLI parsers in `scripts/` (fixing upstream README typos: use the `variants` subcommand, `--origin scots-ulster`, the `census1950` subcommand, and `--surname` on `pdf-bsearch` and `surname_variants.py`).

```bash
# Surname variants (origin choices: auto, italian, scots-ulster, german-dutch, irish, eastern-european)
python3 scripts/surname_variants.py variants \
  --surname "Cuthbertson" --origin scots-ulster --output /tmp/variants.json

# Archive routing by surname origin
python3 scripts/surname_variants.py route \
  --surname "Calderaro" --origin italian --region "Sicily" --output /tmp/route.json

# NARA 1950 US Census search (use census1950, not census-1950)
python3 scripts/us_vital_census_cli.py census1950 \
  --state PA --county Philadelphia --name "Doe" --limit 10 --output /tmp/c1950.json

# Download high-res 1950 Census IIIF scan from a census1950 image path
python3 scripts/us_vital_census_cli.py iiif-download \
  --image "<nara-image-path>" --output-jpg /tmp/ed_scan.jpg --output /tmp/ed_meta.json

# O(log N) binary-search OCR on a local alphabetical scanned vital-index PDF (requires pdftoppm + tesseract)
python3 scripts/us_vital_census_cli.py pdf-bsearch \
  --pdf /path/to/vital_index.pdf --surname "Calderaro" --window 2 --output /tmp/pdf_hit.json

# OpenArchieven.nl (always split --name and --place)
python3 scripts/open_archives_cli.py openarch \
  --name "Keukelaere" --place "Hoek" --limit 10 --output /tmp/openarch.json

# Official UK Gazettes (edition: all, London, Edinburgh, Belfast)
python3 scripts/open_archives_cli.py uk-gazette \
  --query "Cuthbertson Fermanagh" --edition Belfast --limit 15 --output /tmp/gazette.json

# Internet Archive inside-book OCR & reverse street-address OCR
python3 scripts/open_archives_cli.py ia-fulltext \
  --query '"Drumlongfield" Cuthbertson' --limit 10 --output /tmp/ia_ft.json
python3 scripts/open_archives_cli.py ia-address \
  --number "5745" --street "Vine" --city "Philadelphia" --limit 10 --output /tmp/ia_addr.json

# Europeana & Wikidata SPARQL
python3 scripts/open_archives_cli.py europeana \
  --query "Cuthbertson" --limit 15 --output /tmp/europeana.json
python3 scripts/open_archives_cli.py wikidata \
  --entity "Drumlongfield" --limit 5 --output /tmp/wikidata.json
```

## 3. Fifteen Brick-Wall Discovery Playbooks

1. **FAN-Club / Same-Block & Same-Tenement Neighbors:** Trace next-door neighbors, boarders, ship-manifest line neighbors, and wedding witnesses. Chain migration frequently placed families from the exact same European village on the exact same city block or tenement.
2. **Microfilm / PDF Roll $O(\log N)$ Binary Search:** Jump across digitized alphabetical NARA Soundex rolls or scanned state vital-index PDFs (`pdf-bsearch`) when no web index exists.
3. **Reverse Street-Address & Employer Searches (`ia-address`):** Street numbers and mill/factory names survive surname garbling in digitized city directories and newspapers. Tracking when a spouse flips to `wid. of ...` narrows an unindexed death year to a 12-month window.
4. **Statutory Estate & Probate Notices (`uk-gazette`):** London, Edinburgh, and Belfast Gazette creditor notices publish deceased names, exact townlands/addresses, death dates, and executors even when civil indexes are closed.
5. **Fire-Survivor Land Deeds:** Where civil or church registers burned (e.g., Ireland's 1922 Four Courts fire), land registries (such as Ireland's Registry of Deeds, 1708–1929) preserve marriage settlements and leases naming fathers, sons, wives, and townlands.
6. **Multi-Surname Micro-Geolocation:** When an immigrant only listed a country, intersect regional surname distribution heatmaps of husband + wife (or next-door neighbors) to narrow the ancestral village to a handful of candidate towns.
7. **Graveyard Inscriptions & Cemetery Lot Cards:** One lot-owner card or monument survey can reveal every family member and married daughter buried in the same plot.
8. **Ship-Manifest Margin Stamp Decoding:** Handwritten 1930s–1940s immigration verification codes (`District-File-Form505-Date`) point directly to federal naturalization or alien registration files.
9. **Social Security NUMIDENT (SS-5) & Sibling Backdoors:** Applications filed by immigrants or younger US-born siblings list both parents' full names (including mother's maiden name) and exact birth town.
10. **1942 WWII "Old Man's Draft" (born 1877–1897) & Pre-1925 US Passports:** Both explicitly record exact birth village/province, employer, and next-of-kin (and pre-1925 passports include photographs).
11. **Valuation Revision Strike-Throughs & Intestate/Orphans' Court Heirs:** Land-occupancy transfers, county deeds, and Orphans' Court partitions prove generational succession even when no will exists.
12. **Parliamentary Statutes & Gazetteers (`ia-fulltext`):** Uncover historical county or parish boundary realignments that split one ancestor's records across two jurisdictions.
13. **Military Conscription Rolls for Immigrant Brothers:** Male-only European conscription books (*Liste di Leva*, *Ruoli Matricolari*, etc.) name both parents and the exact village — unlocking a female ancestor's maiden name through her brother.
14. **Regional Trade & Street Directories:** Trace farmers, tradesmen, and smallholders across 19th–20th-century county almanacs and street directories.
15. **One-Place Reconstruction + Genetic Genealogy (Y-DNA / Leeds Clustering):** Reconstruct every household in a small townland or village and pair with Y-DNA or autosomal shared-match clustering where early records were lost.

## Common Mistakes

- Treating a surname heatmap, directory hit, or Gazette namesake as proof without corroborating dates, ages, locality, and kin against primary records (never upgrade above Grade C on a single indirect hit).
- Searching only the direct ancestor while ignoring emigrant siblings and same-block neighbors.
