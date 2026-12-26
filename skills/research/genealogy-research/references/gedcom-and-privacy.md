# GEDCOM 5.5.1 Pipeline, Anti-Trap Verification & Privacy

Use a single canonical **UTF-8 GEDCOM 5.5.1** file as the source of truth, backed by a checksummed media manifest and deterministic validation before every export or atlas build.

## 1. GEDCOM 5.5.1 Validation Rules (`scripts/gedcom_tool.py validate`)

Run `python3 scripts/gedcom_tool.py validate family.ged --summary` before every export, share, or milestone:

1. **Encoding & Stable IDs:** UTF-8 (`1 CHAR UTF-8`). Keep `@I...@`, `@F...@`, `@S...@`, and `@M...@` IDs stable across edits.
2. **Pointer Integrity:** Every `FAMC`, `FAMS`, `HUSB`, `WIFE`, `CHIL`, `SOUR`, `OBJE`, `NOTE`, `REPO`, and `SUBM` pointer must resolve, and reciprocal `INDI <-> FAM` links must match.
3. **Chronology Sanity:** Flag birth after death, marriage before age 12 or after death, parent younger than 13 at child's birth, or mother older than 55 at child's birth.
4. **Homonym Detection:** Flag pairs with identical normalized surname + given name and birth years within 5 years for explicit disambiguation.
5. **Line Hygiene:** Collapse embedded newlines inside single-line tags (`1 NAME`, `2 TITL`, `2 PLAC`, `1 OCCU`). Replace bare `1 DEAT Y` placeholders once a death date/year is known.
6. **Calendars:** Convert Old Style (Julian) and New Style (Gregorian) dates deterministically with `python3 scripts/gedcom_tool.py calendar YYYY-MM-DD --to gregorian|julian`, preserving the original date in a `NOTE`.

## 2. Source Independence-Group Rule

Copies, indexes, OCR snippets, and mirrors of the same archival act belong to **one independence group** and count as **one source**, regardless of how many websites host them:

- Original parish scan + website index row + mirror site + four user trees citing that index = **1 source**.
- Declare `1 NOTE Independence-Group: <group-id>` on each top-level `0 @S...@ SOUR` record so `gedcom_tool.py validate` can audit true corroboration:
  ```gedcom
  0 @S1@ SOUR
  1 TITL County Probate Vol. 4, p. 112 (original scan)
  1 NOTE Independence-Group: county-probate-v4-p112
  0 @S2@ SOUR
  1 TITL Online index of County Probate Vol. 4, p. 112
  1 NOTE Independence-Group: county-probate-v4-p112
  ```
- Require at least **two distinct independence groups** to upgrade a claim to Grade A / corroborated.

## 3. Rejected-Match Registry

- Never silently delete a plausible namesake or disproven candidate — without a record of why it was rejected, future sessions will rediscover and re-merge the same false match.
- Log rejected candidates in the research log (`scripts/gedcom_tool.py research-log ...`) with `--person-id`, `--archive`, `--call-number`, `--outcome rejected`, and `--rejected-reason "<specific disqualifying evidence>"`.

## 4. Negative-Search Checks (Role Coverage & Control Queries)

Before trusting any zero-result search:

1. **Role-coverage check:** Confirm which roles the index actually transcribes (many indexes cover only child/parents or groom/bride, omitting witnesses, godparents, informants, and marginalia).
2. **Filter & cap check:** Verify UI filters actually applied and results were not truncated by pagination or row caps.
3. **Positive control query:** Search for a known entry in the exact same collection and year to confirm encoding, diacritics, and query syntax work as expected.
4. **Scope the statement:** Record exact collection, years, roles, variants, and frames read with `scripts/gedcom_tool.py research-log`. For village/district returns, inspect the **entire** settlement return including closing folios (where transfers, late additions, recruits, and widows are often appended).

## 5. Media Checksum Manifest (SHA-256 + MD5)

Track every archival scan and photograph immutably:

```bash
# Build manifest
python3 scripts/gedcom_tool.py manifest path/to/media --out media-manifest.json

# Verify integrity against disk later
python3 scripts/gedcom_tool.py verify-manifest media-manifest.json --media-dir path/to/media
```

- Never overwrite original archival scans. Store derivatives separately and verify checksums before bundling (`.gdz` / `.gpkg`) or sharing.

## 6. Living-Person Privacy Redaction (ON by Default — 110-Year Rule)

- **Default rule:** Treat any individual marked `1 RESN privacy` (or `confidential` / `locked`, or `1 NOTE Living: yes`), OR any individual with no death/burial event born fewer than **110 years** ago (or unknown birth year with living relatives), as **living / protected**.
- `gedcom_tool.py export`, `gedcom_tool.py bundle`, and `build_atlas.py` keep living-person redaction **ON by default** (`DEFAULT_LIVING_CUTOFF_YEARS = 110`).
- Redaction strips living names, birth dates, places, notes, marriage years, media links, and timeline/update mentions from the output payload (including View Source / embedded JSON) while preserving tree topology (`"Living"` placeholders) so relatives can navigate upward to deceased ancestors.
- `build_atlas.py` runs an automatic fail-closed isolation check before writing HTML. **Never** pass `--include-living` for any shared or public build.
