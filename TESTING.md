# Testing report — 11 Dec 2026

## Live tests (real research, real businesses)
| # | Scenario | Result |
|---|---|---|
| 1 | Find restaurants in Koramangala | **Live, partial.** Places search returned 10 (Maffei Kitchen, Zubaan, The Verandah, Xero Degrees, 1947, Yuki, The Reservoire, Marcopolo Cafe, Babylonia, Roots). 3 were researched in depth; the rest were not verified. |
| 2 | Find salons in Chennai (Anna Nagar) | **Live, partial.** 10 returned; 4 were chains (Green Trends ×2, Vurve, Limelite) and were skipped. 3 independents were researched. |
| 3 | Instagram but no website | **Not completed.** No Instagram profile was opened (no browser used), so `social_activity` stays unscored for all leads. |
| 4 | Public phone numbers | **Live, pass.** 5/6 leads have a phone from Google Places; Marcopolo's was cross-checked on yappe.in. |
| 5 | Public business emails | **Live, pass (1/6).** Only Maffei publishes one (on its own site). The rest are correctly "Not Publicly Available". |
| 6 | Website absence verification | **Live, pass with findings.** Maffei Kitchen had no website field in Places, yet maffei.in is a full site. Marcopolo had a third-party `vercel.app` demo site, rejected as unofficial (address mismatch). For Elight and Venue, web search was too noisy, so they are UNCERTAIN, not "no website". |
| 7 | Competitors | **Live, partial.** 2 per qualified lead, from the Places results; their websites are marked "Not verified". |
| 8–9 | Recommendations + 6 outreach messages | **Done** for the 2 qualified leads (Marcopolo A-87, 24K B-79). |
| 10–11 | Spreadsheet + clickable links | **Pass.** 7 sheets; 15 hyperlinks in Master Leads and 15 in the Links Directory; business names open Google Maps. |
| 12 | Duplicate detection | **Pass.** Re-importing the same 6 leads → 6 "updated", 0 new IDs. Found and fixed a bug: sources with an empty URL were duplicated on re-import. |
| 14 | Dashboard formulas | **Pass.** LibreOffice recalculation: 31 formulas, 0 errors; values match hand counts (6 prospects, 1 A, 1 B, 2 C, 2 Low). |

## Automated tests (`scripts/test_crm.py`, synthetic data): all pass
Scoring arithmetic (93 = A); dedupe by place_id, by phone + similar name, and by name+PIN; a research refresh keeps Outreach Status, Quotation Status, First Contact Date and Notes (scenario 13); log/deal append to the pipeline; follow-up count; the `--due`, `--not-contacted`, `--priority` and `--has-email` filters; Won deal value ₹15,000 and revenue ₹7,500 appear on the dashboard; opt-out → Lost with no follow-up; filtered export keeps the hyperlinks on the right rows (scenario 15); backups are created; 3 charts are written.

## Fixes made during testing
1. **Rubric override.** A business with a FUNCTIONAL WEBSITE scored 50 (= C) from reputation and contact points alone, so it is now capped at Low unless a strong upsell is flagged.
2. **Empty-URL source dedupe** (see 12).

## Global update (11 Dec 2026), automated
The skill now asks for the location and works in any country. New tests (all pass): a USD CRM with `$` formatting; a US lead keyed by `zip_code`; dedupe of `+1 (512) 555-0147` vs `512-555-0147`; INR packages not applied outside India; the `--country` filter; and an old CRM with a "PIN Code" column and no Country column upgraded in place and still deduping. No live research was run outside India.

## Not tested
- Browser-based research (Google Maps pages, Instagram, Justdial). This is the recommended path, but it wasn't exercised.
- Google Drive / Sheets round-trip, Gmail drafts and scheduled follow-up reminders. These are documented in `references/integrations.md` and need your authorisation.
- Opening the workbook in Excel itself. It was checked with openpyxl + LibreOffice only.
