"""Renders rider_art.html into the post (1080 x 1350) and story (1080 x 1920) PNGs."""
import pathlib

from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome")
    page = browser.new_page(viewport={"width": 1080, "height": 1920})
    page.goto(HERE.joinpath("rider_art.html").as_uri())
    page.wait_for_selector("body[data-ready='1']")
    for sid, name in (("post", "rider_art_post.png"), ("story", "rider_art_story.png")):
        # show one poster at a time, so the whole of it fits the window
        page.evaluate("id => document.querySelectorAll('svg').forEach(s => s.style.display = s.id === id ? 'block' : 'none')", sid)
        page.locator(f"#{sid}").screenshot(path=str(HERE / name))
        print("wrote", name)
    # the sticker elements, each as a transparent PNG
    (HERE / "elements").mkdir(exist_ok=True)
    page.goto(HERE.joinpath("elements.html").as_uri())
    page.wait_for_selector("body[data-ready='1']")
    for el in page.locator("svg.el").all():
        name = el.get_attribute("id")[3:]
        el.screenshot(path=str(HERE / "elements" / f"{name}.png"), omit_background=True)
        print("wrote elements/" + name + ".png")
    browser.close()
