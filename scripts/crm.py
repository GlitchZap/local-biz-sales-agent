#!/usr/bin/env python3
"""Local-business website-sales CRM (any country): the .xlsx workbook IS the database.

Commands (run `python crm.py -h`):
  init      create an empty 7-sheet CRM workbook (--currency INR|USD|GBP|EUR|...)
  upsert    add/update leads from a JSON file (dedupes, scores, never touches sales history)
  log       record an outreach interaction (appends to Sales Pipeline, updates lead status)
  deal      update quotation / deal status / value / revenue for a lead
  query     list leads with filters (priority, city, not-contacted, follow-ups due, ...)
  export    write a filtered copy of the workbook (e.g. only Bangalore leads)
  refresh   rebuild the Dashboard sheet (formulas + charts)

Every write makes a timestamped backup next to the workbook first (backups/).
"""
import argparse, difflib, json, re, shutil, sys
from datetime import date, datetime, timedelta
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

# ---------------------------------------------------------------- schema
MASTER = ["Lead ID", "Discovery Date", "Business Name", "Category", "Subcategory", "City",
    "Country", "Neighbourhood", "Full Address", "Postal Code", "Phone Number", "Alternate Phone", "Email",
    "Alternate Email", "Public Contact Person", "Google Maps URL", "Google Business Profile URL",
    "Official Website URL", "Instagram URL", "Facebook URL", "LinkedIn URL", "YouTube URL",
    "WhatsApp URL", "Justdial URL", "IndiaMART URL", "Sulekha URL", "Other Links",
    "Business Description", "Products", "Services", "Operating Hours", "Price Range",
    "Google Rating", "Review Count", "Google Reviews URL", "Website Status",
    "Verification Evidence", "Verification Confidence", "Competitor Summary",
    "Website Opportunity", "Recommended Website Type", "Recommended Pages",
    "Recommended Features", "Personalized Pitch", "Lead Score", "Priority",
    "Estimated Development Price", "Outreach Status", "First Contact Date",
    "Next Follow-up Date", "Quotation Status", "Deal Status", "Deal Value", "Notes",
    # extra transparency columns (scoring breakdown + flags)
    "Website Need Score", "Business Activity Score", "Digital Presence Score",
    "Contact Availability Score", "Estimated Sales Potential", "Disqualifier", "Last Researched"]
RESEARCH = ["Lead ID", "Business Name", "Business Description", "Products", "Services",
    "Customer Segments", "Positioning / USP", "Public Pricing", "Promotions", "Online Booking",
    "Online Ordering", "Delivery", "Establishment Year", "Branches", "Business Size Evidence",
    "Positive Themes", "Common Complaints", "Reputation Summary", "Other Platform Ratings",
    "Current Digital Presence", "Existing Website Quality", "Missing Features",
    "Booking Opportunity", "WhatsApp Opportunity", "Payment Opportunity", "SEO Opportunity",
    "Competitor Comparison", "Development Complexity", "Suggested Package",
    "Pricing Justification", "Maintenance Package", "Sales Angle",
    "WhatsApp Message", "Email Subject", "Email Body", "Instagram DM", "Call Script",
    "Follow-up 1", "Follow-up 2", "Facts vs Analysis Note", "Last Researched"]
LINKS = ["Lead ID", "Business Name", "Google Maps", "Google Business Profile", "Instagram",
    "Facebook", "LinkedIn", "YouTube", "Official Website", "WhatsApp", "Justdial", "IndiaMART",
    "Sulekha", "Google Reviews", "Contact Page", "Photo Gallery", "Logo / Image", "Other Links"]
LINK_SRC = {"Google Maps": "Google Maps URL", "Google Business Profile": "Google Business Profile URL",
    "Instagram": "Instagram URL", "Facebook": "Facebook URL", "LinkedIn": "LinkedIn URL",
    "YouTube": "YouTube URL", "Official Website": "Official Website URL", "WhatsApp": "WhatsApp URL",
    "Justdial": "Justdial URL", "IndiaMART": "IndiaMART URL", "Sulekha": "Sulekha URL",
    "Google Reviews": "Google Reviews URL", "Other Links": "Other Links"}
COMPETITORS = ["Lead ID", "Prospect Name", "Competitor Name", "Competitor Address",
    "Competitor Google Maps URL", "Competitor Website", "Competitor Instagram", "Google Rating",
    "Review Count", "Website Features", "Design Observations", "Gap vs Prospect", "Date Added"]
PIPELINE = ["Lead ID", "Business Name", "Contact Method", "Outreach Date", "Message Sent",
    "Response Received", "Response Summary", "Follow-up Count", "Next Follow-up",
    "Owner Requirements", "Quotation Amount", "Negotiation Status", "Deal Status",
    "Payment Status", "Project Status", "Final Revenue", "Notes"]
SOURCES = ["Lead ID", "Information Field", "Collected Value", "Source Name", "Source URL",
    "Verification Status", "Verification Date", "Confidence Level", "Research Notes"]
SHEETS = {"Master Leads": MASTER, "Detailed Business Research": RESEARCH,
    "Business Links Directory": LINKS, "Competitor Research": COMPETITORS,
    "Sales Pipeline": PIPELINE, "Sources & Verification": SOURCES}

