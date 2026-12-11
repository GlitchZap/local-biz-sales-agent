# Local Biz Sales Agent

**An AI-agent skill that finds local businesses in any city or country that need a website, verifies and researches them, writes personalised outreach, and runs your website-sales pipeline in an Excel CRM.**

Built for independent web developers and small agencies. You type:

> *"Find 30 salons in Koramangala, Bangalore, that don't have websites."*
> *"Find 20 cafés in Shoreditch, London, with no website."*
> *"Find plumbers without websites."* → *"Which area and city should I search, and in which country?"*

…and the agent discovers businesses, checks whether they really lack a website, gathers public contact details, reviews and competitors, scores each lead, drafts WhatsApp/email/DM/call scripts, and saves everything, with source links, into a spreadsheet you can work from. When you start contacting owners, the same CRM tracks messages, follow-ups, quotations, deals and revenue.

It is a native [Claude Agent Skill](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview), and it also works with other AI coding agents (Codex, Cursor, Copilot, Gemini CLI, Windsurf, ChatGPT) through their instruction files. See [Installation](#installation).

---

## Contents
- [What it does](#what-it-does)
- [How it works](#how-it-works)
- [Repository structure](#repository-structure)
- [Installation](#installation)
  - [Claude (app: claude.ai / desktop)](#1-claude-app-claudeai--desktop)
  - [Claude Code](#2-claude-code)
  - [OpenAI Codex CLI](#3-openai-codex-cli)
  - [Cursor](#4-cursor)
  - [GitHub Copilot (VS Code)](#5-github-copilot-vs-code)
  - [Windsurf](#6-windsurf)
  - [Gemini CLI](#7-gemini-cli)
  - [ChatGPT (custom GPT)](#8-chatgpt-custom-gpt)
  - [Any other agent / manual use](#9-any-other-agent--manual-use)
- [Where your CRM lives](#where-your-crm-lives)
- [Usage](#usage)
- [The CRM workbook](#the-crm-workbook)
- [Website verification](#website-verification)
- [Lead scoring](#lead-scoring)
- [Outreach & compliance](#outreach--compliance)
- [Pricing estimates](#pricing-estimates)
- [CLI reference](#cli-reference)
- [Testing](#testing)
- [Limitations](#limitations)
- [Customising](#customising)
- [License & disclaimer](#license--disclaimer)

---

## What it does

| Stage | What the agent does |
|---|---|
| **Locate** | Asks for area, city and country if you didn't give them (and disambiguates names like Cambridge or Hyderabad); then picks the currency, outreach language, local directories and outreach rules for that market |
| **Discover** | Searches a city/locality/category with Google Maps/Places, a browser and the country's own directories (Justdial/Sulekha in India, Yelp/BBB in the US, Yell/Checkatrade in the UK, Gelbe Seiten in Germany, Yellow Pages AU, Dubizzle in the UAE…) and over-collects candidates |
| **Filter** | Drops chains, franchises, hotel outlets and closed businesses |
| **Verify website** | Runs an 8-step check (name, name + locality, name + city, name + phone, Maps listing, Instagram/Facebook bio, directories, opening the site) and assigns one of 7 statuses with a confidence level and written evidence |
| **Research** | Public phone/email (each with a source URL), all profile links, rating and reviews, services/products, prices, hours, review themes, 2–3 local competitors |
| **Analyse** | Website opportunity, recommended site type, pages and features, booking/WhatsApp/payment/SEO angles, complexity, package and a price range in the local currency |
| **Score** | Transparent 100-point model → Priority A / B / C / Low, plus four sub-scores |
| **Outreach** | Six personalised drafts per lead: WhatsApp, email, Instagram DM, call script, follow-up 1, follow-up 2 |
| **CRM** | Saves to a 7-sheet Excel workbook (one currency per CRM: INR, USD, GBP, EUR, AED…) with clickable links, dedupe, backups and a live dashboard; then tracks outreach, follow-ups, quotations, deals and revenue |

All of it is driven by natural language:

```
Find 20 salons in Chennai with public phone numbers.
Find dentists in Austin, Texas with outdated websites.
Find 15 restaurants in Dubai Marina that only have Instagram.
Find restaurants in HSR Layout with Instagram but no website.
Show all Priority A prospects I haven't contacted.
Generate WhatsApp messages for the top 10 prospects.
Find email addresses for yesterday's leads.
Show follow-ups due today.
Update ABC Salon: owner is interested and wants a quotation.
Mark LB-00012 as Deal Won for ₹15,000.
Export all Bangalore prospects to Excel.
Show my UK leads with a public email.
Show my monthly sales pipeline.
```

### Design principles
- **Ask, never assume, the location.** No country is the default; the market decides the sources, rules, language and currency.
- **Never fabricate.** No guessed phones, emails, Instagram handles or URLs. Missing data is written as `Not Publicly Available` / `Not Found`, and every contact detail carries a source URL in the *Sources & Verification* sheet.
- **"No website found" is a finding, not a fact.** Every lead has a status, the evidence and a confidence level.
- **Facts and analysis are kept apart.** Researched facts live in their own columns; the agent's judgement (opportunity, pitch) lives in others.
- **A human sends every message.** The agent drafts; you send; then you tell the agent, and it logs the message.
- **Your sales history is sacred.** Research refreshes never overwrite outreach status, dates, quotations, deals or notes.

---

## How it works

```mermaid
flowchart LR
    U["You: natural-language command"] --> A["AI agent + SKILL.md"]
    A -->|search / browse| S["Maps · Search · Directories · Social"]
    S --> A
    A -->|writes leads.json| C["scripts/crm.py"]
    C -->|dedupe · score · links · backup| X[("website_sales_crm.xlsx<br/>7 sheets")]
    U -->|"I sent it / they replied / deal won"| A
    A -->|log / deal| C
    X --> D["Dashboard: formulas + charts"]
```

| Component | Responsibility |
|---|---|
| `SKILL.md` | Agent instructions: command routing, research flow, hard rules |
| `references/*.md` | Detailed methodology loaded on demand (keeps the main prompt short) |
| `scripts/crm.py` | Deterministic CRM engine: create, upsert, dedupe, score, log outreach, update deals, query, export, rebuild the dashboard |
| `website_sales_crm.xlsx` | The database. Opens in Excel, LibreOffice or Google Sheets |
| Search / browser / connectors | Provided by your AI tool, not by this repo |

> A skill does not give an agent web access or storage by itself. Research quality depends on the tools your agent has (web search, a browser, a Maps/Places tool), and persistence depends on where you keep the `.xlsx`.

---

## Repository structure

```
local-biz-sales-agent/
├── SKILL.md                         # skill entry point (YAML frontmatter + instructions)
├── README.md                        # this file
├── TESTING.md                       # live + automated test report
├── LICENSE
├── references/
│   ├── markets.md                   # location questions, per-country directories, outreach norms & laws, currency, pricing
│   ├── research-methodology.md      # discovery sources, verification checklist, contact & link rules, competitors
│   ├── lead-scoring.md              # 100-point model, sub-scores, overrides, known limits
│   ├── outreach.md                  # templates, tone rules, channel choice
│   ├── pricing.md                   # India default packages (INR), add-ons, maintenance
│   ├── crm-schema.md                # sheets, lead JSON format, CLI reference
│   └── integrations.md              # persistence options, data sources, Gmail/reminders
├── scripts/
│   ├── crm.py                       # the CRM CLI (Python 3.9+, openpyxl)
│   └── test_crm.py                  # self-test, synthetic data
└── assets/
    ├── website_sales_crm_template.xlsx   # empty 7-sheet CRM (INR; `crm.py init --currency` for others)
    └── example_lead.json                 # one complete SYNTHETIC lead showing every key
```

---

## Installation

**Common requirement for every tool:** the agent must be able to run Python 3.9+ with `openpyxl`:

```bash
pip install openpyxl
python scripts/test_crm.py     # → ALL TESTS PASSED
```

LibreOffice is optional. It is only used to pre-calculate dashboard values for viewers that don't calculate formulas; Excel and Google Sheets calculate on open.

> Instruction-file names and locations below reflect each tool's documented convention at the time of writing (Dec 2026). Tools change these, so if one doesn't load, check that tool's current docs for "custom instructions" / "rules" / "skills".

### 1. Claude app (claude.ai / desktop)
Native skill support; code execution must be enabled.

1. Build the skill package from the repo root:
   ```bash
   git clone https://github.com/GlitchZap/local-biz-sales-agent.git
   cd local-biz-sales-agent
   zip -r ../local-biz-sales-agent.skill . -x '.git/*' '*/__pycache__/*'
   ```
2. In Claude, open **Settings → Capabilities → Skills** and upload `local-biz-sales-agent.skill` (or a `.zip` of this folder). Availability depends on your plan and, for Team/Enterprise, your admin settings.
3. Start a chat: *"Find 10 cafes in Indiranagar, Bangalore, without websites."* The skill triggers from its description.
4. For a CRM that persists across chats, see [Where your CRM lives](#where-your-crm-lives).

### 2. Claude Code
Claude Code auto-discovers skills in `~/.claude/skills/` (personal) or `.claude/skills/` (per project).

```bash
# personal: available in every project
git clone https://github.com/GlitchZap/local-biz-sales-agent.git ~/.claude/skills/local-biz-sales-agent

# or per project
git clone https://github.com/GlitchZap/local-biz-sales-agent.git .claude/skills/local-biz-sales-agent
```
Then run `claude` in the folder where you want the CRM to live and ask for prospects. Update later with `git -C ~/.claude/skills/local-biz-sales-agent pull`.

### 3. OpenAI Codex CLI
Codex reads `AGENTS.md` for project instructions.

```bash
mkdir my-sales && cd my-sales
git clone https://github.com/GlitchZap/local-biz-sales-agent.git skill
printf '%s\n' "Follow the instructions in skill/SKILL.md for all prospecting and CRM requests." \
  "Paths in that file are relative to skill/ (e.g. run python skill/scripts/crm.py)." \
  "Keep the CRM at ./website_sales_crm.xlsx." > AGENTS.md
codex
```
Codex needs web access enabled for the research steps; without it, you can still use every CRM command.

### 4. Cursor
Cursor loads project rules from `.cursor/rules/*.mdc`.

```bash
git clone https://github.com/GlitchZap/local-biz-sales-agent.git skill
mkdir -p .cursor/rules
{ printf -- '---\ndescription: Local business website-sales prospecting and CRM\nalwaysApply: false\n---\n'; \
  echo "Paths below are relative to skill/."; tail -n +5 skill/SKILL.md; } > .cursor/rules/local-biz-sales-agent.mdc
```
In Agent mode, mention the rule (`@local-biz-sales-agent`) or ask a prospecting question. Cursor's agent can run `python skill/scripts/crm.py`; give it web search for research.

### 5. GitHub Copilot (VS Code)
Copilot reads repository instructions from `.github/copilot-instructions.md`.

```bash
git clone https://github.com/GlitchZap/local-biz-sales-agent.git skill
mkdir -p .github
{ echo "Paths below are relative to skill/."; tail -n +5 skill/SKILL.md; } > .github/copilot-instructions.md
```
Use Copilot Chat in **Agent** mode so it can run terminal commands; enable a web-fetch/search tool for the research steps.

### 6. Windsurf
Add the instructions as a workspace rule (Windsurf → Customizations → Rules → add workspace rule) with the contents of `SKILL.md` below the frontmatter, prefixed with "Paths are relative to skill/". Clone this repo into `skill/` in the workspace. Cascade can then run `python skill/scripts/crm.py`.

### 7. Gemini CLI
Gemini CLI loads context from `GEMINI.md`.

```bash
git clone https://github.com/GlitchZap/local-biz-sales-agent.git skill
{ echo "Paths below are relative to skill/."; tail -n +5 skill/SKILL.md; } > GEMINI.md
gemini
```
Gemini CLI's Google Search tool covers the research steps.

### 8. ChatGPT (custom GPT)
1. Create a GPT → **Configure**. Paste `SKILL.md` (below the frontmatter) into **Instructions**.
2. **Knowledge:** upload all files in `references/`, plus `scripts/crm.py` and `assets/example_lead.json`.
3. **Capabilities:** enable *Web Search* and *Code Interpreter & Data Analysis*.
4. In each chat, upload your `website_sales_crm.xlsx` (or `assets/website_sales_crm_template.xlsx` the first time), and download the updated file at the end. ChatGPT's sandbox doesn't keep files between chats.

### 9. Any other agent / manual use
Any agent that can read a prompt file and run Python works: give it `SKILL.md` as its system or project instructions and let it run `scripts/crm.py`. You can also use the CRM without any AI:
```bash
python scripts/crm.py --crm website_sales_crm.xlsx init
python scripts/crm.py --crm website_sales_crm.xlsx upsert my_leads.json
python scripts/crm.py --crm website_sales_crm.xlsx query --priority A --not-contacted
```

### Feature support by tool

| | Native skill | Web research | Runs crm.py | CRM persists between sessions |
|---|---|---|---|---|
| Claude app | ✅ | ✅ (search, browser, Places when available) | ✅ | via connected desktop folder, Drive, or re-attaching the file |
| Claude Code | ✅ | ✅ (web search/fetch) | ✅ | ✅ local file |
| Codex CLI / Cursor / Copilot / Windsurf / Gemini CLI | via instructions file | depends on enabled tools | ✅ | ✅ local file |
| ChatGPT custom GPT | via instructions | ✅ | ✅ (Code Interpreter) | ❌ re-upload each chat |

---

## Where your CRM lives

The `.xlsx` **is** the database, so keep one master copy somewhere that survives between sessions:

1. **Local folder** (Claude Code, Codex, Cursor, Copilot, Gemini CLI; or the Claude desktop app with a connected folder): the agent updates the file in place. Recommended.
2. **Attach / download** (Claude web, ChatGPT): attach the CRM at the start of a session and save the updated copy the agent returns.
3. **Google Drive / Sheets:** keep the `.xlsx` in Drive and let a Drive connector download and re-upload it. Use Sheets as a viewer; crm.py edits `.xlsx`.

Every write first saves a timestamped copy to `backups/` next to the CRM. The repo's `.gitignore` keeps your CRM, backups and lead files out of git.

---

## Usage

A typical week:

1. **Prospect:** *"Find 30 businesses in Koramangala, Bangalore, that don't have websites."* The agent researches in batches of 5–10, saves after each batch, and reports found vs requested, the A/B shortlist, what it excluded and why, and what it couldn't verify. It never pads the list to hit 30.
2. **Review:** open the CRM, sort *Master Leads* by Lead Score, click names to check each business on Google Maps, and read *Detailed Business Research*.
3. **Reach out:** *"Generate WhatsApp messages for the top 10."* Send the ones you like from your own phone.
4. **Log it:** *"I sent the WhatsApp to ABC Salon."* The agent records it, with a follow-up due in 3 days.
5. **Daily:** *"Show follow-ups due today."*
6. **Close:** *"ABC Salon replied, wants a quote."* → *"Quoted ₹40,000."* → *"Mark it Won for ₹35,000, 50% advance received."*
7. **Review the pipeline:** *"Show my monthly sales pipeline."*

---

## The CRM workbook

| Sheet | Contents |
|---|---|
| **1. Master Leads** | One row per business, 61 columns (incl. City, Country, Postal Code): identity, contacts, all links, description, rating/reviews, website status, evidence and confidence, competitor summary, opportunity, recommended type/pages/features, pitch, score, priority, estimated price, and sales tracking (outreach status, first contact, next follow-up, quotation, deal status, deal value, notes), plus the score breakdown and disqualifier. The business name links to Google Maps. |
| **2. Detailed Business Research** | Services, products, customer segments, USP, pricing, promotions, booking/ordering/delivery, review themes, digital presence, missing features, opportunity analysis, complexity, package, pricing justification, maintenance, sales angle, and **the 6 outreach drafts** |
| **3. Business Links Directory** | Clickable Google Maps, GBP, Instagram, Facebook, LinkedIn, YouTube, website, WhatsApp, Justdial, IndiaMART, Sulekha, reviews, contact page, gallery and logo links; missing ones are marked `Not Found` |
| **4. Competitor Research** | 2–3 competitors per lead with links, ratings, website features and gap analysis |
| **5. Sales Pipeline** | Append-only event log: every message, reply, follow-up and deal change is one row. History is never overwritten |
| **6. Sources & Verification** | Every fact with its source name, URL, verification status, date and confidence |
| **7. Dashboard** | Live formulas: totals, website-status breakdown, A/B/C/Low counts, phone/email availability, contacted, interested, follow-ups due, quotations, won/lost, deal value, collected revenue, plus 4 charts (by country, city, locality, category) |

Quality features: frozen headers, filters on every sheet, dropdown validation for statuses, colour-coded priorities, overdue follow-ups in red, duplicate-name warnings, `dd-mmm-yyyy` dates, currency formatting (₹/$/£/€…), unique Lead IDs (`LB-00001`), and automatic backups.

**Duplicate detection:** same Google Maps place → same lead; same phone **and** a similar name → same lead; same normalised name + postal code (same country) → same lead. Phones are compared ignoring country codes and formatting. A very similar name at the same postal code is added but flagged *"possible duplicate of LB-…"*.

---

## Website verification

| Status | Meaning |
|---|---|
| `NO WEBSITE FOUND` | Full checklist run, nothing found |
| `SOCIAL MEDIA ONLY` | Active Instagram/Facebook, no own site |
| `THIRD-PARTY LISTINGS ONLY` | Only Maps, aggregators and directories |
| `OUTDATED WEBSITE` | Loads, but stale, not mobile-friendly, or old info |
| `BROKEN WEBSITE` | Doesn't resolve, expired, SSL error, parked or 404 |
| `FUNCTIONAL WEBSITE` | Own working site that matches the business |
| `WEBSITE STATUS UNCERTAIN` | Not enough evidence to conclude |

A Google Maps listing, Instagram page, Justdial listing, Linktree or WhatsApp catalogue is **not** an independent website. During testing, a restaurant with *no website field on Google Maps* turned out to have a full official site, and a cafe had an unofficial demo site built by someone else. Both are why the checklist exists. See [`references/research-methodology.md`](references/research-methodology.md).

---

## Lead scoring

| Factor | Points |
|---|---:|
| No independent website found | 25 |
| Strong website opportunity | 20 |
| Apparently active business | 15 |
| Established customer reputation | 10 |
| Active social media | 10 |
| Public contact information | 10 |
| Evidence of established operations | 10 |
| **Total** | **100** |

**A** 80–100 Contact First · **B** 60–79 Strong Prospect · **C** 40–59 Potential Prospect · **Low** < 40.

Overrides: chains/franchises/hotel outlets → Low ("Excluded"); a functional website without a strong upsell → Low. Without the second rule, the raw rubric gave a business with a full website a C. Sub-scores: Website Need, Business Activity, Digital Presence and Contact Availability (0–100), plus Estimated Sales Potential.

Scores rank where to spend effort. They **do not** measure willingness or ability to pay; very popular businesses are also the most likely to have been pitched already. Details and known limits: [`references/lead-scoring.md`](references/lead-scoring.md).

---

## Outreach & compliance

Messages are short, friendly and specific to the business. They never claim a visit or a conversation that didn't happen, they say *"I couldn't find a website"* rather than *"you don't have one"*, and they always offer an easy opt-out. Templates: [`references/outreach.md`](references/outreach.md).

The agent **never sends anything itself**. It drafts the text (or a Gmail draft if you connect Gmail), and you send it. Opt-outs are logged with `--status "Opted Out"`, which closes the lead and stops all follow-ups.

Outreach rules differ a lot by country, so the agent picks the channel that's normal locally and runs a fresh check of the current rules before the first messages in a new country. Starting points from [`references/markets.md`](references/markets.md) (not legal advice):

| Market | Usual channel | Watch out for |
|---|---|---|
| India | WhatsApp, phone | TRAI DND rules for calls/SMS, WhatsApp opt-in policy, DPDP Act 2023 |
| USA | Email, phone | CAN-SPAM (opt-out, address); TCPA (no cold marketing texts) |
| Canada | Email, phone | CASL: consent needed (implied only in narrow cases) |
| UK | Email, phone | PECR: sole traders need consent; TPS/CTPS for calls |
| EU | Phone, contact forms | GDPR + national rules; e.g. Germany expects consent even for B2B email |
| Australia | Email, phone | Spam Act 2003, Do Not Call Register |
| UAE / GCC | WhatsApp, phone | TDRA marketing rules |

Everywhere: one-to-one only, publicly listed *business* contacts only, honour opt-outs, and delete a lead's data on request.

---

## Pricing estimates

The built-in table is for India (INR). In any other country the agent researches current local rates from 3+ sources, proposes a 5-tier table in the local currency for you to confirm, and uses that ([`markets.md` §5](references/markets.md)).

| Package | INR | Typical fit |
|---|---|---|
| Starter (1–3 pages) | ₹8,000–15,000 | Repair shops, small bakeries |
| Business (5–7 pages) | ₹15,000–35,000 | Cafes, restaurants, gyms, coaching |
| Business + Booking/Enquiry | ₹30,000–60,000 | Salons, spas, clinics, physio |
| Catalogue + WhatsApp enquiries | ₹30,000–70,000 | Furniture, boutiques, jewellery, manufacturers |
| E-commerce / online ordering | ₹60,000–1,50,000 | Bakeries/cloud kitchens with ordering, online boutiques |

These are starting assumptions, not market data: calibrate them to what you actually close, by editing `PACKAGES` in `scripts/crm.py`. Estimated prices are kept separate from actual deal values. Add-ons and maintenance: [`references/pricing.md`](references/pricing.md).

---

## CLI reference

```bash
python scripts/crm.py --crm CRM.xlsx init [--currency INR|USD|GBP|EUR|AED|AUD|...]
python scripts/crm.py --crm CRM.xlsx upsert leads.json
python scripts/crm.py --crm CRM.xlsx query [--priority A] [--city Chennai] [--country India] [--locality HSR] [--category salon]
    [--status Interested] [--not-contacted] [--due] [--has-phone] [--has-email] [--has-instagram]
    [--min-reviews 100] [--website "NO WEBSITE,SOCIAL MEDIA ONLY"] [--discovered 2026-12-11]
    [--limit 10] [--format table|json]
python scripts/crm.py --crm CRM.xlsx log "ABC Salon" WhatsApp "<message text>"
    [--response "<reply>"] [--summary "..."] [--requirements "..."]
    [--status Interested|"Not Interested"|"Opted Out"|"Meeting Scheduled"] [--next-followup 2026-12-20]
python scripts/crm.py --crm CRM.xlsx deal LB-00002 [--quotation-status Requested|Sent|Accepted|Rejected]
    [--deal-status Open|"Quotation Sent"|Negotiating|Won|Lost] [--value 15000] [--quotation-amount 18000]
    [--payment-status "..."] [--project-status "..."] [--revenue 7500] [--notes "..."]
python scripts/crm.py --crm CRM.xlsx export bangalore.xlsx --city Bengaluru
python scripts/crm.py --crm CRM.xlsx refresh
```

Lead JSON format (only `business_name` is required): see [`references/crm-schema.md`](references/crm-schema.md) and [`assets/example_lead.json`](assets/example_lead.json).

---

## Testing

```bash
python scripts/test_crm.py
```
This covers scoring arithmetic, all three dedupe paths, history preservation on research refresh, outreach and deal logging, follow-up counting, query filters, opt-outs, won-deal value and revenue on the dashboard, filtered export with correct hyperlinks, backups and charts, a USD CRM with US phone/ZIP dedupe, and automatic upgrade of older CRMs.

A live test against real businesses in Koramangala (Bengaluru) and Anna Nagar (Chennai) is documented in [`TESTING.md`](TESTING.md), including what passed, what was only partly tested, and two bugs found and fixed.

---

## Limitations
- Research quality depends on your agent's tools. Plain web search is noisy for small local businesses; a browser (Google Maps, Instagram, Justdial) gives much better verification.
- Most small businesses publish no email, so expect "Not Publicly Available" often.
- Google Maps data may lack a website field even when a site exists, which is why every lead is verified separately.
- One search typically yields far fewer qualified leads than candidates: in testing, top results skewed toward chains.
- No automated sending, bulk messaging, CAPTCHA/login bypass or scraping behind logins, by design.
- Browser-based research, the Google Drive round-trip, Gmail drafts and scheduled reminders were not exercised in testing.

## Customising
- **Scoring weights:** `score()` in `scripts/crm.py` (keep `references/lead-scoring.md` in sync).
- **Prices:** `PACKAGES` in `scripts/crm.py`.
- **Markets:** add or refine a country in `references/markets.md` (directories, channels, rules, pricing).
- **Tone, language, templates:** `references/outreach.md`.
- **New columns:** add them to the lists at the top of `crm.py`; the lead JSON key is the snake_case of the column name.

PRs and issues are welcome.

## License & disclaimer
[MIT](LICENSE) © 2026 Aayush Kumar.

This tool collects only publicly available business information and drafts messages for a human to review and send. You are responsible for complying with website terms of service, platform policies (e.g. WhatsApp/Meta) and the marketing and privacy laws of every country you prospect in (e.g. TRAI/DPDP in India, CAN-SPAM/TCPA in the US, CASL in Canada, PECR/GDPR in the UK/EU, the Spam Act in Australia). Nothing here is legal advice.
