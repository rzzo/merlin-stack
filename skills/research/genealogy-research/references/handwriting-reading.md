# Diplomatic Handwriting Reading & Frame-vs-Folio Rules

Protocol for reading historical handwritten records accurately without hallucinating strokes or silently "fixing" text to fit an expected family tree.

## 1. Core Pixel & Preparation Rules

- **Inspect actual source pixels.** Extracted PDF text or archive OCR is never handwriting evidence. Render the page and record source ID, SHA-256 hash, physical page, and dimensions.
- **Never enhance contrast, sharpen, or denoise reading views.** JPEG compression blocks and scan noise can masquerade as pen strokes. Use neutral original pixels plus enlarged target/line crops (nearest-neighbor or clean enlargement, noting that enlargement adds no source detail).
- **Never rely on tiny thumbnails** (e.g., a 150-pixel word or shrunk whole-page preview). Tile long enlarged lines with at least one line height of overlap, and leave generous margins so tight boxes never clip ascenders/descenders.
- **Never inpaint, reconstruct, or silently repair missing strokes** to match an expected name or chronology.
- **Inspect the full entry** — headings, both principals, parents, ages, witnesses, continuations, and marginal notes.

## 2. Four-Method Diplomatic Reading Protocol

For decisive or disputed handwritten passages, run **four distinct reading methods** in **four fresh, isolated contexts** (sequentially or concurrently) so earlier guesses do not leak across passes. Never forward peer guesses or majority votes into a first-pass reader.

| Method | Scoped Input | Required Output |
| --- | --- | --- |
| **A · Stroke & Grapheme Analysis** | Local target word/phrase crops + script metadata only (no family context) | Observable stroke/letterform inventory and uncertain character sequences |
| **B · Same-Hand Exemplar Matching** | Target crop, marked line position, preceding word, and verified same-hand examples from the same scribe/volume | Exemplar letter correspondences with locators and counterexamples |
| **C · Whole-Line Sequence Recognition** | Complete enlarged lines (no external genealogy or place list) | Raw line reading, diplomatic transcription, and character-level audit |
| **D · Context Decoding** | Full entry/page + target close-ups + verified archival/locality clues | Contextual reading clearly flagged as context-assisted |

### Reconciliation & Rereads
- Reconcile A–D transparently: distinguish display/crop failures from genuinely unreadable ink.
- Context isolation reduces leakage, but same-model agreement is **not** independent statistical proof.
- When rerunning with a better scan, wider crop, or new same-hand exemplar, rerun only the affected method/region in a fresh context and **replace** that method's report rather than counting it as an extra vote.
- Freeze a detailed reread before comparing it to earlier readings; stop without forcing a winner when no discriminating evidence exists.
- Transcription confidence never upgrades a genealogical conclusion on its own.

## 3. Standard Diplomatic Uncertainty Markers

Keep the **diplomatic transcription** strictly separate from modernized spellings or translations:

- `[word?]` — Plausible reading with residual doubt.
- `[a / b]` — Two competing readings supported by the visible strokes.
- `[illegible]` — Ink damaged, faded, or unreadable; do not guess.
- `[…]` — Reserve strictly for intentional omissions.

Always list material uncertainties **before** presenting the transcription so readers see what is doubtful up front.

## 4. Frame-vs-Folio Rule

- **Never equate viewer frame number or PDF page number with the archival folio (`folio`, `f.`, `leaf`, `l.`).**
- One archival folio has a recto (`f. 14r`) and verso (`f. 14v`), and digitized microfilms/PDFs include covers, target cards, inserts, blank frames, retakes, and composite volumes.
- Always record **both** the physical PDF/viewer frame (starting at 1) and the printed/stamped archival folio separately, anchored to the nearest preceding section title page and call number (e.g., `call no. X, f. 14v = viewer frame 31`).