# Columns that belong to the user's selling history: research updates never overwrite them.
SALES_FIELDS = {"Outreach Status", "First Contact Date", "Next Follow-up Date", "Quotation Status",
    "Deal Status", "Deal Value", "Notes", "Lead ID", "Discovery Date"}
URL_COLS = {c for c in MASTER if c.endswith("URL")} | {"Other Links"}
DATE_COLS = {"Discovery Date", "First Contact Date", "Next Follow-up Date", "Outreach Date",
    "Next Follow-up", "Verification Date", "Date Added", "Last Researched"}
MONEY_COLS = {"Deal Value", "Quotation Amount", "Final Revenue"}

WEBSITE_STATUSES = ["NO WEBSITE FOUND", "SOCIAL MEDIA ONLY", "THIRD-PARTY LISTINGS ONLY",
    "OUTDATED WEBSITE", "BROKEN WEBSITE", "FUNCTIONAL WEBSITE", "WEBSITE STATUS UNCERTAIN"]
OUTREACH_STATUSES = ["Not Contacted", "Contacted", "Follow-up Sent", "Responded", "Interested",
    "Not Interested", "Opted Out", "Meeting Scheduled"]
DEAL_STATUSES = ["Open", "Quotation Sent", "Negotiating", "Won", "Lost"]
QUOTE_STATUSES = ["Not Sent", "Requested", "Sent", "Accepted", "Rejected"]
NA, NF = "Not Publicly Available", "Not Found"

PACKAGES = {  # INR ranges (India defaults); other markets: agent supplies estimated_development_price
    "starter": ("Starter (1-3 pages)", 8000, 15000),
    "business": ("Business (5-7 pages)", 15000, 35000),
    "booking": ("Business + Booking/Enquiry", 30000, 60000),
    "catalogue": ("Catalogue + WhatsApp enquiries", 30000, 70000),
    "ecommerce": ("E-commerce / online ordering", 60000, 150000),
}

HFONT = Font(name="Arial", bold=True, color="FFFFFF")
HFILL = PatternFill("solid", fgColor="1F3864")
BODY = Font(name="Arial", size=10)
LINK = Font(name="Arial", size=10, color="0563C1", underline="single")
DATE_FMT = "dd-mmm-yyyy"
SYMBOLS = {"INR": "₹", "USD": "$", "GBP": "£", "EUR": "€", "AUD": "A$", "CAD": "C$", "NZD": "NZ$",
           "SGD": "S$", "AED": "AED ", "JPY": "¥", "ZAR": "R", "BRL": "R$", "MXN": "MX$"}


def currency(wb):
    for prop in wb.custom_doc_props.props:
        if prop.name == "currency":
            return prop.value
    return "INR"  # CRMs created before multi-currency support


def money_fmt(cur):
    return f'"{SYMBOLS.get(cur, cur + " ")}"#,##0'


def migrate(wb):
    """Upgrade older CRMs in place: PIN Code -> Postal Code, add any new columns at the end."""
    for name, cols in SHEETS.items():
        if name not in wb.sheetnames:
            continue
        ws = wb[name]
        for c in ws[1]:
            if c.value == "PIN Code":
                c.value = "Postal Code"
        have = header_map(ws)
        for col in cols:
            if col not in have:
                c = ws.cell(1, ws.max_column + 1, col)
                c.font, c.fill = HFONT, HFILL
                have[col] = c.column
    return wb


def open_wb(path):
    return migrate(load_workbook(path))


def snake(col):
    return re.sub(r"[^a-z0-9]+", "_", col.lower()).strip("_")


def norm_keys(d):
    return {snake(k): v for k, v in d.items()}


# ---------------------------------------------------------------- scoring
def score(lead):
    """Transparent 100-point model (references/lead-scoring.md). Returns dict of columns."""
    ws = (lead.get("website_status") or "").upper()
    s_web = {"NO WEBSITE FOUND": 25, "SOCIAL MEDIA ONLY": 25, "THIRD-PARTY LISTINGS ONLY": 25,
             "BROKEN WEBSITE": 20, "OUTDATED WEBSITE": 15, "WEBSITE STATUS UNCERTAIN": 10}.get(ws, 0)
    s_opp = {"strong": 20, "moderate": 12, "weak": 5}.get((lead.get("opportunity_strength") or "").lower(), 0)
    s_act = {"active": 15, "unclear": 7}.get((lead.get("activity") or "").lower(), 0)
    rating, reviews = float(lead.get("google_rating") or 0), int(lead.get("review_count") or 0)
    s_rep = 10 if rating >= 4.2 and reviews >= 100 else 6 if rating >= 4.0 and reviews >= 30 else 2 if reviews else 0
    s_soc = {"active": 10, "inactive": 5}.get((lead.get("social_activity") or "").lower(), 0)
    has = lambda k: bool(lead.get(k)) and lead.get(k) != NA
    s_con = min(10, (7 if has("phone_number") else 0) + (3 if has("email") else 0))
    est = str(lead.get("establishment_year") or "")
    years = date.today().year - int(est) if est.isdigit() else 0
    branches = int(lead.get("branches") or 1) if str(lead.get("branches") or "1").isdigit() else 1
    s_est = 10 if years >= 3 or branches >= 2 or reviews >= 500 else 6 if reviews >= 100 else 2 if reviews else 0
    total = s_web + s_opp + s_act + s_rep + s_soc + s_con + s_est
    disq = lead.get("disqualifier") or ""
    prio = ("A — Contact First" if total >= 80 else "B — Strong Prospect" if total >= 60
            else "C — Potential Prospect" if total >= 40 else "Low Priority")
    if disq:
        prio = "Low Priority"  # chains, hotels, franchises: buying is decided elsewhere
    elif ws == "FUNCTIONAL WEBSITE" and s_opp < 20:
        # the rubric still awards ~50 pts for reputation/contact to businesses that need nothing
        prio, disq = "Low Priority", "Has a functional website (no strong upsell flagged)"
    return {"Lead Score": total, "Priority": prio,
            "Website Need Score": round((s_web + s_opp) / 45 * 100),
            "Business Activity Score": round((s_act + s_est) / 25 * 100),
            "Digital Presence Score": round((s_soc + (25 - s_web)) / 35 * 100),  # high = already well online
            "Contact Availability Score": s_con * 10,
            "Estimated Sales Potential": "Excluded" if disq else "High" if total >= 75 else "Medium" if total >= 55 else "Low",
            "Disqualifier": disq}


