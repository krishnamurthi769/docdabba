"""Renders campaign.html into four 1080 x 1350 PNGs."""
import pathlib

from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
NAMES = {"p1": "01_everyones_a_dietitian.png", "p2": "02_bill_agrees_with_doctor.png", "p3": "03_khichdi_again.png", "p4": "04_amma_on_duty.png"}

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome")
    page = browser.new_page(viewport={"width": 1080, "height": 1350})
    page.goto(HERE.joinpath("campaign.html").as_uri(), wait_until="networkidle")
    page.wait_for_selector("body[data-ready='1']")
    for sid, name in NAMES.items():
        page.evaluate("id => document.querySelectorAll('svg').forEach(s => s.style.display = s.id === id ? 'block' : 'none')", sid)
        page.locator(f"#{sid}").screenshot(path=str(HERE / name))
        print("wrote", name)
    browser.close()
