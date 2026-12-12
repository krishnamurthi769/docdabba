"""Renders teaser.html into teaser_post.png (1080 x 1350) and teaser_story.png (1080 x 1920)."""
import pathlib

from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome")
    page = browser.new_page(viewport={"width": 1080, "height": 1920})
    page.goto(HERE.joinpath("teaser.html").as_uri(), wait_until="networkidle")
    page.wait_for_selector("body[data-ready='1']")
    for sid in ("post", "story"):
        page.evaluate("id => document.querySelectorAll('svg').forEach(s => s.style.display = s.id === id ? 'block' : 'none')", sid)
        page.locator(f"#{sid}").screenshot(path=str(HERE / f"teaser_{sid}.png"))
        print(f"wrote teaser_{sid}.png")
    browser.close()
