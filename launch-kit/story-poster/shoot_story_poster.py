"""Renders story.html into story_poster.png (1080 x 1920)."""
import pathlib

from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome")
    page = browser.new_page(viewport={"width": 1080, "height": 1920})
    page.goto(HERE.joinpath("story.html").as_uri(), wait_until="networkidle")
    page.wait_for_selector("body[data-ready='1']")
    page.locator("#poster").screenshot(path=str(HERE / "story_poster.png"))
    browser.close()
print("wrote story_poster.png")
