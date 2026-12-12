"""Writes the protocol list the website shows.  python export_protocols.py [path]"""
import json
import sys
from pathlib import Path

from cooking import site_recipes
from dishes import DISHES, contains
from main import protocol_out
from protocols import PACKAGES, PERSONAL, PROTOCOLS


def site_data() -> dict:
    return {
        "protocols": [protocol_out(p) for p in PROTOCOLS.values()],
        "personal": [{"code": c, "name": n, "why": w} for c, (n, w) in PERSONAL.items()],
        "calendars": {p.code: p.calendar for p in PROTOCOLS.values()},
        "recipes": site_recipes(),
        "contains": {d.name: contains(d.name) for d in DISHES.values()},
        "packages": [{"code": c, "name": n, "price": p} for c, (n, p) in PACKAGES.items()],
    }


if __name__ == "__main__":
    default = Path(__file__).resolve().parents[1] / "frontend" / "lib" / "protocols.json"
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else default
    target.write_text(json.dumps(site_data(), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {target}")
