# Installation & integrations

## Install the skill
- **Claude app (claude.ai / desktop):** if you add `local-biz-sales-agent.skill` as a skill (Settings → Capabilities → Skills, where your plan allows uploads), it triggers on prospecting/CRM requests. Code execution must be on, because crm.py runs in Claude's workspace.
- **Claude Code:** unzip into `~/.claude/skills/local-biz-sales-agent/` (personal) or `.claude/skills/` in a project.
- Requirements: Python 3.9+, `openpyxl` (preinstalled in Claude's workspace; elsewhere `pip install openpyxl`). LibreOffice is optional (only for `recalc.py`).
- Self-test: `python scripts/test_crm.py` → "ALL TESTS PASSED".

## Where the CRM lives (persistence)
Claude's workspace is per-conversation, so **the persistent copy must live with you**. Options, best first:
1. **A folder on your computer** connected to the Claude desktop app ("Add folder"). Claude reads and writes `website_sales_crm.xlsx` there directly. The most seamless option.
2. **Attach the file** at the start of each sales session; Claude sends back the updated file. Simple, but you must keep the latest copy.
3. **Google Drive / OneDrive / Dropbox** (connector): store the .xlsx in Drive; Claude downloads → updates with crm.py → uploads a new revision. Not tested in the build session. Verify with one lead before relying on it. Converting to native Google Sheets loses nothing in the formulas used (COUNTIF/COUNTIFS/SUMIF), but crm.py works on .xlsx, so keep the master as .xlsx and use Sheets only as a view, or accept a download/convert step each session.

`backups/` next to the CRM holds a timestamped copy before every write. Keep it in the same synced folder.

## Data sources
| Source | Status in build session |
|---|---|
| Places/Maps search tool | **Worked** (name, address, rating, reviews, phone, place_id, hours; no website field) |
| Web search | **Worked but noisy** for small businesses |
| Web fetch of business sites | **Worked** (maffei.in verified) |
| Browser (built-in / Claude in Chrome) | Not exercised in the test; the recommended path for Maps listings, Instagram and Justdial pages |
| Google Places API with your own key | Not used. Optional if you want bulk discovery outside Claude; never paste the key into chat or files Claude publishes |
| Instagram / Facebook | Public profile pages via browser only; no API, no login-walled scraping |

## Outreach & reminders
- **Gmail connector:** Claude can create drafts of the email pitch for you to review and send. It never sends without your explicit OK.
- **WhatsApp:** no integration. Claude gives you the text and you send it from your phone, then tell Claude "sent to X" so it logs it.
- **Follow-up reminders:** ask Claude for a scheduled task ("every weekday 9:30, check my CRM for follow-ups due and list them"). It needs the CRM in a connected folder or Drive to read it unattended.

## Not implemented (by design)
Automated sending, bulk messaging, CAPTCHA/login bypass, scraping behind logins, and storing personal (non-business) contact data.
