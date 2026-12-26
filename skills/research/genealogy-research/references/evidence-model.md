# Evidence-Centered Data Model & Research Contract

Structured provenance rules so raw record text, identity decisions, claim confidence, and user permissions never blur together.

## 1. Provenance Chain

Every accepted ancestry link must trace cleanly through five layers:

```
Source -> Citation (exact locator) -> Observation (literal + interpretation + uncertainty)
       -> Conclusion (assessed claim + status + conflicts) -> Relationship / Tree View
```

- **Never** link a supported relationship merely to a website homepage or an unnamed user tree.
- An **observation** can faithfully record an inaccurate statement; the **conclusion** assesses its reliability.
- Keep three state types strictly separate:
  1. Observation `uncertainty` — extraction or reading doubt.
  2. Conclusion `status` — evidential standing of the claim.
  3. Task `status` (`completed`, `partial`, `blocked`, `needs_review`, `not_attempted`) — work progress, never historical confidence.

## 2. Separate Mentions from People (Reversible Merges)

- Every appearance of a name in a record creates a distinct **Mention** (with its own ID, literal name, role, source, and locator).
- Names do not define identity. Represent competing candidates as separate person/mention IDs until evidence justifies linking them.
- Record identity links as an explicit `same_person` conclusion or reversible mapping while retaining all original mention IDs. **Never** perform destructive in-place merges that erase provenance or make an erroneous merge impossible to undo.
- Keep biological, adoptive, step, guardianship, household, and unspecified relationships distinct; preserve historical terminology before interpretation.
- Preserve raw dates, reported ages, and historical place names/jurisdictions separately from derived date ranges (and always record the calculation method and assumptions).

## 3. Claim Workflow Statuses

Align these workflow statuses with the primary **A–D** confidence scale:

| Workflow Status | Plain-Language Meaning | Typical A–D Mapping |
| --- | --- | --- |
| `supported` | Supported by reviewed evidence (full GPS review current; conflicts resolved) | Grade **A** |
| `source_supported` | Supported by the cited evidence within the stated scope; full review pending | Grade **B** (or scoped **A** pending review) |
| `provisional` | Working lead; plausible but needs corroboration | Grade **C** |
| `unresolved` | Not yet established; material conflict or missing bridge | Grade **D** |
| `rejected` | Ruled out for this question after evidence review | Excluded (log in rejected-match registry) |
| `superseded` | Earlier conclusion, since revised by new evidence (retain history & reason) | Historical audit trail |

- Never describe all unreviewed findings as mere guesses, and never imply that `source_supported` means fully proved.
- Distinguish reviewer type if asked (agent, self-review, or human); never imply a human reviewed an agent check, and do not count model agreement as independent historical evidence.

## 4. Search Outcome Taxonomy

Record exact search coverage (collection, years, roles, query/filters, pages examined, and gaps) with one of six outcomes:

- `found` — Relevant record located and logged.
- `no_match` — Documented search returned no match within the stated coverage. **`no_match` ≠ absence**: further reasoning (record survival, role coverage, control query, spelling variants) is required before treating absence as negative evidence.
- `partial` — Only part of the target range or volume was examined.
- `inaccessible` — Behind a login, paywall, CAPTCHA, or offline archive; log exact call number/URL.
- `technical_failure` — Tool, network, or viewer error.
- `not_attempted` — Planned but not yet run.

## 5. Separate Permission Scopes

Read-only research and local preparation may proceed within the user's task, but **four external action scopes require separate, explicit user authorization**:

1. **Communication / Messaging** (emailing archives, contacting relatives or tree owners).
2. **Paid Orders** (certificate fees, archive reproduction orders, subscriptions).
3. **New Data Uploads** (uploading GEDCOMs, scans, or DNA kits to third-party platforms).
4. **Public Sharing / Publishing** (publishing trees, stories, or anything touching living people).

Never infer permission for one scope from another or from a general research goal. For any out-of-scope action, prepare the exact draft/request and ask only for the missing approval.

## 6. Plain Progress Card

End routine research turns with a concise progress card (~150–250 words unless a full report is requested; omit empty fields, keep citations close to claims, never hide a material conflict):

- **Finding:** What the evidence shows (with exact citations and status wording).
- **Why:** Key corroborating facts or reasoning.
- **Still uncertain:** Material conflicts, unreadable words, or unverified bridges.
- **Next step:** The single highest-value next action (or top 3 leads with why each matters).
