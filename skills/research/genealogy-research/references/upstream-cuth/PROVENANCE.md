# Upstream Provenance

- Source: https://github.com/ItIsCuthNotCup/genealogy-agent-skills
- Commit: `651517d` (`651517d896251c698076752b571c56dafb64e1bc`)
- Pinned tree: https://github.com/ItIsCuthNotCup/genealogy-agent-skills/tree/651517d896251c698076752b571c56dafb64e1bc
- Author: Jacob Cuthbertson / @ItsCuthulhu
- License: Apache-2.0

The files below were copied verbatim from the pinned commit and renamed or relocated only. Retain [LICENSE](LICENSE) and [NOTICE](NOTICE) when redistributing them. The root `LICENSE` and `NOTICE` of this unified skill preserve its earlier attribution and remain unchanged.

| Upstream path | Bundled path |
| --- | --- |
| `ulster-scots-genealogy/scripts/ulster_scots_cli.py` | `scripts/upstream-cuth/ulster_scots_cli.py` |
| `ulster-scots-genealogy/SKILL.md` | `references/upstream-cuth/guides/ulster-scots-genealogy.md` |
| `irish-catholic-and-all-ireland-32-county-genealogy/scripts/irish_all32_cli.py` | `scripts/upstream-cuth/irish_all32_cli.py` |
| `irish-catholic-and-all-ireland-32-county-genealogy/SKILL.md` | `references/upstream-cuth/guides/irish-catholic-and-all-ireland-32-county-genealogy.md` |
| `military-service-and-pension-forensics/scripts/military_records_cli.py` | `scripts/upstream-cuth/military_records_cli.py` |
| `military-service-and-pension-forensics/SKILL.md` | `references/upstream-cuth/guides/military-service-and-pension-forensics.md` |
| `historic-newspaper-ocr-and-obituary-mining/scripts/newspaper_mining_cli.py` | `scripts/upstream-cuth/newspaper_mining_cli.py` |
| `historic-newspaper-ocr-and-obituary-mining/SKILL.md` | `references/upstream-cuth/guides/historic-newspaper-ocr-and-obituary-mining.md` |
| `land-probate-and-fan-club-archaeology/scripts/land_probate_cli.py` | `scripts/upstream-cuth/land_probate_cli.py` |
| `land-probate-and-fan-club-archaeology/SKILL.md` | `references/upstream-cuth/guides/land-probate-and-fan-club-archaeology.md` |
| `colonial-american-and-us-state-records/scripts/us_colonial_states_cli.py` | `scripts/upstream-cuth/us_colonial_states_cli.py` |
| `colonial-american-and-us-state-records/SKILL.md` | `references/upstream-cuth/guides/colonial-american-and-us-state-records.md` |
| `canadian-australian-nz-commonwealth-genealogy/scripts/commonwealth_cli.py` | `scripts/upstream-cuth/commonwealth_cli.py` |
| `canadian-australian-nz-commonwealth-genealogy/SKILL.md` | `references/upstream-cuth/guides/canadian-australian-nz-commonwealth-genealogy.md` |
| `migration-ship-manifests-and-border-crossings/scripts/migration_corridors_cli.py` | `scripts/upstream-cuth/migration_corridors_cli.py` |
| `migration-ship-manifests-and-border-crossings/SKILL.md` | `references/upstream-cuth/guides/migration-ship-manifests-and-border-crossings.md` |
| `interactive-family-tree-builder/scripts/family_tree_cli.py` | `scripts/upstream-cuth/family_tree_cli.py` |
| `interactive-family-tree-builder/SKILL.md` | `references/upstream-cuth/guides/interactive-family-tree-builder.md` |
| `oral-history-heirloom-and-photo-dating/scripts/photo_heirloom_cli.py` | `scripts/upstream-cuth/photo_heirloom_cli.py` |
| `oral-history-heirloom-and-photo-dating/SKILL.md` | `references/upstream-cuth/guides/oral-history-heirloom-and-photo-dating.md` |
| `cemetery-headstone-and-burial-forensics/scripts/cemetery_forensics_cli.py` | `scripts/upstream-cuth/cemetery_forensics_cli.py` |
| `cemetery-headstone-and-burial-forensics/SKILL.md` | `references/upstream-cuth/guides/cemetery-headstone-and-burial-forensics.md` |

## Reading the upstream guides

The guides retain their original paths and cross-links. Replace an upstream guide's `scripts/<name>.py` or `uv run scripts/<name>.py` with `python3 scripts/upstream-cuth/<name>.py`, resolved from the root of this unified skill. Some guides mention other upstream skills that are not bundled here; use the pinned upstream tree if those are needed.

If an upstream guide conflicts with this skill's main instructions, especially on evidence grading, GEDCOM validation, or living-person privacy, the main instructions and the canonical `scripts/gedcom_tool.py` and `scripts/build_atlas.py` take precedence.
