"""Recipes match their dishes, never promise a cure, and family recipes are seen only after a dietitian approves them."""
import re

import pytest

import cooking
import main
from database import CookingHelp, FamilyRecipe, SessionLocal
from dishes import DISHES, allergen_tags
from protocols import PROTOCOLS
from recipes import R
from test_api import auth, clean, client  # noqa: F401
from test_fulfilment import fresh  # noqa: F401


def text(rec):
    return " ".join([*rec.ingredients, *rec.steps, rec.serve])


def test_every_dish_has_a_recipe_and_nothing_else_does():
    assert set(R) == set(DISHES)
    for dish_id, rec in R.items():
        assert rec.ingredients and rec.steps and rec.serve and 1 <= rec.minutes <= 60, dish_id


@pytest.mark.parametrize("dish_id", sorted(DISHES))
def test_a_recipe_holds_no_allergen_its_dish_does_not_declare(dish_id):
    # The menu tells families what a dish contains. The recipe must not add anything the label does not say.
    found = allergen_tags(" ".join(R[dish_id].ingredients))
    assert found <= DISHES[dish_id].tags, (dish_id, found - DISHES[dish_id].tags)


@pytest.mark.parametrize("dish_id", sorted(DISHES))
def test_no_hidden_fat_spice_or_raw_onion(dish_id):
    words = " ".join(R[dish_id].ingredients).lower()
    for bad in ("chilli", "chili", "garam masala", "onion", "tomato", "hing", "asafoetida", "cream", "butter ", "refined oil", "sugar"):
        assert bad not in words, (dish_id, bad)
    if "fat" not in DISHES[dish_id].tags:
        assert not re.search(r"\b(?:ghee|oil|butter)\b", words), dish_id


@pytest.mark.parametrize("code", sorted(PROTOCOLS))
def test_no_recipe_breaks_the_red_list_of_a_menu_it_is_on(code):
    p = PROTOCOLS[code]
    for s in p.stages:
        for menu in s.menus:
            for dish_id in {i for part in menu for i in part}:
                for avoid in p.avoid:
                    hit = re.search(rf"\b(?:{avoid.pattern})\b", text(R[dish_id]), re.IGNORECASE)
                    in_name = re.search(rf"\b(?:{avoid.pattern})\b", DISHES[dish_id].name, re.IGNORECASE)
                    assert not hit or in_name, (code, dish_id, avoid.title, hit and hit.group(0))


def test_no_recipe_promises_a_cure():
    for dish_id, rec in R.items():
        assert not cooking.claims_in(text(rec)), dish_id


@pytest.mark.parametrize("words,found", [
    ("This cures typhoid", ["cures"]), ("Heals the gut fast", ["heals"]), ("A home remedy", ["remedy"]), ("Boosts immunity", ["boosts", "immunity"]),
    ("Soft moong dal, cooked well", []), ("Good for recovery", []),
])
def test_cure_words_are_caught(words, found):
    assert cooking.claims_in(words) == found


def test_site_recipes_list_conditions_and_allergens():
    rows = {x["id"]: x for x in cooking.site_recipes()}
    assert "typhoid" in rows["khichdi_thin"]["conditions"]
    assert rows["curd_rice"]["contains"] == ["milk"]
    for x in rows.values():
        assert set(x["conditions"]) <= set(PROTOCOLS)


# ---- learning to cook
HELP = dict(name="Asha Test", phone="98765 43210", dishes=["khichdi", "moong_soup"], how="video", when="Weekday evenings", consent=True)


def test_cooking_help_reaches_staff_and_is_closed(client, auth):  # noqa: F811
    assert client.post("/api/v1/cooking-help", json=HELP).status_code == 201
    rows = client.get("/api/v1/cooking-help/requests", headers=auth).json()
    assert rows[0]["dishes"] == ["khichdi", "moong_soup"] and rows[0]["phone"] == "+919876543210" and rows[0]["state"] == "NEW"
    url = f"/api/v1/cooking-help/requests/{rows[0]['id']}/done"
    assert client.post(url, headers=auth).status_code == 200 and client.post(url, headers=auth).status_code == 404


@pytest.mark.parametrize("bad", [dict(dishes=[]), dict(dishes=["biryani"]), dict(how="visit"), dict(consent=False), dict(phone="123"), dict(dishes=["khichdi"] * 6)])
def test_bad_cooking_help(client, bad):  # noqa: F811
    assert client.post("/api/v1/cooking-help", json={**HELP, **bad}).status_code == 422


