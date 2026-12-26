# Presentation & Family Atlas UI Patterns

Design patterns for turning verified genealogical research into legible, honest, shareable family trees, person dossiers, offline atlases, and print heirlooms. Adapted from `@danmunz`'s *Family Tree Design Inspiration Gallery* and Tyler Beauchamp's (`@TylerJBeauchamp`) interactive tree/document concepts.

## 1. Proof Visible Everywhere

Never hide uncertainty behind uniform boxes:

- **5-level connector proof grammar:** Encode evidence strength directly on tree connectors and cards so certainty reads at a glance without badge clutter:
  - **`Record`** (Grade A) — Solid line; original scan seen and read.
  - **`Index`** (Grade B) — Solid/medium line; index entry only, scan unread.
  - **`Likely`** (Grade B) — Dashed line; strong indirect match.
  - **`Possible`** (Grade C) — Dotted line + dashed card outline; unproven lead.
  - **`Guess / Lore`** (Grade D) — Faint dots + dashed card outline; needs a primary record.
- **Propagate downstream uncertainty:** Any ancestor sitting behind a weaker child→parent bridge automatically inherits a **dashed border** even if that ancestor has strong records of their own ("where the proof stops").
- **Build-time truth-downgrade guard:** Automatically refuse to render any node as "proven" if it has zero attached sources — downgrade it at build time to **"to confirm"** (`prouvé + 0 sources → à confirmer`).
- **Separate independent evidence lanes:** Keep DNA matches, oral history, and civil/parish records visually distinct (e.g., an outlined `DNA EVIDENCE` chip) so genetic percentages are never mistaken for documentary proof. Use a dashed ring on a portrait when a photo only *probably* depicts that person.

## 2. Multiple Synchronized Views

One layout rarely serves both deep research and family storytelling. Pair complementary lenses:

1. **Sibling-Inclusive Fan Chart:** Color each branch with one hue deepening per generation; keep collateral siblings (`[direct, ...siblings]`) tucked inside parent arcs in a warm accent (e.g., soft amber) so aunts/uncles aren't dropped. Hatch `Probable` wedges, show clickable `?` missing-parent wedges, and place generation completeness counts (`G4 · 16/16`, `G6 · 53/64`) in the 6 o'clock gap.
2. **Pedigree View with Generation Completeness Rulers:** Label every column with generation, completeness ratio, and rough decade (e.g., `G4 · 8/8 · 1920s`). Show `N src` in tabular numerals at bottom-right of each card, plus a compact route pill (`Bremen → New York → Chicago`). Use dashed cross-reference cards for pedigree collapse instead of duplicating subtrees.
3. **Collapsible Branch List / Responsive Tree:** Automatically flip horizontal desktop trees to indented vertical outlines on narrow screens, with native `<details>` source accordions inside compact cards.
4. **Timeline & Map Year Scrubber:** Pair a historical/offline map with a year-range histogram scrubber (showing record density at a glance and an optional Play button). Distinguish **solid arcs** (documented moves) from **dashed arcs** (inferred moves), solid dots (born) from open rings (died), and show precision halos around approximate towns. Clicking a town opens a place panel listing residents present in that year.

## 3. Person Dossiers & Document Viewers

- **Monograph-style person page:** Breadcrumb, one-line summary, inline migration chip, two-column Vital Information table with superscript footnotes, confidence tags directly beneath Father/Mother links, and clickable jump-to-evidence citation rows (with CSS `:target` highlight).
- **Plain-English document callouts:** Title each document by *what happened* (e.g., "Two visits to the notary"), not its archive filename. Provide target callout buttons for key points of interest and links to related records for comparison, keeping the archive call number beneath the image.
- **Uncertainties before transcription:** Always state what is doubtful or illegible *above* the diplomatic transcription, and mark uncertain words inline (`[word?]`, `[a / b]`, `[illegible]`).
- **Multiscript safety:** Wrap foreign-script names in `<bdi dir="auto">` with Noto fallbacks (Hebrew, Cyrillic, Arabic, Armenian, Georgian) and reset letter-spacing on RTL/connected scripts.

## 4. Separate Leads Tab, Mystery Cards & Contradiction Cards

Keep open questions out of the proven tree by giving them a dedicated **Leads** tab:

- **Structured Mystery Cards:** Priority badge + era + plain question headline + indented **"What would unlock it"** prescription (naming the exact artifact that would solve it) + current proof bar + jump-to-tree / "I have a record" action.
- **Contradiction / Revision Cards (`old → new → why`):** When new evidence overturns an earlier assumption or two sources conflict, show the prior claim (`old`), the updated or competing claim (`new`), and the exact cited reason (`why`), keeping superseded conclusions auditable.

## 5. Printable A4 Heirloom Sheet & Warm Paper Editorial Palettes

- **One-sheet A4 landscape print layout:** Use `@page { size: A4 landscape; margin: 0 }`, a left-labeled generation chart, a toggle to hide collateral cousins for clean print output, and a bottom strip of 2–3 cropped primary-source vignettes (marriage act, census row, signature).
- **Warm paper editorial palettes** (prefer archival warmth and reserve color strictly for branch identity or proof strength — never both at once):
  - *Botanical Parchment:* `#f9f8f3` paper, `#173e35` forest ink/selection, `#86501d` warm brown, `#f5d29c` amber strictly for collateral siblings (Georgia + system sans).
  - *Cream & Oxblood Atlas:* `#f3ede1` cream paper, `#8a362a` oxblood active accent, `#2a4860` slate, `#966c36` ochre (serif throughout).
  - *Monograph Print:* `#ffffff` / `#eeeae6` hairline surfaces, `#242323` ink, `#812f34` single burgundy accent (Georgia + Noto multiscript; high print contrast).
  - *Cyanotype Proof-First:* `#f4f5f6` ground, `#1a1e24` ink (ink density = proof), `#1D549F` / `#6BA3F5` cyanotype blue strictly for featured stories, brick red for errors only.

## 6. Offline HTML Atlas Builder (`scripts/build_atlas.py`)

Generate a self-contained, zero-CDN static HTML atlas directly from the canonical GEDCOM:

```bash
python3 scripts/build_atlas.py family.ged \
  --title "Family History Atlas" \
  --lang en \
  --out atlas.html
```

- Strict Content-Security-Policy header and safe DOM construction (`textContent` / `createElementNS`, zero `innerHTML` on user data).
- Default 110-year living-person privacy redaction with fail-closed isolation verification before writing output.
