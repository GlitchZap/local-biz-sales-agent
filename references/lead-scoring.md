# Lead scoring (implemented in `scripts/crm.py::score`)

You supply the evidence fields; crm.py computes the score, so the numbers are consistent across sessions.

| Factor | Pts | Evidence field → points |
|---|---:|---|
| No independent website found | 25 | `website_status`: NO WEBSITE / SOCIAL ONLY / THIRD-PARTY ONLY = 25, BROKEN = 20, OUTDATED = 15, UNCERTAIN = 10, FUNCTIONAL = 0 |
| Strong website opportunity | 20 | `opportunity_strength`: strong 20 / moderate 12 / weak 5 |
| Apparently active business | 15 | `activity`: active (reviews or posts in last ~90 days) 15 / unclear 7 / closed 0 |
| Established customer reputation | 10 | rating ≥ 4.2 and ≥ 100 reviews = 10; ≥ 4.0 and ≥ 30 = 6; any reviews = 2 |
| Active social media | 10 | `social_activity`: active (post in last ~30 days) 10 / inactive 5 / none or unchecked 0 |
| Public contact information | 10 | phone 7 + email 3 |
| Evidence of established operations | 10 | ≥ 3 years, or ≥ 2 branches, or ≥ 500 reviews = 10; ≥ 100 reviews = 6; any = 2 |

Priority: 80–100 **A — Contact First**, 60–79 **B — Strong Prospect**, 40–59 **C — Potential Prospect**, < 40 **Low Priority**.

Two overrides (added after the live test showed the raw rubric misranking):
- `disqualifier` set (chain, franchise, hotel outlet) → Low Priority, Sales Potential "Excluded".
- FUNCTIONAL WEBSITE without a strong upsell → Low Priority. Without this, a business with a full website scored 50 (= C) on reputation and contact points alone.

Sub-scores (0–100): Website Need = (website + opportunity)/45; Business Activity = (activity + established)/25; Digital Presence = (social + (25 − website pts))/35, where high means already well online; Contact Availability = contact pts × 10. Estimated Sales Potential: High ≥ 75, Medium ≥ 55, else Low.

## Known limits (tell the user when relevant)

- The rubric rewards *reputation*, but very popular businesses with 2,000+ reviews are also the ones most likely to have been pitched already, or to use an agency. Popularity ≠ willingness to buy.
- "No website" and "strong opportunity" are correlated, so the top 45 points partly double-count the same signal.
- Unchecked social media scores 0, so leads researched less look worse. Don't compare scores across leads with very different verification confidence.
- Scores never measure willingness or ability to pay. Only replies do. After ~20 conversations, compare the scores of leads that replied against those that didn't, and adjust the weights in `score()`.