def price(lead, cur="INR"):
    key = (lead.get("suggested_package") or "").lower()
    if cur != "INR" or key not in PACKAGES:  # INR table only fits India
        return lead.get("estimated_development_price") or ""
    name, lo, hi = PACKAGES[key]
    return f"{name}: ₹{lo:,}–₹{hi:,}"


# ---------------------------------------------------------------- dedupe
def norm_name(s):
    s = re.sub(r"[^a-z0-9 ]", " ", (s or "").lower())
    return " ".join(w for w in s.split() if w not in {"the", "and", "pvt", "ltd", "private", "limited"})


def norm_phone(s):
    # last 8 digits: ignores country code / trunk-prefix differences in any country;
    # only used together with a similar-name check
    d = re.sub(r"\D", "", s or "")
    return d[-8:] if len(d) >= 8 else ""


def place_key(url):
    m = re.search(r"place_id:([\w-]+)|cid=(\d+)", url or "")
    return (m.group(1) or m.group(2)) if m else ""


def find_dup(rows, lead):
    """Exact match on Maps place id, phone (+similar name) or name+postal code -> (lead_id, reason).
    Otherwise (None, [ids of near-duplicates]) so the agent can flag them."""
    pk, ph = place_key(lead.get("google_maps_url")), norm_phone(lead.get("phone_number"))
    nm, pin = norm_name(lead.get("business_name")), str(lead.get("postal_code") or "").replace(" ", "").upper()
    country = (lead.get("country") or "").lower()
    possible = []
    for r in rows:
        rn = norm_name(r.get("Business Name"))
        if pk and pk == place_key(r.get("Google Maps URL")):
            return r["Lead ID"], "same Google Maps place"
        # phone alone is not enough: chains share call-centre numbers
        if ph and ph == norm_phone(str(r.get("Phone Number") or "")) and \
                difflib.SequenceMatcher(None, nm, rn).ratio() > 0.5:
            return r["Lead ID"], "same phone"
        same_country = not country or not r.get("Country") or country == str(r["Country"]).lower()
        if pin and same_country and pin == str(r.get("Postal Code") or "").replace(" ", "").upper():
            if nm == rn:
                return r["Lead ID"], "same name + postal code"
            if difflib.SequenceMatcher(None, nm, rn).ratio() > 0.85:
                possible.append(r["Lead ID"])
    return None, possible


# ---------------------------------------------------------------- workbook helpers
def header_map(ws):
    return {c.value: c.column for c in ws[1] if c.value}


def rows_of(ws):
    hm = header_map(ws)
    out = []
    for r in range(2, ws.max_row + 1):
        rec = {h: ws.cell(r, c).value for h, c in hm.items()}
        if any(v not in (None, "") for v in rec.values()):
            rec["_row"] = r
            out.append(rec)
    return out


def first_free_row(ws):
    r = ws.max_row + 1
    while r > 2 and all(c.value in (None, "") for c in ws[r - 1]):
        r -= 1
    return r


def set_cell(ws, row, col_name, value, hm=None):
    hm = hm or header_map(ws)
    c = ws.cell(row, hm[col_name])
    if isinstance(value, str) and value.startswith("http") and " " not in value:
        c.value, c.hyperlink, c.font = value, value, LINK
    else:
        c.value, c.font = value, BODY
        c.hyperlink = None
    if col_name in DATE_COLS and isinstance(value, (date, datetime)):
        c.number_format = DATE_FMT
    if col_name in MONEY_COLS and isinstance(value, (int, float)):
        c.number_format = money_fmt(currency(ws.parent))
    c.alignment = Alignment(vertical="top", wrap_text=col_name not in URL_COLS)
    return c


def parse_date(v):
    if not v or isinstance(v, (date, datetime)):
        return v
    return datetime.strptime(str(v)[:10], "%Y-%m-%d").date()


