# Research methodology

## 1. Discovery: tool order

Use the first that's available in the session; combine when one is thin. Country-specific directories are in `markets.md` §2.

1. **Places / Maps search tool** (e.g. a `places_search` tool). Query `"<category> <locality> <city>"` plus 1–2 variants ("unisex salon", "beauty parlour"). Returns name, address, rating, review count, phone, place_id and hours. **It usually has no website field**, so never treat a missing one as "no website".
2. **Browser on Google Maps** (built-in browser / Claude in Chrome). Search the same query, scroll the result list, and open each listing: the listing shows the website button, phone and photos. Don't bypass CAPTCHAs; if Maps blocks, fall back.
3. **Web search + the country's directory pages** (`markets.md` §2, e.g. Justdial/Sulekha in India, Yelp/BBB in the US, Yell/Checkatrade in the UK). Live test: general web search returns noisy chain/aggregator results for small businesses, so prefer a browser when available.

Over-collect about 2× the requested count. Ranking by "popular" surfaces chains first (live test: Green Trends, Naturals, Vurve, Limelite dominated Anna Nagar salon results), so query with locality-specific terms and skip chains.

## 2. Filter before researching deeply

Exclude, or keep with a `disqualifier` if the user wants to see them:
- National/regional chains and franchises (e.g. Naturals, Green Trends, Lakmé in India; Supercuts, Starbucks, Domino's anywhere). A chain-like store locator on the brand domain gives it away.
- Outlets inside hotels or malls run by a group (live test: The Verandah = Grand Mercure).
- Permanently closed listings, or no review activity for 12+ months.
- Businesses whose category rarely buys websites (street stalls, very small kirana shops) unless the user asked for them.

## 3. Website verification checklist (every lead)

Run the searches; record what you checked in `verification_evidence`.

1. Exact business name (in quotes).
2. Name + neighbourhood.
3. Name + city.
4. Name + phone number (catches sites the Maps listing doesn't link).
5. Google Business Profile / Maps listing: is there a "Website" button? Where does it point?
6. Instagram / Facebook bio link: often the only place a site is linked. Linktree/Instagram/WhatsApp catalogue links are **not** websites.
7. The country's directory pages (`markets.md` §2): their "website" field.
8. If a URL is found, open it: does it load? Is it the same business (address/phone match)? Is it current?

| Status | When |
|---|---|
| FUNCTIONAL WEBSITE | Own domain loads, matches the business, reasonably current |
| OUTDATED WEBSITE | Loads but old design, not mobile-friendly, stale info (old prices/hours, ©2018), no contact path |
| BROKEN WEBSITE | Domain doesn't resolve, expired, SSL error, parked, or 404 |
| SOCIAL MEDIA ONLY | Active Instagram/Facebook, no own site |
| THIRD-PARTY LISTINGS ONLY | Only aggregators/directories/Maps |
| NO WEBSITE FOUND | Checklist run, nothing found, little social presence |
| WEBSITE STATUS UNCERTAIN | Searches were too thin to conclude (e.g. tool returned only unrelated results) |

A free subdomain (`*.business.site`, `*.wixsite.com`, `*.vercel.app`) counts as their website only if the business itself links it. Live test: a `*.vercel.app` "Marcopolo Cafe" site with a different address turned out to be another developer's unsolicited demo, so it was not counted, and that was noted as a sales signal (the owner has probably been pitched before).

Confidence: **High** = all 8 checks done and consistent; **Medium** = 4–7 checks; **Low** = 1–3 checks or conflicting signals. Low-confidence "no website" leads should get one more browser check before outreach.

## 4. Contacts

- Phone: Maps/GBP first, then the business's own Instagram/Facebook, then directories. Store it in international format (+CC …). Record each source. Directories can show tracking numbers instead of the real one (in India, Justdial often shows a masked/virtual number (08xxxx with extension): note it as "directory virtual number", not as the business phone).
- Email: own website contact page, Instagram/Facebook "Email" button, directory listings. Many small businesses (most in India) publish none, so "Not Publicly Available" is normal and is no reason to guess `info@`.
- Contact person: only if publicly listed as owner/manager on their own pages or a press release. Never infer from reviewer names.
- Contact verification: Verified (2+ sources agree), Single source, Conflicting. Put it in the `sources` entries.

## 5. Links (all must be actually seen)

Maps link: `https://www.google.com/maps/place/?q=place_id:<PLACE_ID>` (documented Google format) or the listing URL copied from the browser. Instagram/Facebook/YouTube/LinkedIn: the profile URL you opened. WhatsApp: `https://wa.me/<country code><number>` (digits only) only when a number is published as WhatsApp. Reviews link: the Maps reviews URL copied from the browser.

## 6. Reputation & business facts

Collect rating, review count, 2–3 positive themes, 1–2 complaint themes (from actual reviews; quote no more than a few words), services/products, public price points, booking/ordering/delivery availability (and on which platform), hours, branches, establishment year. Don't estimate revenue, footfall or owner wealth.

## 7. Competitors (2–3 per qualified lead)

Same category, same or adjacent locality, similar price tier, preferably **with** a website (that's the pitch contrast). Record name, address, Maps link, website, Instagram, rating, review count, and what their site does (booking, menu, prices, gallery). If you didn't open their website, write "Not verified". Never claim a competitor "gets more customers because of" its site.

## 8. Website opportunity

Tie the recommendation to evidence from this business: appointment-led salon → booking; menu-heavy cafe → digital menu + WhatsApp booking; furniture/boutique → catalogue + WhatsApp enquiry; clinic → treatments, doctors, appointment; coaching → courses, batches, enquiry form, results. Set `opportunity_strength`: strong (clear unmet need + evidence), moderate, weak.
