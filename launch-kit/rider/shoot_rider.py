"""Renders rider.html into the post (1080 x 1350) and story (1080 x 1920) PNGs."""
import pathlib

from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome")
    page = browser.new_page(viewport={"width": 1080, "height": 1920})
    page.goto(HERE.joinpath("rider.html").as_uri())
    page.wait_for_selector("body[data-ready='1']")
    for sid, name in (("post", "rider_post.png"), ("story", "rider_story.png")):
        # show one poster at a time, so the whole of it fits the window
        page.evaluate("id => document.querySelectorAll('svg').forEach(s => s.style.display = s.id === id ? 'block' : 'none')", sid)
        page.locator(f"#{sid}").screenshot(path=str(HERE / name))
        print("wrote", name)
    browser.close()