def style_sheet(ws, cols):
    for i, h in enumerate(cols, 1):
        c = ws.cell(1, i, h)
        c.font, c.fill = HFONT, HFILL
        c.alignment = Alignment(wrap_text=True, vertical="center")
        width = 45 if h in {"Personalized Pitch", "Email Body", "Call Script", "Verification Evidence",
                            "Business Description", "Website Opportunity", "Notes"} else \
            30 if ("URL" in h or h in LINKS[2:] or "Message" in h) else 16
        ws.column_dimensions[get_column_letter(i)].width = width
    ws.freeze_panes = "D2" if ws.title in ("Master Leads",) else "C2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(cols))}5000"
    ws.row_dimensions[1].height = 32


def init(path, cur="INR"):
    from openpyxl.packaging.custom import StringProperty
    wb = Workbook()
    wb.custom_doc_props.append(StringProperty(name="currency", value=cur.upper()))
    wb.remove(wb.active)
    for name, cols in SHEETS.items():
        style_sheet(wb.create_sheet(name), cols)
    ws = wb["Master Leads"]
    hm = header_map(ws)
    for col, opts in [("Website Status", WEBSITE_STATUSES), ("Outreach Status", OUTREACH_STATUSES),
                      ("Deal Status", DEAL_STATUSES), ("Quotation Status", QUOTE_STATUSES)]:
        L = get_column_letter(hm[col])
        dv = DataValidation(type="list", formula1='"' + ",".join(opts) + '"', allow_blank=True)
        ws.add_data_validation(dv)
        dv.add(f"{L}2:{L}5000")
    P = get_column_letter(hm["Priority"])
    for txt, color in [("A —", "C6EFCE"), ("B —", "FFEB9C"), ("C —", "FCE4D6"), ("Low", "E7E6E6")]:
        ws.conditional_formatting.add(f"{P}2:{P}5000", FormulaRule(
            formula=[f'LEFT(${P}2,3)="{txt}"'], fill=PatternFill("solid", fgColor=color)))
    N = get_column_letter(hm["Next Follow-up Date"])
    D = get_column_letter(hm["Deal Status"])
    ws.conditional_formatting.add(f"{N}2:{N}5000", FormulaRule(
        formula=[f'AND(${N}2<>"",${N}2<=TODAY(),${D}2<>"Won",${D}2<>"Lost")'],
        fill=PatternFill("solid", fgColor="FFC7CE")))
    # duplicate-name warning (same name + postal code typed twice by hand)
    B, PIN = get_column_letter(hm["Business Name"]), get_column_letter(hm["Postal Code"])
    ws.conditional_formatting.add(f"{B}2:{B}5000", FormulaRule(
        formula=[f'AND(${B}2<>"",COUNTIFS(${B}$2:${B}$5000,${B}2,${PIN}$2:${PIN}$5000,${PIN}2)>1)'],
        fill=PatternFill("solid", fgColor="F8CBAD")))
    build_dashboard(wb)
    wb.save(path)


def backup(path):
    p = Path(path)
    if not p.exists():
        raise SystemExit(f"{path} not found — run `crm.py --crm {path} init` first")
    bdir = p.parent / "backups"
    bdir.mkdir(exist_ok=True)
    shutil.copy2(p, bdir / f"{p.stem}_{datetime.now():%Y%m%d_%H%M%S_%f}{p.suffix}")


def next_id(rows):
    nums = [int(m.group(1)) for r in rows if (m := re.match(r"LB-(\d+)", str(r.get("Lead ID") or "")))]
    return f"LB-{(max(nums) if nums else 0) + 1:05d}"


def write_row(ws, values, key_col=None):
    """Update the row whose key_col equals values[key_col] (only non-empty values), else append."""
    hm = header_map(ws)
    row = None
    if key_col:
        row = next((r["_row"] for r in rows_of(ws) if r.get(key_col) == values.get(key_col)), None)
    row = row or first_free_row(ws)
    for col, v in values.items():
        if col in hm and v not in (None, ""):
            set_cell(ws, row, col, v, hm)
    return row


# ---------------------------------------------------------------- commands
OUTREACH_KEYS = {"whatsapp": "WhatsApp Message", "email_subject": "Email Subject", "email_body": "Email Body",
                 "instagram_dm": "Instagram DM", "call_script": "Call Script", "followup_1": "Follow-up 1",
                 "followup_2": "Follow-up 2"}


