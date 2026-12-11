#!/usr/bin/env python3
"""Self-test for crm.py on synthetic data. Run: python test_crm.py  (exit 0 = all passed)."""
import sys, tempfile, zipfile
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import crm
from openpyxl import load_workbook

MAPS = "https://www.google.com/maps/place/?q=place_id:TESTPLACE1"


def lead(**kw):
    base = {"business_name": "Test Bakery", "city": "Bengaluru", "neighbourhood": "HSR Layout",
            "category": "Bakery", "country": "India", "pin_code": "560102", "phone_number": "+91 90000 00001",
            "google_maps_url": MAPS, "instagram_url": "https://www.instagram.com/testbakery/",
            "google_rating": 4.5, "review_count": 320, "website_status": "SOCIAL MEDIA ONLY",
            "opportunity_strength": "strong", "activity": "active", "social_activity": "active",
            "suggested_package": "catalogue",
            "competitors": [{"competitor_name": "Rival Cakes", "competitor_website": "https://example.com/"}],
            "sources": [{"information_field": "Phone", "collected_value": "+91 90000 00001",
                         "source_name": "Google Maps", "source_url": MAPS},
                        {"information_field": "Website", "collected_value": "None found",
                         "source_name": "Web search", "source_url": ""}]}
    base.update(kw)
    return base


