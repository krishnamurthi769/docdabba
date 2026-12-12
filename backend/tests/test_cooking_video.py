"""The cooking video: kitchen adds one link per day and slot; every family whose box was delivered gets it once."""
from test_api import auth, clean, client, reads  # noqa: F401
from test_fulfilment import Flow, at, d  # noqa: F401
from test_messages import queued
from test_whatsapp_taste import book

URL = "https://youtu.be/amma-kitchen-1"


def videos(client, auth, body):  # noqa: F811
    return client.post("/api/v1/kitchen/videos", json=body, headers=auth)


def video_messages(client, auth):  # noqa: F811
    return [m for m in queued(client, auth)["messages"] if m["event"] == "cooking_video"]


def mark(client, auth, f, n, box, state="DELIVERED", note=""):  # noqa: F811
    return client.post("/api/v1/deliveries", json=dict(order_id=f.id, date=d(n), box=box, state=state, note=note), headers=auth)


def test_video_goes_to_delivered_boxes_only_once(client, reads, auth, at):  # noqa: F811
    f = Flow(client, auth).approve().pay()
    at(1, 9)
    mark(client, auth, f, 1, "morning")
    r = videos(client, auth, {"date": d(1), "box": "morning", "url": URL})
    assert r.status_code == 200 and r.json()["sent_to"] == 1
    body = video_messages(client, auth)[0]["body"]
    assert URL in body and "8 AM" in body and body.startswith("Hello Test,")
    videos(client, auth, {"date": d(1), "box": "morning", "url": URL + "-fixed"})  # a corrected link is not sent again
    mark(client, auth, f, 1, "morning")
    assert len(video_messages(client, auth)) == 1


def test_box_delivered_after_the_video_still_gets_it(client, reads, auth, at):  # noqa: F811
    f = Flow(client, auth).approve().pay()
    at(1, 19)
    videos(client, auth, {"date": d(1), "box": "evening", "url": URL})
    assert video_messages(client, auth) == []
    mark(client, auth, f, 1, "evening", "MISSED", "Door locked")
    assert video_messages(client, auth) == []  # a missed box gets no video
    mark(client, auth, f, 1, "evening")
    assert len(video_messages(client, auth)) == 1


def test_taste_boxes_get_the_video_too(client, auth, at):  # noqa: F811
    book(client)
    row = client.get("/api/v1/taste/orders", headers=auth).json()[0]
    client.post(f"/api/v1/taste/orders/{row['id']}", json={"action": "confirm"}, headers=auth)
    at(1, 19)
    videos(client, auth, {"date": row["date"], "box": row["slot"], "url": URL})
    client.post(f"/api/v1/taste/orders/{row['id']}", json={"action": "deliver"}, headers=auth)
    assert len(video_messages(client, auth)) == 1


def test_bad_links_and_days_are_refused(client, auth, at):  # noqa: F811
    at(1, 9)
    for url in ("http://x.example/video", "youtu.be/abc", "https://a b.com/x", "javascript:alert(1)"):
        assert videos(client, auth, {"date": d(1), "box": "morning", "url": url}).status_code == 422, url
    assert videos(client, auth, {"date": d(2), "box": "morning", "url": URL}).status_code == 422
    assert videos(client, auth, {"date": d(-5), "box": "morning", "url": URL}).status_code == 422
    assert client.get(f"/api/v1/kitchen/videos?date={d(1)}", headers=auth).json() == []
