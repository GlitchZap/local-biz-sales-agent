# Markets: making the skill work in any country

The workflow is the same everywhere; what changes per country is **where businesses are listed, how people expect to be contacted, what the law allows, the currency, and what websites cost**. Use this file whenever you start work in a country, and record what you learn in the CRM (Country column, currency) so later sessions stay consistent.

## 1. Establish the market (every new request)

You need, before any search:
1. **Area**: neighbourhood/district/suburb and city, or a radius around a place.
2. **Country**: ask if the city is ambiguous (Cambridge, Hyderabad, Victoria, London ON vs London UK, Springfield…). Never assume the user's own country.
3. **Category**: optional. If missing, use the default high-value categories (§4) and say so.

If any of 1–2 is missing, **ask one short question** before researching, e.g. *"Which area and city should I search, and in which country?"* If the user names several places, research each separately and tag every lead with its own City/Country.

Then derive:
- **Currency**: the country's ISO code (INR, USD, GBP, EUR, AED, AUD, CAD, SGD…). A CRM holds one currency (`crm.py init --currency XXX`). If the user's CRM uses another currency, ask whether to start a separate CRM for this market (recommended, so totals stay meaningful) or record prices as text in the CRM's currency.
- **Outreach language**: English plus the business's own language if its listings/posts use another (Spanish, German, French, Arabic, Hindi, Tamil…). Draft both; the user picks.
- **Compliance**: read §3 for the country, then run **one fresh web search** for the current cold-outreach rules there before drafting the first messages in that country (rules change; this file is a starting point, not legal advice).

## 2. Discovery & verification sources by region

Always available: Google Maps / Business Profiles, Bing Places, Apple Maps, Facebook Pages, Instagram, TripAdvisor (hospitality), Foursquare, OpenStreetMap, the country's main search engine.

| Region | Extra directories & signals |
|---|---|
| India | Justdial, Sulekha, IndiaMART (manufacturers/traders), magicpin, Zomato / Swiggy Dineout / EazyDiner (food), Practo (clinics), WhatsApp catalogues |
| USA | Yelp, Better Business Bureau (BBB), Yellow Pages, Nextdoor, Angi / Thumbtack (home services), Healthgrades / Zocdoc (clinics), OpenTable (restaurants) |
| Canada | Yelp, YellowPages.ca, BBB |
| UK | Yell, Checkatrade / TrustATrader (trades), Trustpilot, Treatwell (salons), Bark, Companies House (confirms the business is registered and still active) |
| EU | National Yellow Pages (Gelbe Seiten / Das Örtliche DE, PagesJaunes FR, Páginas Amarillas ES, PagineGialle IT, De Telefoongids NL), Treatwell, TheFork (restaurants), national company registers |
| UAE / GCC | Yellow Pages UAE, Dubizzle (services), Zomato / Talabat / Deliveroo (food), Fresha (salons) |
| Australia / NZ | Yellow Pages AU, TrueLocal, Hotfrog, ABN Lookup (confirms the business); NZ: Finda, NZ Yellow |
| Singapore / SE Asia | Burpple / Chope (food, SG), GrabFood / foodpanda listings, Fresha, national business registries (ACRA SG) |
| Latin America | Páginas Amarillas, iFood (BR), Rappi, Mercado Libre (sellers), Facebook pages and WhatsApp Business (often the main channel) |
| Africa | Google Maps, Facebook pages and WhatsApp Business dominate; national Yellow Pages where they exist |

Chains to filter out exist everywhere (e.g. Starbucks, Supercuts, Toni&Guy, Domino's, Naturals): any brand with a store locator on its own domain is a chain.

**Phone & postal codes:** store phones in international format (`+44 20 7946 0000`, `+1 512 555 0147`, `+91 98xxxxxxxx`). Store the local postal code as given (PIN, ZIP, postcode, CEP…) in `postal_code`. crm.py also accepts `pin_code`, `zip_code` and `postcode`.

**Free-subdomain and builder sites** (`*.wixsite.com`, `*.business.site`, `*.godaddysites.com`, `*.square.site`, `*.vercel.app`, Linktree) count as the business's website only if the business links them itself; usually classify them OUTDATED/limited rather than FUNCTIONAL.

## 3. Outreach norms & compliance (starting points, not legal advice)

General rules everywhere: one-to-one messages only, identify yourself truthfully, no false claims, an easy opt-out in every email, stop at the first "no", publicly listed *business* contact details only.

| Region | Preferred channels | Key rules to check |
|---|---|---|
| India | WhatsApp, phone, Instagram DM | TRAI commercial-communication rules (DND/NCPR) for calls/SMS; WhatsApp Business policy (opt-in for business-initiated messages; no bulk cold messages); DPDP Act 2023 |
| USA | Email, phone, in person | CAN-SPAM (email: truthful headers, physical address, working opt-out honoured promptly); TCPA (no autodialed/prerecorded calls or marketing texts to mobiles without prior consent, so don't cold-text); National DNC; state laws |
| Canada | Email, phone | **CASL is strict**: commercial emails need consent; implied consent may exist if the address is conspicuously published, carries no "no solicitation" note, and the message relates to their business. Include identification + unsubscribe |
| UK | Email, phone | PECR + UK GDPR: cold B2B email to *companies* generally allowed with an opt-out; **sole traders/partnerships count as individuals and need consent**; screen calls against TPS/CTPS |
| EU | Phone, contact forms, in person | GDPR + national ePrivacy laws. Some countries (e.g. Germany) treat unsolicited marketing email as needing prior consent even B2B, so prefer the business's contact form or a phone call there |
| Australia / NZ | Email, phone | Spam Act 2003 (AU): consent may be inferred from a conspicuously published business address if relevant; must identify sender + unsubscribe; Do Not Call Register. NZ: Unsolicited Electronic Messages Act |
| UAE / GCC | WhatsApp, phone, Instagram | Telecom regulator (TDRA) rules on marketing messages and calls; check current rules before calling |
| Singapore | Email, WhatsApp | PDPA + Do Not Call provisions; check current B2B treatment |
| Other | Ask the user what's normal locally | Search "<country> cold email B2B law" and "<country> telemarketing rules" before first outreach |

## 4. Default categories when none is given
Restaurants/cafes/bakeries, salons/spas/barbers, clinics (dental, physio, vets), gyms/studios, tutors/coaching/preschools, trades and home services (plumbers, electricians, cleaners), boutiques/furniture/decor, photographers/event planners, repair shops, small manufacturers. Adjust to the market: trades are high-value in the US/UK/AU; WhatsApp-first retail in India, LatAm and the GCC.

## 5. Pricing in a new market
`crm.py`'s package table is in INR (India defaults, see `pricing.md`). For any other market:
1. Search 3+ sources of current local prices (local agencies' pricing pages, freelancer marketplaces filtered by country, local web-design price guides).
2. Propose a 5-tier table in the local currency (Starter / Business / Booking / Catalogue / E-commerce) to the user, with sources, and **get their confirmation**.
3. Put the agreed range in each lead's `estimated_development_price` (text, e.g. `"Booking site: $1,500–3,000"`). crm.py only auto-fills INR packages when the CRM currency is INR.
4. Note the agreed table in your reply so the user can paste it into `pricing.md` for future sessions.
