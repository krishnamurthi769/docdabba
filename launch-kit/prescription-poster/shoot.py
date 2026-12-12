"""Renders poster.html into one PNG per platform size. Run: python shoot.py"""
import pathlib

from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
FORMATS = {
    "post": (1080, 1350, "two_words_post_1080x1350.png"),      # Instagram / Facebook feed, LinkedIn
    "story": (1080, 1920, "two_words_story_1080x1920.png"),    # Stories, Reels cover, WhatsApp status
    "square": (1080, 1080, "two_words_square_1080x1080.png"),  # WhatsApp share, Google Business, X
    "wide": (1600, 900, "two_words_wide_1600x900.png"),        # X, LinkedIn, Facebook link, YouTube community
}

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome")
    for f, (w, h, name) in FORMATS.items():
        page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
        page.goto(HERE.joinpath("poster.html").as_uri() + f"?f={f}", wait_until="networkidle")
        page.wait_for_selector("body[data-ready='1']")
        page.locator("#canvas").screenshot(path=str(HERE / name))
        print("wrote", name)
        page.close()
    browser.close()
