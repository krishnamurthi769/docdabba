"""Real DocDabba screens, with a made-up patient, saved at high resolution with the boxes to highlight."""
import json, os, subprocess, sys, threading, time, urllib.request

V = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(V)
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, S + "/be4/tests")
import mock_openai  # noqa: E402
from playwright.sync_api import expect, sync_playwright  # noqa: E402

OUT = V + "/shots"
os.makedirs(OUT, exist_ok=True)
srv = mock_openai.serve(8199)
threading.Thread(target=srv.serve_forever, daemon=True).start()
for f in ("v.db", "v.db-wal", "v.db-shm"):
    if os.path.exists(f"{V}/{f}"):
        os.remove(f"{V}/{f}")
open(V + "/offset.txt", "w").write("0 10")
open(V + "/run_api.py", "w").write(f'''
import sys, datetime as dt
sys.path.insert(0, r"{S}/be4")
import dates
def clock():
    d, h = open(r"{V}/offset.txt").read().split()
    return (dt.datetime.now(dates.IST) + dt.timedelta(days=int(d))).replace(hour=int(h), minute=0)
dates.clock = clock
import uvicorn, main
uvicorn.run(main.app, port=8100, log_level="error")
''')
env = dict(os.environ, OPENAI_BASE_URL="http://127.0.0.1:8199/v1", OPENAI_API_KEY="test", OPENAI_MODEL="gpt-4o", ADMIN_PIN="482913", WHATSAPP_NUMBER="919000000000",
           UPI_ID="docdabba@testbank", TASTE_BOX_PRICE="120", CAREGIVER_MEAL_PRICE="90", FRUIT_BOWL_PRICE="50", EXTRA_SOUP_PRICE="45", COCONUT_WATER_PRICE="40",
           DATABASE_URL=f"sqlite:///{V}/v.db".replace("\\", "/"), CORS_ORIGINS="http://localhost:3100")