def upsert(path, leads):
    backup(path)
    wb = open_wb(path)
    ws = wb["Master Leads"]
    hm = header_map(ws)
    report = []
    today = date.today()
    for lead in leads:
        lead = norm_keys(lead)
        lead.setdefault("postal_code", lead.get("pin_code") or lead.get("zip_code") or lead.get("postcode"))
        if not lead.get("business_name"):
            raise ValueError(f"lead without business_name: {lead}")
        rows = rows_of(ws)
        lid, why = find_dup(rows, lead)
        vals = {c: lead.get(snake(c)) for c in MASTER if c not in SALES_FIELDS}
        vals.update(score(lead))
        vals["Estimated Development Price"] = price(lead, currency(wb))
        vals["Last Researched"] = today
        if lid:
            row = next(r["_row"] for r in rows if r["Lead ID"] == lid)
            action = f"updated ({why})"
        else:
            lid, row = next_id(rows), first_free_row(ws)
            for c in ("Phone Number", "Email"):
                vals[c] = vals[c] or NA
            vals.update({"Lead ID": lid, "Discovery Date": today, "Outreach Status": "Not Contacted",
                         "Quotation Status": "Not Sent", "Deal Status": "Open"})
            action = "added" + (f" (possible duplicate of {', '.join(why)} — check)" if why else "")
        for col, v in vals.items():
            if v not in (None, ""):
                set_cell(ws, row, col, v, hm)
        if lead.get("notes"):  # notes append, never replace
            old = ws.cell(row, hm["Notes"]).value or ""
            set_cell(ws, row, "Notes", (old + "\n" if old else "") + f"[{today}] {lead['notes']}", hm)
        maps = ws.cell(row, hm["Google Maps URL"]).value
        if isinstance(maps, str) and maps.startswith("http"):  # business name opens Maps
            c = ws.cell(row, hm["Business Name"])
            c.hyperlink, c.font = maps, LINK

        name = ws.cell(row, hm["Business Name"]).value
        r = {c: lead.get(snake(c)) for c in RESEARCH}
        r.update({"Lead ID": lid, "Business Name": name, "Last Researched": today})
        for k, v in (lead.get("outreach") or {}).items():
            if k in OUTREACH_KEYS:
                r[OUTREACH_KEYS[k]] = v
        write_row(wb["Detailed Business Research"], r, "Lead ID")

        lw = wb["Business Links Directory"]
        links = {"Lead ID": lid, "Business Name": name}
        for lc, mc in LINK_SRC.items():
            links[lc] = ws.cell(row, hm[mc]).value or NF
        for lc in ("Contact Page", "Photo Gallery", "Logo / Image"):
            links[lc] = lead.get(snake(lc) + "_url")
        existing = next((x for x in rows_of(lw) if x["Lead ID"] == lid), None)
        for lc in ("Contact Page", "Photo Gallery", "Logo / Image"):
            if not links[lc]:
                links[lc] = (existing or {}).get(lc) or NF
        lrow = write_row(lw, links, "Lead ID")
        if isinstance(maps, str) and maps.startswith("http"):
            c = lw.cell(lrow, 2)
            c.hyperlink, c.font = maps, LINK

        cw = wb["Competitor Research"]
        have = {(x["Lead ID"], norm_name(x["Competitor Name"])) for x in rows_of(cw)}
        for comp in lead.get("competitors") or []:
            comp = norm_keys(comp)
            if (lid, norm_name(comp.get("competitor_name"))) in have:
                continue
            vc = {c: comp.get(snake(c)) for c in COMPETITORS}
            vc.update({"Lead ID": lid, "Prospect Name": name, "Date Added": today})
            write_row(cw, vc)

        sw = wb["Sources & Verification"]
        seen = {(x["Lead ID"], x["Information Field"] or "", x["Source URL"] or "") for x in rows_of(sw)}
        for s in lead.get("sources") or []:
            s = norm_keys(s)
            # empty cells read back as None, JSON gives "": compare as ""
            if (lid, s.get("information_field") or "", s.get("source_url") or "") in seen:
                continue
            v = {c: s.get(snake(c)) for c in SOURCES}
            v.update({"Lead ID": lid, "Verification Date": parse_date(s.get("verification_date")) or today})
            write_row(sw, v)
        report.append((lid, name, action, vals["Lead Score"], vals["Priority"]))
    build_dashboard(wb)
    wb.save(path)
    return report


def get_lead(ws, ident):
    rows = rows_of(ws)
    hit = [r for r in rows if r["Lead ID"] == ident] or \
          [r for r in rows if norm_name(ident) in norm_name(r["Business Name"])]
    if len(hit) != 1:
        raise SystemExit(f"'{ident}' matched {len(hit)} leads" + (": " if hit else "") +
                         ", ".join(f"{r['Lead ID']} {r['Business Name']}" for r in hit) + " — use the Lead ID")
    return hit[0]


def log(path, ident, method, message, response="", summary="", requirements="", next_followup=None,
        outreach_status=None, notes=""):
    backup(path)
    wb = open_wb(path)
    ws = wb["Master Leads"]
    lead = get_lead(ws, ident)
    today = date.today()
    pw = wb["Sales Pipeline"]
    prior = sum(1 for r in rows_of(pw) if r["Lead ID"] == lead["Lead ID"] and r.get("Contact Method") != "Deal update")
    responded = bool(response) and response.lower() != "no"
    status = outreach_status or ("Responded" if responded else "Contacted" if prior == 0 else "Follow-up Sent")
    closed = status in ("Not Interested", "Opted Out")
    nf = None if closed else parse_date(next_followup) or (None if responded else today + timedelta(days=3))
    write_row(pw, {"Lead ID": lead["Lead ID"], "Business Name": lead["Business Name"],
        "Contact Method": method, "Outreach Date": today, "Message Sent": message,
        "Response Received": response or "No", "Response Summary": summary, "Follow-up Count": prior,
        "Next Follow-up": nf, "Owner Requirements": requirements,
        "Deal Status": lead.get("Deal Status"), "Notes": notes})
    r = lead["_row"]
    set_cell(ws, r, "Outreach Status", status)
    if not lead.get("First Contact Date"):
        set_cell(ws, r, "First Contact Date", today)
    set_cell(ws, r, "Next Follow-up Date", nf)
    if status == "Opted Out":
        set_cell(ws, r, "Deal Status", "Lost")
        old = lead.get("Notes") or ""
        set_cell(ws, r, "Notes", (old + "\n" if old else "") + f"[{today}] OPTED OUT — do not contact again")
    build_dashboard(wb)
    wb.save(path)
    return lead["Lead ID"], status, nf


