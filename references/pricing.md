# Website pricing: India defaults (INR)

For any other country, follow `markets.md` §5: research local rates, get the user's OK, and put the range in each lead's `estimated_development_price`. crm.py auto-fills the table below only in an INR CRM.

These are **starting assumptions for an individual developer in Indian metros**. They are not market data. Calibrate them against what you actually close. To change them, edit `PACKAGES` in `scripts/crm.py`, and the CRM's "Estimated Development Price" follows. Estimated prices are never written to Deal Value: only `crm.py deal --value` sets that.

| `suggested_package` | Package | Range | Typical fit |
|---|---|---|---|
| `starter` | Starter (1–3 pages) | ₹8,000–15,000 | Single-service shops, repair shops, small bakeries |
| `business` | Business (5–7 pages) | ₹15,000–35,000 | Cafes, restaurants, gyms, coaching centres |
| `booking` | Business + Booking/Enquiry | ₹30,000–60,000 | Salons, spas, clinics, physio, studios |
| `catalogue` | Catalogue + WhatsApp enquiries | ₹30,000–70,000 | Furniture, boutiques, jewellery, decor, manufacturers |
| `ecommerce` | E-commerce / online ordering | ₹60,000–1,50,000 | Bakeries/cloud kitchens with own ordering, boutiques selling online |

Add-ons (state separately in quotes): payment gateway (Razorpay/Cashfree) +₹5–10k; CMS so the owner edits content +₹5–10k; extra language +₹3–8k; logo/basic branding +₹3–8k; Google Business Profile optimisation +₹2–5k; domain + hosting at cost (≈₹3–6k/yr).

Maintenance: ₹1,000–3,000/month (hosting, SSL, backups, small content updates, menu/offer changes).

Complexity drivers: page count, custom design vs template, booking logic (simple request form vs real slot calendar), payments, CMS, catalogue size, integrations (Zomato/Swiggy links, WhatsApp API), and copywriting/photography if the client has none.

Write a one-line `pricing_justification` per lead naming the drivers (e.g. "6 pages + booking request form + price list; no payments").
