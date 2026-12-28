# Additional Open Archives and Document Review Tools

Run commands from the root of this skill. Put global options before the subcommand. These tools supplement the existing archive CLIs; keep using the existing tools for direct Chronicling America, direct Library of Congress Sanborn searches, NARA, Europeana, and general Internet Archive searches.

## Storage

State goes to the private research workspace: --workspace, else GENEALOGY_WORKSPACE, else ./genealogy-workspace. Each tool writes under its own subdirectory of <workspace>/tool-state/. Use --cache-dir, --queue-dir, or --state-dir to override a specific location. No Git repository or coordinator is required. Never write research data into the skill folder.

Keep crops, blind-review packets, enhanced scans, review sheets, and search results private under the same 110-year privacy rules as the rest of the skill. Respect archive access controls, rate limits, and circuit breakers. These additions do not change the existing skill's rules for FamilySearch.

## Library of Congress mirrors

~~~bash
python3 scripts/upstream-ethical/loc_mirrors_cli.py american-stories --list-years --year-from 1899 --year-to 1899
python3 scripts/upstream-ethical/loc_mirrors_cli.py american-stories --year 1899 --query "Brown" --download-year
python3 scripts/upstream-ethical/loc_mirrors_cli.py sanborn --state Iowa --city Monticello
python3 scripts/upstream-ethical/loc_mirrors_cli.py sanborn --state Iowa --list-sheets SANBORN_ID --download-dir /path/to/private/downloads --max-sheets 3
python3 scripts/upstream-ethical/loc_mirrors_cli.py sanborn-ia --state Iowa --city Monticello
python3 scripts/upstream-ethical/loc_mirrors_cli.py ia-loc --query "Monticello Iowa"
python3 scripts/upstream-ethical/loc_mirrors_cli.py ia-loc --fulltext-item IDENTIFIER --query "Brown"
~~~

- Harvard AmericanStories is an article-segmented OCR corpus derived from Chronicling America (CC BY 4.0). Check the yearly archive size before downloading; omit --download-year once cached. The search stops at --limit, so a limited result is not a complete count.
- The Sanborn AWS command searches the Library of Congress open-data catalog and retrieves individual sheets. Use the full state name. sanborn-ia searches the Internet Archive's Library of Congress collection.
- Treat OCR and mirrored copies as locators. Verify the original page, and remember that a mirror of the same record is not an independent source.

## GovInfo and NYPL

~~~bash
python3 scripts/upstream-ethical/govinfo_nypl_cli.py govinfo --query '"John Doe"' --collection SERIALSET
python3 scripts/upstream-ethical/govinfo_nypl_cli.py govinfo-package STATUTE-60
python3 scripts/upstream-ethical/govinfo_nypl_cli.py nypl --query "Brooklyn city directory 1890" --limit 10
~~~

GovInfo covers private laws (PLAW), the Congressional Serial Set (SERIALSET), statutes, and related federal publications, including pension legislation. It uses GOVINFO_API_KEY or DATA_GOV_API_KEY; --demo uses the throttled public demo key. NYPL Digital Collections uses NYPL_API_TOKEN. Keys are read from the process environment or an explicitly supplied --env-file. Do not print keys or save them in the skill.

## Blind second-pass transcription

1. Save the first diplomatic transcription to a private text file.
2. Prepare a neutral copy:

~~~bash
python3 scripts/upstream-ethical/blind_transcription.py prepare /path/to/scan.jpg --source-id S1 --first-pass /path/to/first.txt --first-reader reader-one
~~~

The tool re-encodes only the image pixels into a neutrally named PNG, removing embedded metadata. The private key stores the original location, checksums, and first transcription.

3. Give a fresh, independent reviewer only the review directory's 01.png and instructions.txt. Do not send the private key, source filename, first reading, or family context. Check the visible pixels too: labels written or printed on the scan itself remain visible.
4. Freeze the reviewer's transcription in a separate file, then compare:

~~~bash
python3 scripts/upstream-ethical/blind_transcription.py compare --key /path/to/private/key.json --second-pass /path/to/second.txt --reviewer reader-two
~~~

Resolve differences against the original scan. If the readings still conflict, retain both and add the passage to the handwriting queue. Agreement does not independently prove a relationship or raise its evidence grade. This tool supports the four-method protocol in [handwriting reading](../handwriting-reading.md).

## Handwriting review queue

~~~bash
python3 scripts/upstream-ethical/handwriting_queue.py add S1 /path/to/scan.jpg --line "AGED [39 / 49] YEARS" --box 0.30,0.60,0.25,0.08
python3 scripts/upstream-ethical/handwriting_queue.py list --status open
python3 scripts/upstream-ethical/handwriting_queue.py sheet --out /path/to/private/review-1.html
python3 scripts/upstream-ethical/handwriting_queue.py resolve U001 --reading "[illegible]" --verdict still-illegible --by reviewer
~~~

The box is x,y,w,h, normalized to 0–1 or in pixels. Crops preserve the source pixels without enhancement. The queue accepts this skill's [word?], [a / b], and [illegible] markers, plus the upstream [?word] and [a|b] forms. The HTML sheet embeds its images and is for private review only.

## Non-destructive scan cleanup

~~~bash
python3 scripts/upstream-ethical/scan_cleanup.py enhance /path/to/scan.jpg --preset manuscript
python3 scripts/upstream-ethical/scan_cleanup.py enhance /path/to/record.pdf --page 2 --preset clipping --output /path/to/private/page2.png
python3 scripts/upstream-ethical/scan_cleanup.py ocr-pdf /path/to/record.pdf --dry-run
~~~

The existing [handwriting rules](../handwriting-reading.md) still govern transcription: read neutral original pixels and neutral crops. Enhanced derivatives are supplementary viewing or presentation aids only. Compare every derivative with the original, because contrast changes and background leveling can hide or imitate strokes. Never use generative restoration on text.

The manuscript and clipping presets level uneven background lighting and adjust grayscale contrast; photo applies a simple contrast stretch. These are simplified deterministic versions of the upstream presets. Enhancement preserves dimensions and does not remove specks or reconstruct strokes. Each derivative has a JSON sidecar with original and derivative SHA-256 hashes. Existing files are never overwritten.

PNG and 8-bit binary PNM images work with the standard library alone. Pillow, when installed, accelerates image decoding. Without Pillow, JPEG and other formats use local ffmpeg if available. PDF rendering uses local pdftoppm. PDF OCR requires optional ocrmypdf and tesseract and always writes a separate PDF.