def deal(path, ident, quotation_status=None, deal_status=None, value=None, quotation_amount=None,
         payment_status=None, project_status=None, revenue=None, notes=""):
    backup(path)
    wb = open_wb(path)
    ws = wb["Master Leads"]
    lead = get_lead(ws, ident)
    r = lead["_row"]
    for col, v in [("Quotation Status", quotation_status), ("Deal Status", deal_status), ("Deal Value", value)]:
        if v not in (None, ""):
            set_cell(ws, r, col, v)
    if quotation_status == "Requested" and lead.get("Outreach Status") in (None, "", "Not Contacted", "Contacted",
                                                                            "Follow-up Sent", "Responded"):
        set_cell(ws, r, "Outreach Status", "Interested")
    if deal_status in ("Won", "Lost"):
        set_cell(ws, r, "Next Follow-up Date", None)
    if notes:
        old = lead.get("Notes") or ""
        set_cell(ws, r, "Notes", (old + "\n" if old else "") + f"[{date.today()}] {notes}")
    # deal changes are history too
    write_row(wb["Sales Pipeline"], {"Lead ID": lead["Lead ID"], "Business Name": lead["Business Name"],
        "Contact Method": "Deal update", "Outreach Date": date.today(),
        "Quotation Amount": quotation_amount, "Negotiation Status": quotation_status,
        "Deal Status": deal_status, "Payment Status": payment_status, "Project Status": project_status,
        "Final Revenue": revenue, "Notes": notes or (f"deal value {value}" if value else "")})
    build_dashboard(wb)
    wb.save(path)
    return lead["Lead ID"]


def _d(v):
    return v.date() if isinstance(v, datetime) else v


def query(path, priority=None, city=None, country=None, locality=None, category=None, status=None,
          not_contacted=False, due=False, has_phone=False, has_email=False, has_instagram=False,
          min_reviews=0, website=None, discovered=None, limit=0):
    ws = open_wb(path)["Master Leads"]
    today = date.today()
    out = []
    for r in rows_of(ws):
        g = lambda k: str(r.get(k) or "")
        nfd = _d(r.get("Next Follow-up Date"))
        if priority and not g("Priority").upper().startswith(priority.upper()): continue
        if city and city.lower() not in g("City").lower(): continue
        if country and country.lower() not in g("Country").lower(): continue
        if locality and locality.lower() not in g("Neighbourhood").lower(): continue
        if category and category.lower() not in (g("Category") + " " + g("Subcategory")).lower(): continue
        if status and status.lower() != g("Outreach Status").lower(): continue
        if not_contacted and g("Outreach Status") not in ("", "Not Contacted"): continue
        if due and not (nfd and nfd <= today and g("Deal Status") not in ("Won", "Lost")): continue
        if has_phone and g("Phone Number") in ("", NA): continue
        if has_email and g("Email") in ("", NA): continue
        if has_instagram and not g("Instagram URL").startswith("http"): continue
        if int(r.get("Review Count") or 0) < min_reviews: continue
        if website and not any(w.strip().upper() in g("Website Status") for w in website.split(",")): continue
        if discovered and str(_d(r.get("Discovery Date"))) != discovered: continue
        out.append(r)
    out.sort(key=lambda r: -(r.get("Lead Score") or 0))
    return out[:limit] if limit else out


def export(path, out, **filters):
    keep = {r["Lead ID"] for r in query(path, **filters)}
    wb = open_wb(path)
    for name in SHEETS:
        ws = wb[name]
        kept = [r for r in rows_of(ws) if r.get("Lead ID") in keep]
        hm = header_map(ws)
        # rebuild rows instead of delete_rows: openpyxl leaves hyperlinks on the old cells otherwise
        ws._hyperlinks = []
        for row in ws.iter_rows(min_row=2):
            for c in row:
                c.value, c.hyperlink = None, None
        for i, rec in enumerate(kept, 2):
            for col, v in rec.items():
                if col in hm and v not in (None, ""):
                    set_cell(ws, i, col, v, hm)
        maps_col = {"Master Leads": ("Business Name", "Google Maps URL"),
                    "Business Links Directory": ("Business Name", "Google Maps")}.get(name)
        if maps_col:
            for i in range(2, len(kept) + 2):
                u = ws.cell(i, hm[maps_col[1]]).value
                if isinstance(u, str) and u.startswith("http"):
                    c = ws.cell(i, hm[maps_col[0]])
                    c.hyperlink, c.font = u, LINK
    build_dashboard(wb)
    wb.save(out)
    return len(keep)