api = subprocess.Popen([r"D:\dd\backend\.venv\Scripts\python.exe", V + "/run_api.py"], cwd=S + "/be4", env=env)
web = subprocess.Popen(["node", "node_modules/next/dist/bin/next", "start", "-p", "3100"], cwd=S + "/fe4", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
U = "http://localhost:3100"
BOXES = {}
DOC = S + "/bench/docs/01_typhoid_rx_1.jpg"


def clock(day, hour=10):
    open(V + "/offset.txt", "w").write(f"{day} {hour}")


def shot(pg, name, focus=None):
    pg.wait_for_timeout(500)
    pg.screenshot(path=f"{OUT}/{name}.png")
    vp = pg.viewport_size
    entry = {"w": vp["width"], "h": vp["height"], "boxes": {}}
    for key, loc in (focus or {}).items():
        bb = loc.bounding_box()
        if bb:
            entry["boxes"][key] = [round(bb["x"]), round(bb["y"]), round(bb["width"]), round(bb["height"])]
    BOXES[name] = entry
    print("captured", name, entry["boxes"])


try:
    for url in (U, "http://localhost:8100/api/v1/health"):
        for _ in range(60):
            try:
                urllib.request.urlopen(url, timeout=2); break
            except Exception:
                time.sleep(.5)
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        desk = b.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=2)
        mob = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=3, is_mobile=True, has_touch=True)
        fam, adm, ph = desk.new_page(), desk.new_page(), mob.new_page()

        # home
        fam.goto(U, wait_until="networkidle")
        shot(fam, "home")
        # the scanner, filled in
        fam.get_by_role("button", name="Upload Prescription & Book").click()
        d = fam.get_by_role("dialog")
        d.locator("input[type=file]").first.set_input_files(DOC)
        d.get_by_label("Patient name").fill("Lakshmi Rao")
        d.get_by_label("Phone / WhatsApp number").fill("9876543210")
        d.get_by_label("Delivery address").fill("12 Temple Street, Sampleville")
        d.get_by_role("checkbox").check()
        shot(fam, "scan_form", {"scan_box": d.get_by_role("list", name="Pages to scan").locator("xpath=..")})
        d.get_by_role("button", name="Scan prescription").click()
        expect(d.get_by_text("Here is what we matched")).to_be_visible(timeout=60000)
        shot(fam, "scan_result", {"result_plan": d.locator("div.border-sage").first})
        notes = d.get_by_role("heading", name="Safety notes").locator("xpath=..")
        notes.scroll_into_view_if_needed()
        d.evaluate("e => e.scrollTop = e.scrollTop + 120")
        shot(fam, "scan_notes", {"result_notes": notes})
        d.get_by_role("button", name="Confirm & Send to Dietitian").click()
        expect(d.get_by_text("Your booking reference")).to_be_visible(timeout=20000)
        ref = d.locator("dd").first.inner_text()

        # the dietitian
        adm.goto(U + "/admin", wait_until="networkidle")
        adm.get_by_label("Your name").fill("Dr. Meera (RD)")
        adm.get_by_label("PIN").fill("482913")
        adm.get_by_role("button", name="Sign in").click()
        adm.get_by_role("button", name="Lakshmi Rao").click(timeout=20000)
        shot(adm, "admin_review", {"next_step": adm.locator("p", has_text="Next step:")})
        adm.get_by_role("button", name="Approve & Ask for Payment").click()
        expect(adm.locator("p", has_text="Next step:")).to_contain_text("Waiting", timeout=20000)
        adm.get_by_role("checkbox", name="I have seen").check()
        adm.get_by_role("button", name="Confirm payment").click()
        expect(adm.locator("p", has_text="Next step:")).to_contain_text("Paid", timeout=20000)
        adm.get_by_role("button", name=__import__("re").compile("^Messages")).click()
        shot(adm, "messages", {"first": adm.locator("li").filter(has_text="Lakshmi").first})

        # the family on a phone
        ph.goto(U + "/track", wait_until="networkidle")
        ph.get_by_label("Booking reference").fill(ref)
        ph.get_by_label("Mobile number").fill("9876543210")
        ph.get_by_role("button", name="See my order").click()
        strip = ph.get_by_role("navigation", name="Days")
        expect(strip).to_be_visible(timeout=20000)
        strip.get_by_role("button").nth(1).click()
        plan = ph.get_by_role("region", name="Your plan")
        ph.evaluate("y => window.scrollTo(0, y)", plan.bounding_box()["y"] + ph.evaluate("window.scrollY") - 12)
        shot(ph, "track_day", {"strip": strip})
        ph.get_by_role("button", name=__import__("re").compile("^Change")).first.click()
        radios = ph.locator("fieldset").filter(has=ph.get_by_role("radio")).first
        radios.scroll_into_view_if_needed()
        ph.evaluate("window.scrollBy(0, -140)")
        shot(ph, "track_change", {"radios": radios})
        ph.get_by_role("radio").nth(1).click()
        ph.wait_for_timeout(800)
        ph.get_by_role("button", name="+ Add an extra to the 7:00 PM box").click()
        offers = ph.locator("div.bg-sand", has_text="Paid at the door").first
        offers.scroll_into_view_if_needed()
        ph.evaluate("window.scrollBy(0, -160)")
        shot(ph, "track_extras", {"extras": offers})
        offers.get_by_role("button", name=__import__("re").compile("^Add Caregiver")).click()
        ph.wait_for_timeout(800)
        # phone: the scanner
        p2 = mob.new_page()
        p2.goto(U, wait_until="networkidle")
        p2.get_by_role("button", name="Upload Prescription & Book").click()
        dd = p2.get_by_role("dialog")
        dd.locator("input[type=file]").first.set_input_files(DOC)
        dd.get_by_label("Patient name").fill("Lakshmi Rao")
        shot(p2, "m_scan")

        # the kitchen, the next morning
        clock(1, 9)
        adm.get_by_role("button", name="Kitchen & delivery").click()
        adm.get_by_role("button", name="Kitchen sheet").click()
        expect(adm.get_by_text("Box labels")).to_be_visible(timeout=20000)
        shot(adm, "kitchen", {"totals": adm.locator("table").first.locator("xpath=..")})
        adm.get_by_role("button", name="Deliveries").click()
        shot(adm, "deliveries", {"stop": adm.locator("li", has_text=ref).first})
        clock(0)
        # the menu page
        fam.goto(U + "/menu", wait_until="networkidle")
        shot(fam, "menu", {"days": fam.get_by_role("navigation", name="Days")})
        b.close()
    json.dump(BOXES, open(V + "/shots/boxes.json", "w"), indent=1)
finally:
    api.kill(); web.kill(); srv.shutdown()
