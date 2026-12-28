# Provenance: Ethical Genealogy Agent Kit

- Source: https://github.com/starl3xx/ethical-genealogy-agent-kit
- Commit: 30c3b2107a5716f774829b099ccde2a21cf7419a
- Pinned tree: https://github.com/starl3xx/ethical-genealogy-agent-kit/tree/30c3b2107a5716f774829b099ccde2a21cf7419a
- License: MIT, Copyright (c) 2026 starl3xx; see [LICENSE](LICENSE).

All files listed here are adapted, not verbatim copies.

| Bundled file | Upstream source | Changes |
| --- | --- | --- |
| scripts/upstream-ethical/loc_mirrors_cli.py | skills/library-of-congress-ethical-access/scripts/loc_archive_cli.py | Retained AmericanStories, Sanborn AWS, and Internet Archive mirror searches; added a Sanborn-specific Internet Archive search; removed automatic credential discovery; moved cache to the research workspace; prevented overwriting downloads. |
| scripts/upstream-ethical/govinfo_nypl_cli.py | tools/archive_apis.py | Retained GovInfo and NYPL searches; removed coordinator checks and automatic credential discovery; moved state to the research workspace. |
| scripts/upstream-ethical/handwriting_queue.py | tools/handwriting_queue.py | Moved queue to the research workspace; added standard-library image handling; accepted existing diplomatic uncertainty markers; corrected review-sheet commands. |
| scripts/upstream-ethical/blind_transcription.py | tools/coord.py (blind-review functions only) | Rebuilt as a standalone workflow that re-encodes pixels and compares two transcriptions; no coordinator dependency. |
| scripts/upstream-ethical/scan_cleanup.py | skills/archival-document-restore/ | Implemented simplified deterministic image cleanup and separate-output PDF OCR based on the restoration guide. |
| scripts/upstream-ethical/research_io.py | New supporting module for this integration | Workspace paths and image input/output. |
| references/upstream-ethical/guide.md | Selected upstream skills and docs/MULTI_AGENT_WORKFLOW.md | Consolidated usage guide consistent with this skill's existing rules. |

Not adopted: the upstream FamilySearch restriction, the Git-based multi-agent coordinator, and duplicate NARA, Europeana, and direct Library of Congress commands. The main SKILL.md takes precedence over any conflicting upstream guidance.

Earlier specialist tools remain documented in [upstream-cuth/PROVENANCE.md](../upstream-cuth/PROVENANCE.md).