# ---------------------------------------------------------------- dashboard
def build_dashboard(wb):
    """Rebuilt on every write: openpyxl drops charts when it re-opens a workbook."""
    if "Dashboard" in wb.sheetnames:
        del wb["Dashboard"]
    d = wb.create_sheet("Dashboard")
    cur = currency(wb)
    ml = wb["Master Leads"]
    hm = header_map(ml)

    def col(name, sheet="Master Leads", headers=None):
        L = get_column_letter((headers or hm)[name] if headers else hm[name])
        return f"'{sheet}'!${L}$2:${L}$5000"
    rev = col("Final Revenue", "Sales Pipeline", {h: i + 1 for i, h in enumerate(PIPELINE)})
    d["A1"] = "Website Sales CRM — Dashboard"
    d["A1"].font = Font(name="Arial", bold=True, size=14)
    d["A2"] = "Every number is a live formula over 'Master Leads' and 'Sales Pipeline'; crm.py rebuilds this sheet on each update."
    d["A2"].font = Font(name="Arial", italic=True, size=9, color="666666")
    lid, ws_, pr, os_, ds = col("Lead ID"), col("Website Status"), col("Priority"), col("Outreach Status"), col("Deal Status")
    kpis = [
        ("Total prospects", f"=COUNTA({lid})"),
        ("No independent website found", f'=COUNTIF({ws_},"NO WEBSITE FOUND")'),
        ("Social-media-only", f'=COUNTIF({ws_},"SOCIAL MEDIA ONLY")'),
        ("Third-party listings only", f'=COUNTIF({ws_},"THIRD-PARTY LISTINGS ONLY")'),
        ("Outdated / broken website", f'=COUNTIF({ws_},"OUTDATED WEBSITE")+COUNTIF({ws_},"BROKEN WEBSITE")'),
        ("Website status uncertain", f'=COUNTIF({ws_},"WEBSITE STATUS UNCERTAIN")'),
        ("Qualified prospects (A+B)", f'=COUNTIF({pr},"A*")+COUNTIF({pr},"B*")'),
        ("Priority A", f'=COUNTIF({pr},"A*")'),
        ("Priority B", f'=COUNTIF({pr},"B*")'),
        ("Priority C", f'=COUNTIF({pr},"C*")'),
        ("Low priority", f'=COUNTIF({pr},"Low*")'),
        ("Public phone available", f'=COUNTA({col("Phone Number")})-COUNTIF({col("Phone Number")},"{NA}")'),
        ("Public email available", f'=COUNTA({col("Email")})-COUNTIF({col("Email")},"{NA}")'),
        ("Leads contacted", f'=COUNTA({lid})-COUNTIF({os_},"Not Contacted")'),
        ("Interested prospects", f'=COUNTIF({os_},"Interested")+COUNTIF({os_},"Meeting Scheduled")'),
        ("Follow-ups due (today or overdue)", f'=COUNTIFS({col("Next Follow-up Date")},"<="&TODAY(),{ds},"<>Won",{ds},"<>Lost")'),
        ("Quotations sent", f'=COUNTIF({col("Quotation Status")},"Sent")+COUNTIF({col("Quotation Status")},"Accepted")+COUNTIF({col("Quotation Status")},"Rejected")'),
        ("Deals won", f'=COUNTIF({ds},"Won")'),
        ("Deals lost", f'=COUNTIF({ds},"Lost")'),
        (f"Total won deal value ({cur})", f'=SUMIF({ds},"Won",{col("Deal Value")})'),
        (f"Collected revenue ({cur})", f"=SUM({rev})"),
    ]
    for c, t in ((d["A4"], "Metric"), (d["B4"], "Value")):
        c.value, c.font, c.fill = t, HFONT, HFILL
    for i, (k, f) in enumerate(kpis, 5):
        d.cell(i, 1, k).font = BODY
        c = d.cell(i, 2, f)
        c.font = BODY
        c.number_format = money_fmt(cur) if k.endswith(f"({cur})") else "0"
    rows = rows_of(ml)
    tables, c0 = [], 4
    for title, field in [("Leads by country", "Country"), ("Leads by city", "City"), ("Leads by locality", "Neighbourhood"),
                         ("Leads by category", "Category")]:
        vals = sorted({str(r.get(field)) for r in rows if r.get(field)}) or ["(none yet)"]
        L = get_column_letter(c0)
        for cc, t in ((d.cell(4, c0), title), (d.cell(4, c0 + 1), "Leads")):
            cc.value, cc.font, cc.fill = t, HFONT, HFILL
        for i, v in enumerate(vals, 5):
            d.cell(i, c0, v).font = BODY
            d.cell(i, c0 + 1, f"=COUNTIF({col(field)},{L}{i})").font = BODY
        tables.append((title, c0, len(vals)))
        d.column_dimensions[L].width = 24
        d.column_dimensions[get_column_letter(c0 + 1)].width = 8
        c0 += 3
    chart_row = max(len(kpis), max(n for *_, n in tables)) + 7
    for k, (title, cstart, n) in enumerate(tables):
        ch = BarChart()
        ch.type, ch.style = "bar", 10
        ch.title = title
        ch.add_data(Reference(d, min_col=cstart + 1, min_row=4, max_row=4 + n), titles_from_data=True)
        ch.set_categories(Reference(d, min_col=cstart, min_row=5, max_row=4 + n))
        ch.roundedCorners = False
        ch.legend = None
        ch.title.overlay = False
        ch.x_axis.delete = False
        ch.y_axis.delete = False
        ch.height, ch.width = 7, 11
        d.add_chart(ch, f"{get_column_letter(1 + k * 7)}{chart_row}")
    note = d.cell(chart_row + 16, 1, "Legend: in 'Master Leads' you may edit the sales columns (Outreach Status → Notes) "
                  "by hand; research columns are refreshed by the agent. Priority colours: green A, yellow B, "
                  "orange C, grey Low. Red Next Follow-up = due. Orange Business Name = duplicate name + postal code.")
    note.font = Font(name="Arial", size=9, italic=True)
    d.column_dimensions["A"].width = 34
    d.column_dimensions["B"].width = 12


