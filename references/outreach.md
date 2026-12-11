# Outreach: templates, tone, compliance

## Rules for every message
- Short (WhatsApp ≤ 70 words, DM ≤ 40, email ≤ 130), friendly, no hype, no pressure, no fake urgency.
- One specific, verifiable detail about *this* business (a review theme, a service, the locality). Never claim you visited, ate there, or spoke to the owner.
- Say "I couldn't find a website", not "you don't have a website". In emails add "if you already have one, please ignore this".
- One ask: "would you like to see a free concept?". Don't send prices in the first message.
- Include an easy out ("reply 'no thanks' and I won't follow up") in email and in the 2nd follow-up.
- Write in English by default; also draft in the business's own language (Hindi, Tamil, Spanish, German, Arabic…) if its listings/posts use it, and let the user choose.
- Use the channel that is normal in the market (`markets.md` §3): WhatsApp in India/GCC/LatAm, email or phone in the US/UK/AU, contact forms where cold email needs consent (e.g. Germany). Skip the messages the market's rules don't allow (e.g. no cold texts in the US).

## The six pieces stored per lead (`outreach` object in the lead JSON)
`whatsapp`, `email_subject`, `email_body`, `instagram_dm`, `call_script`, `followup_1` (send after ~3 days without reply), `followup_2` (after ~7 more days; the last one: close politely).

## Templates (fill the [brackets] from research; rewrite, don't paste blindly)

**WhatsApp:** Hi! I came across [Business] while looking at [category] in [locality]. [Specific positive detail]. I couldn't find a website where customers can [see X / book Y] though. I'm a web developer who builds simple [category] websites with [1–2 features]. Would you like to see a free concept for [Business]? No obligation.

**Email.** Subject: [Feature] for [Business]. Body: Hi, / I found [Business] on Google Maps ([rating] stars, [N] reviews) [specific detail]. / When I searched, I only found [listing sites / your Instagram], not a website. A simple site with [features] would [concrete benefit]. / If you already have a website, please ignore this. / I'm an independent web developer and can share a free one-page concept. / If you'd rather not hear from me, reply "no thanks" and I won't follow up. / [Name] | [Phone] | [Portfolio]

**Instagram DM:** Hi [Business] team! [Detail + emoji]. I'm a web developer and couldn't find a website where clients can [X]. Want a free concept to look at?

**Call script:** Greeting + ask for owner/manager → name + "web developer in [city]" → one-line observation → one-line offer → ask permission to WhatsApp a concept → if no: thank them, log "Not Interested", never call again.

**Follow-up 1:** Hi again! Following up on my note about a website for [Business]. Happy to send a free concept ([features]). Shall I?

**Follow-up 2:** Hi, last message from me. If a website isn't a priority now, no problem at all. Wishing you a great [season]!

## Sending: always human-approved
- Show the exact text + recipient and get an explicit yes before anything is sent. Default: give the user the text to send from their own phone/WhatsApp.
- With a Gmail connector you may create **drafts**; send only on explicit approval of that draft.
- After the user says they sent something: `crm.py log <lead> WhatsApp "<text>"`. This sets the next follow-up date to +3 days unless told otherwise.

## Compliance
Country-by-country starting points are in `markets.md` §3. Before the first outreach in a country, run one fresh web search for its current rules. Not legal advice; the user is responsible.

### Example: India
- **Calls/SMS:** TRAI's commercial-communication rules (TCCCPR) restrict unsolicited commercial calls/SMS to numbers on the DND/NCPR registry, and they are enforced on telemarketing. Keep calls one-to-one and low volume, identify yourself, and stop at the first "no".
- **WhatsApp:** Meta's WhatsApp Business policies require opt-in for business-initiated messages via the WhatsApp Business Platform/API. Bulk unsolicited messages from a personal or Business-app number get reported and banned. Send individually, and never use broadcast lists to cold leads.
- **Personal data (DPDP Act 2023):** store only publicly published business contact details, keep source URLs (the CRM does), delete a lead's contact data if the owner asks, and never scrape or store personal numbers of staff or reviewers.
- **Opt-outs:** any "no / stop / not interested" → `crm.py log <lead> <method> "<their reply>" --response "<reply>" --status "Opted Out"`. The lead is marked Lost and gets no further follow-ups.
