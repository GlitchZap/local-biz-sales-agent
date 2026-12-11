# CRM schema and CLI reference

## Sheets (all linked by Lead ID `LB-00001`, …)
1. **Master Leads**: one row per business. Every column the user specified, plus the score breakdown, Disqualifier and Last Researched. Business Name links to Google Maps. Priority is colour-coded; overdue follow-ups are red; a duplicate name + postal code typed by hand turns orange. Dropdowns validate Website/Outreach/Quotation/Deal status.
2. **Detailed Business Research**: long-form research, opportunity analysis, and the six outreach drafts.
3. **Business Links Directory**: every profile link, clickable; missing = "Not Found".
4. **Competitor Research**: many rows per lead.
5. **Sales Pipeline**: an append-only event log (each message, reply and deal change = one row). History is never overwritten.
6. **Sources & Verification**: one row per fact with its source URL, status, date and confidence.
7. **Dashboard**: live formulas plus 4 charts (by country, city, locality, category), rebuilt on every write.

The CRM's currency is stored in the workbook and used for ₹/$/£… formatting and dashboard labels. Older CRMs (PIN Code, no Country) are upgraded automatically on first use.

Sales columns (Outreach Status, First Contact Date, Next Follow-up Date, Quotation Status, Deal Status, Deal Value, Notes) are only changed by `log`/`deal` or by the user. `upsert` never touches them, and Notes only get appended.

## Lead JSON (input to `upsert`)
A list of objects. Always set `city`, `country` and `postal_code` (`pin_code` / `zip_code` / `postcode` are accepted too). Keys are the snake_case of the column names (`"Google Maps URL"` → `google_maps_url`); Title Case keys are also accepted. Only `business_name` is required. Plus these evidence/scoring keys:
- `opportunity_strength` strong|moderate|weak · `activity` active|unclear|closed · `social_activity` active|inactive|"" · `establishment_year` · `branches` · `disqualifier` (text) · `suggested_package` starter|business|booking|catalogue|ecommerce
- `outreach`: {whatsapp, email_subject, email_body, instagram_dm, call_script, followup_1, followup_2}
- `competitors`: [{competitor_name, competitor_address, competitor_google_maps_url, competitor_website, competitor_instagram, google_rating, review_count, website_features, design_observations, gap_vs_prospect}]
- `sources`: [{information_field, collected_value, source_name, source_url, verification_status, verification_date (YYYY-MM-DD), confidence_level, research_notes}]
- `contact_page_url`, `photo_gallery_url`, `logo_image_url` → Links Directory
- `notes`: appended with today's date

See `assets/example_lead.json`.

**Dedupe:** same Maps place_id → same lead; same phone **and** similar name → same lead; same normalised name + postal code (in the same country) → same lead. Phones are compared on their last 8 digits, so `+1 (512) 555-0147` = `512-555-0147`. A very similar name at the same postal code → added, but reported as "possible duplicate of LB-…" so you can check.

## CLI
```
python scripts/crm.py --crm CRM.xlsx init [--currency INR|USD|GBP|EUR|AED|AUD|...]   # one currency per CRM
python scripts/crm.py --crm CRM.xlsx upsert leads.json
python scripts/crm.py --crm CRM.xlsx query [--priority A] [--city Chennai] [--country India] [--locality "HSR"] [--category salon]
        [--status Interested] [--not-contacted] [--due] [--has-phone] [--has-email] [--has-instagram]
        [--min-reviews 100] [--website "NO WEBSITE,SOCIAL MEDIA ONLY"] [--discovered 2026-12-11]
        [--limit 10] [--format json]
python scripts/crm.py --crm CRM.xlsx log "ABC Salon" WhatsApp "<message text>" [--response "<reply>"]
        [--summary "..."] [--requirements "..."] [--status Interested|Not Interested|Opted Out|Meeting Scheduled]
        [--next-followup 2026-12-20]
python scripts/crm.py --crm CRM.xlsx deal LB-00002 [--quotation-status Requested|Sent|Accepted|Rejected]
        [--deal-status Open|Quotation Sent|Negotiating|Won|Lost] [--value 15000] [--quotation-amount 18000]
        [--payment-status "50% advance received"] [--project-status "In design"] [--revenue 7500] [--notes "..."]
python scripts/crm.py --crm CRM.xlsx export bangalore.xlsx --city Bengaluru
python scripts/crm.py --crm CRM.xlsx refresh
```
After any write, run the xlsx skill's `scripts/recalc.py CRM.xlsx` so cached dashboard values exist for viewers that don't calculate (Excel and Google Sheets recalculate on open anyway).

Examples:
- "Update ABC Salon: owner is interested and wants a quotation" → `log "ABC Salon" Phone "<what was said>" --response "Interested" --status Interested` then `deal "ABC Salon" --quotation-status Requested`
- "Mark this lead as Deal Won for ₹15,000" → `deal LB-000xx --deal-status Won --value 15000`
- "Show my monthly pipeline" → recalc, then read Sales Pipeline rows where Outreach Date is in the month, and summarise contacts, replies, quotes, wins and revenue.