# ---------------------------------------------------------------- CLI
def print_rows(rows, fmt):
    cols = ["Lead ID", "Business Name", "Neighbourhood", "City", "Category", "Phone Number",
            "Website Status", "Lead Score", "Priority", "Outreach Status", "Next Follow-up Date"]
    s = lambda v: "" if v is None else str(_d(v))
    if fmt == "json":
        print(json.dumps([{c: s(r.get(c)) for c in cols} for r in rows], ensure_ascii=False, indent=1))
        return
    print(" | ".join(cols))
    for r in rows:
        print(" | ".join(s(r.get(c)) for c in cols))
    print(f"({len(rows)} leads)")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--crm", default="website_sales_crm.xlsx", help="path to the CRM workbook")
    sp = p.add_subparsers(dest="cmd", required=True)
    ini = sp.add_parser("init")
    ini.add_argument("--currency", default="INR", help="ISO code of the market's currency, e.g. INR, USD, GBP, EUR, AED")
    sp.add_parser("refresh")
    u = sp.add_parser("upsert"); u.add_argument("json_file")
    lg = sp.add_parser("log", help="record an outreach message the USER has sent")
    for a in ("lead", "method", "message"): lg.add_argument(a)
    for a in ("--response", "--summary", "--requirements", "--status", "--notes"):
        lg.add_argument(a, default="")
    lg.add_argument("--next-followup", help="YYYY-MM-DD (default: +3 days when no response)")
    dl = sp.add_parser("deal"); dl.add_argument("lead")
    dl.add_argument("--quotation-status", choices=QUOTE_STATUSES)
    dl.add_argument("--deal-status", choices=DEAL_STATUSES)
    for a in ("--payment-status", "--project-status", "--notes"):
        dl.add_argument(a)
    for a in ("--value", "--quotation-amount", "--revenue"):
        dl.add_argument(a, type=float)
    for name in ("query", "export"):
        q = sp.add_parser(name)
        if name == "export": q.add_argument("out")
        for a in ("--priority", "--city", "--country", "--locality", "--category", "--status", "--discovered"):
            q.add_argument(a)
        q.add_argument("--website", help="comma list, e.g. 'NO WEBSITE,SOCIAL MEDIA ONLY'")
        for a in ("--not-contacted", "--due", "--has-phone", "--has-email", "--has-instagram"):
            q.add_argument(a, action="store_true")
        q.add_argument("--min-reviews", type=int, default=0)
        if name == "query":
            q.add_argument("--limit", type=int, default=0)
            q.add_argument("--format", choices=["table", "json"], default="table")
    a = p.parse_args(argv)
    flt = lambda: {k: getattr(a, k) for k in ("priority", "city", "country", "locality", "category", "status", "not_contacted",
                   "due", "has_phone", "has_email", "has_instagram", "min_reviews", "website", "discovered")}
    if a.cmd == "init":
        if Path(a.crm).exists():
            sys.exit(f"{a.crm} exists — refusing to overwrite your CRM")
        init(a.crm, a.currency); print(f"created {a.crm} (currency {a.currency.upper()})")
    elif a.cmd == "refresh":
        backup(a.crm); wb = open_wb(a.crm); build_dashboard(wb); wb.save(a.crm); print("dashboard rebuilt")
    elif a.cmd == "upsert":
        data = json.loads(Path(a.json_file).read_text(encoding="utf-8"))
        for lid, name, action, s, pr in upsert(a.crm, data if isinstance(data, list) else [data]):
            print(f"{lid} | {name} | {action} | score {s} | {pr}")
    elif a.cmd == "log":
        lid, st, nf = log(a.crm, a.lead, a.method, a.message, a.response, a.summary, a.requirements,
                          a.next_followup, a.status or None, a.notes)
        print(f"{lid}: status={st}, next follow-up={nf}")
    elif a.cmd == "deal":
        print(deal(a.crm, a.lead, a.quotation_status, a.deal_status, a.value, a.quotation_amount,
                   a.payment_status, a.project_status, a.revenue, a.notes or ""), "updated")
    elif a.cmd == "query":
        print_rows(query(a.crm, limit=a.limit, **flt()), a.format)
    elif a.cmd == "export":
        print(f"exported {export(a.crm, a.out, **flt())} leads to {a.out}")


if __name__ == "__main__":
    main()