def main():
    d = Path(tempfile.mkdtemp())
    p = str(d / "crm.xlsx")
    crm.init(p)
    wb = load_workbook(p)
    assert wb.sheetnames == list(crm.SHEETS) + ["Dashboard"], wb.sheetnames

    # scoring: 25+20+15+10+10+7+6 = 93 -> A
    r = crm.upsert(p, [lead()])
    assert r[0][0] == "LB-00001" and r[0][3] == 93 and r[0][4].startswith("A"), r

    # duplicate by Maps place id, even with a differently spelled name -> update, not add
    r = crm.upsert(p, [lead(business_name="TEST BAKERY & Cafe", review_count=400, notes="refreshed")])
    assert r[0][0] == "LB-00001" and r[0][2].startswith("updated"), r
    # duplicate by phone + similar name, no maps url
    r = crm.upsert(p, [lead(google_maps_url="", business_name="Test Bakery HSR")])
    assert r[0][0] == "LB-00001", r
    # different business, same PIN -> new id; functional website -> Low
    r = crm.upsert(p, [lead(business_name="Zed Gym", google_maps_url="", phone_number="", category="Gym",
                            website_status="FUNCTIONAL WEBSITE", opportunity_strength="weak", competitors=[],
                            sources=[])])
    assert r[0][0] == "LB-00002" and r[0][4] == "Low Priority", r

    # outreach history + a research refresh must not wipe it
    crm.log(p, "LB-00001", "WhatsApp", "Hi! ...")
    crm.log(p, "Test Bakery", "WhatsApp", "Following up", response="Yes", summary="Owner interested",
            outreach_status="Interested", next_followup=str(date.today()))
    crm.deal(p, "LB-00001", quotation_status="Requested", notes="wants quotation")
    crm.upsert(p, [lead(review_count=999)])
    ws = load_workbook(p)["Master Leads"]
    row = next(x for x in crm.rows_of(ws) if x["Lead ID"] == "LB-00001")
    assert row["Outreach Status"] == "Interested", row["Outreach Status"]
    assert row["Quotation Status"] == "Requested"
    assert row["Review Count"] == 999
    assert "refreshed" in row["Notes"] and "wants quotation" in row["Notes"]
    assert crm._d(row["First Contact Date"]) == date.today()
    pipe = crm.rows_of(load_workbook(p)["Sales Pipeline"])
    assert len(pipe) == 3 and pipe[1]["Follow-up Count"] == 1, pipe

    # child sheets are de-duplicated
    wb = load_workbook(p)
    assert len(crm.rows_of(wb["Competitor Research"])) == 1
    assert len(crm.rows_of(wb["Sources & Verification"])) == 2  # incl. empty-URL source, not duplicated
    assert len(crm.rows_of(wb["Business Links Directory"])) == 2

    # hyperlinks: business name -> maps, instagram clickable, missing link marked
    hm = crm.header_map(wb["Master Leads"])
    assert wb["Master Leads"].cell(2, hm["Business Name"]).hyperlink.target == MAPS
    assert wb["Master Leads"].cell(2, hm["Instagram URL"]).hyperlink.target.startswith("https://www.instagram")
    lhm = crm.header_map(wb["Business Links Directory"])
    assert wb["Business Links Directory"].cell(2, lhm["Facebook"]).value == crm.NF

    # queries
    assert [x["Lead ID"] for x in crm.query(p, due=True)] == ["LB-00001"]
    assert [x["Lead ID"] for x in crm.query(p, not_contacted=True)] == ["LB-00002"]
    assert [x["Lead ID"] for x in crm.query(p, priority="A")] == ["LB-00001"]
    assert crm.query(p, has_email=True) == []

    # won deal + revenue, opt-out
    crm.deal(p, "LB-00001", deal_status="Won", value=15000, revenue=7500, quotation_status="Accepted")
    crm.log(p, "LB-00002", "Phone", "Intro call", response="Yes", outreach_status="Opted Out")
    row2 = next(x for x in crm.rows_of(load_workbook(p)["Master Leads"]) if x["Lead ID"] == "LB-00002")
    assert row2["Deal Status"] == "Lost" and row2["Next Follow-up Date"] is None and "OPTED OUT" in row2["Notes"]

    # export filtered copy keeps links pointing at the right rows
    out = str(d / "gym.xlsx")
    assert crm.export(p, out, category="Gym") == 1
    ew = load_workbook(out)["Master Leads"]
    assert ew.cell(2, hm["Lead ID"]).value == "LB-00002" and ew.cell(3, 1).value is None
    assert ew.cell(2, hm["Business Name"]).hyperlink is None  # LB-00002 has no maps url

    # backups made; charts present in the saved file
    assert len(list((d / "backups").glob("*.xlsx"))) >= 8
    assert sum("charts/chart" in n for n in zipfile.ZipFile(p).namelist()) == 4

    # --- global: another country + currency, zip_code alias, country filter
    us = str(d / "us.xlsx")
    crm.init(us, "USD")
    r = crm.upsert(us, [lead(business_name="Joe's Barbers", country="USA", city="Austin", pin_code=None,
                             zip_code="78701", phone_number="+1 (512) 555-0147", google_maps_url="",
                             suggested_package="booking", estimated_development_price="$1,500–3,000 (local rates)")])
    r2 = crm.upsert(us, [lead(business_name="Joes Barbers", country="USA", city="Austin", pin_code=None,
                              zip_code="78701", phone_number="512-555-0147", google_maps_url="")])
    assert r2[0][0] == r[0][0], (r, r2)  # same phone ignoring +1 / formatting
    wbu = load_workbook(us)
    hu = crm.header_map(wbu["Master Leads"])
    rowu = crm.rows_of(wbu["Master Leads"])[0]
    assert rowu["Postal Code"] == "78701" and rowu["Country"] == "USA"
    assert rowu["Estimated Development Price"].startswith("$1,500")  # INR packages not applied outside India
    crm.deal(us, r[0][0], deal_status="Won", value=2000)
    assert '"$"' in load_workbook(us)["Master Leads"].cell(2, hu["Deal Value"]).number_format
    assert [x["Lead ID"] for x in crm.query(us, country="usa")] == [r[0][0]]
    assert crm.query(p, country="usa") == []

    # --- migration: an old CRM with "PIN Code" and no Country column still works
    old = str(d / "old.xlsx")
    crm.init(old)
    wo = load_workbook(old); ws_o = wo["Master Leads"]
    hm_o = crm.header_map(ws_o)
    ws_o.cell(1, hm_o["Postal Code"]).value = "PIN Code"
    ws_o.delete_cols(hm_o["Country"])
    wo.save(old)
    crm.upsert(old, [lead()])
    ho = crm.header_map(load_workbook(old)["Master Leads"])
    assert "Postal Code" in ho and "Country" in ho and "PIN Code" not in ho
    assert crm.upsert(old, [lead()])[0][2].startswith("updated")
    print(f"ALL TESTS PASSED ({p})")
    return p


if __name__ == "__main__":
    main()