# ---- family recipes
SHARE = dict(name="Asha Test", phone="98765 43210", title="Grandma's moong dal soup", ingredients="Moong dal\nWater\nJeera\nSalt",
             method="Wash the dal, cook it soft, whisk thin, add jeera and salt.", suggested_for="After fever", consent=True)


def test_family_recipes_are_hidden_until_approved_and_lose_the_phone(client, auth):  # noqa: F811
    assert client.post("/api/v1/family-recipes", json=SHARE).status_code == 201
    assert client.get("/api/v1/family-recipes").json() == []
    row = client.get("/api/v1/family-recipes/review", headers=auth).json()[0]
    assert row["state"] == "PENDING" and row["phone"] == "+919876543210" and row["may_contain"] == []
    url = f"/api/v1/family-recipes/{row['id']}"
    assert client.post(url, json={"action": "approve"}, headers=auth).status_code == 422  # which conditions?
    assert client.post(url, json={"action": "approve", "conditions": ["flu"]}, headers=auth).status_code == 422
    r = client.post(url, json={"action": "approve", "conditions": ["typhoid", "viral_fever"], "note": "Keep it thin in the first days."}, headers=auth)
    assert r.status_code == 200
    public = client.get("/api/v1/family-recipes").json()
    assert public[0]["by"] == "Asha" and public[0]["conditions"] == ["typhoid", "viral_fever"] and "phone" not in public[0]
    with SessionLocal() as db:
        assert db.get(FamilyRecipe, row["id"]).phone == ""


def test_a_cure_claim_cannot_be_approved(client, auth):  # noqa: F811
    client.post("/api/v1/family-recipes", json={**SHARE, "method": "Boil and drink twice a day. This cures typhoid in three days."})
    row = client.get("/api/v1/family-recipes/review", headers=auth).json()[0]
    assert row["claims"] == ["cures"]
    r = client.post(f"/api/v1/family-recipes/{row['id']}", json={"action": "approve", "conditions": ["typhoid"]}, headers=auth)
    assert r.status_code == 422 and "cures" in r.text
    assert client.post(f"/api/v1/family-recipes/{row['id']}", json={"action": "reject"}, headers=auth).status_code == 422
    assert client.post(f"/api/v1/family-recipes/{row['id']}", json={"action": "reject", "note": "Makes a cure claim"}, headers=auth).status_code == 200
    assert client.get("/api/v1/family-recipes").json() == []


def test_allergens_in_a_family_recipe_are_flagged(client, auth):  # noqa: F811
    client.post("/api/v1/family-recipes", json={**SHARE, "ingredients": "Milk\nAlmonds\nWheat flour"})
    assert client.get("/api/v1/family-recipes/review", headers=auth).json()[0]["may_contain"] == ["milk", "wheat or gluten", "nuts"]


@pytest.mark.parametrize("bad", [dict(consent=False), dict(title="ab"), dict(method="short"), dict(phone="1")])
def test_bad_family_recipes(client, bad):  # noqa: F811
    assert client.post("/api/v1/family-recipes", json={**SHARE, **bad}).status_code == 422


def test_review_and_help_lists_are_staff_only(client):  # noqa: F811
    for path in ("/api/v1/cooking-help/requests", "/api/v1/family-recipes/review"):
        assert client.get(path).status_code == 401
    assert client.post("/api/v1/family-recipes/1", json={"action": "reject", "note": "x"}).status_code == 401
    assert client.post("/api/v1/cooking-help/requests/1/done").status_code == 401


def test_requests_are_deleted_with_time(client, auth):  # noqa: F811
    import datetime as dt
    import privacy
    import settings
    from database import utcnow
    client.post("/api/v1/cooking-help", json=HELP)
    client.post("/api/v1/family-recipes", json=SHARE)
    with SessionLocal() as db:
        old = utcnow() - dt.timedelta(days=settings.RETENTION_DAYS + 1)
        db.query(CookingHelp).update({"created_at": old})
        db.query(FamilyRecipe).update({"created_at": old})
        db.commit()
        privacy.apply_retention(db)
        assert db.query(CookingHelp).count() == 0 and db.query(FamilyRecipe).count() == 0
    assert main
