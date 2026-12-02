"""API tests: every endpoint the dashboard uses, on the synthetic market from conftest.py."""


def test_summary(client):
    s = client.get("/api/summary").json()
    assert s["deals"] == 60 * 20 + 25 + 24
    assert s["scored_pairs"] > 0 and s["high_pairs"] >= 1
    assert s["benchmark"]["rows"], "benchmark table should be parsed"


def test_planted_cartel_is_first(client):
    items = client.get("/api/pairs", params={"limit": 5}).json()["items"]
    assert items[0]["provider_inn"] == "sX"
    assert items[0]["hybrid_score"] >= 50


def test_pairs_filters(client):
    all_ = client.get("/api/pairs", params={"limit": 500}).json()
    high = client.get("/api/pairs", params={"min_score": 50, "limit": 500}).json()
    assert 0 < high["total"] <= all_["total"]
    found = client.get("/api/pairs", params={"q": "firm sx"}).json()
    assert found["total"] >= 1 and found["items"][0]["provider_inn"] == "sX"
    none = client.get("/api/pairs", params={"date_from": "2030-01-01"}).json()
    assert none["total"] == 0


def test_pair_detail_and_languages(client):
    d = client.get("/api/pair/cX/sX").json()
    assert len(d["deals"]) == 25
    for lang in ("uz", "en", "ru"):
        assert d[f"reasons_{lang}"], f"reasons missing in {lang}"
        note = client.get("/api/pair/cX/sX/summary", params={"lang": lang}).json()
        assert note["text"]
    assert client.get("/api/pair/cX/nobody").status_code == 404


def test_rotation_and_network(client):
    rot = client.get("/api/rotation").json()
    assert "cR" in {r["customer_inn"] for r in rot["items"]}
    net = client.get("/api/network/cR").json()
    assert {"s:r1", "s:r2", "s:r3"} <= {n["id"] for n in net["nodes"]}


def test_csv_report(client):
    for lang in ("uz", "en", "ru"):
        r = client.get("/api/report.csv", params={"lang": lang, "min_score": 0})
        assert r.status_code == 200 and r.headers["content-type"].startswith("text/csv")
        assert "sX" in r.text


def test_token_required_when_set(client, monkeypatch):
    from api import main as api

    monkeypatch.setattr(api, "API_TOKEN", "secret")
    assert client.get("/api/summary").status_code == 401
    assert client.get("/api/summary", headers={"x-api-key": "secret"}).status_code == 200
    assert client.get("/").status_code == 200          # the page itself stays reachable


def test_demo_mode_hides_names(client):
    h = {"x-tg-demo": "1"}
    top = client.get("/api/pairs", params={"limit": 3}, headers=h).json()["items"][0]
    assert top["customer_name"].startswith("B-") and top["supplier_name"].startswith("F-")
    d = client.get("/api/pair/cX/sX", headers=h).json()
    assert "Buyer" not in d["customer_name"] and all("Firm" not in w["provider_name"] for w in d["customer_winners"])
    note = client.get("/api/pair/cX/sX/summary", params={"lang": "en"}, headers=h).json()["text"]
    assert "Firm sX" not in note and "sX" not in note
    csv = client.get("/api/report.csv", params={"min_score": 0, "demo": 1}).text
    assert "Firm sX" not in csv and ",sX," not in csv
    rot = client.get("/api/rotation", headers=h).json()["items"]
    assert all(n.startswith("F-") for g in rot for n in g["member_names"])
    net = client.get("/api/network/cR", headers=h).json()
    assert all(not n["label"].startswith(("Buyer", "Firm")) for n in net["nodes"])
    # and without the switch, real names come back
    assert client.get("/api/pairs", params={"limit": 1}).json()["items"][0]["supplier_name"] == "Firm sX"


def test_legal_basis_in_detail_note_and_csv(client):
    d = client.get("/api/pair/cR/r1").json()               # rotation ring: competitors agreeing -> Art. 19 and 29
    assert d["legal_keys"] == ["art19", "art29"]
    assert all(len(d["legal"][lg]) == 2 for lg in ("uz", "ru", "en"))
    note = client.get("/api/pair/cX/sX/summary", params={"lang": "ru"}).json()["text"]
    assert "ЗРУ-850" in note and "не юридическое заключение" in note
    csv = client.get("/api/report.csv", params={"lang": "en", "min_score": 0}).text
    assert "Provisions to check" in csv and "ZRU-850 Art. 29" in csv


def test_firms_and_buyers(client):
    firms = client.get("/api/entities/firms").json()
    assert firms["total"] >= 1 and firms["items"][0]["risky_pairs"] >= 1
    ring = client.get("/api/entity/firms/r1").json()
    assert ring["rings"] == 1 and ring["pairs"][0]["customer_inn"] == "cR"
    buyers = client.get("/api/entities/buyers", params={"sort": "share"}).json()
    top = buyers["items"][0]
    assert top["inn"] in {"cX", "cR"} and top["risky_share"] > 0.9
    b = client.get("/api/entity/buyers/cR").json()
    assert {p["provider_inn"] for p in b["pairs"]} >= {"r1", "r2", "r3"} and b["rotation_groups"]
    masked = client.get("/api/entities/firms", headers={"x-tg-demo": "1"}).json()["items"]
    assert all(i["name"].startswith("F-") for i in masked)
    assert client.get("/api/entities/nonsense").status_code == 404


def test_inspector_feedback(client):
    assert client.get("/api/feedback/stats").json()["reviewed"] == 0
    body = {"customer_inn": "cX", "provider_inn": "sX", "verdict": "in_review", "note": "protocols requested"}
    assert client.post("/api/feedback", json=body).status_code == 200
    body["verdict"] = "confirmed"
    client.post("/api/feedback", json=body)
    client.post("/api/feedback", json={**body, "provider_inn": "r1", "customer_inn": "cR", "verdict": "dismissed"})
    st = client.get("/api/feedback/stats").json()
    assert st["reviewed"] == 2 and st["confirmed"] == 1 and st["precision"] == 0.5 and st["history"] == 3
    assert client.get("/api/pair/cX/sX").json()["feedback"]["verdict"] == "confirmed"
    top = client.get("/api/pairs", params={"q": "firm sx"}).json()["items"][0]
    assert top["verdict"] == "confirmed"
    assert "Taken for inspection" in client.get("/api/report.csv", params={"lang": "en", "min_score": 0}).text
    bad = client.post("/api/feedback", json={**body, "verdict": "guilty"})
    assert bad.status_code == 422
    assert client.post("/api/feedback", json={**body, "provider_inn": "nobody"}).status_code == 404


def test_case_card(client, monkeypatch):
    html = client.get("/case/cX/sX", params={"lang": "ru"}).text
    assert "Карточка дела" in html and "Firm sX" in html and "ЗРУ-850" in html
    masked = client.get("/case/cX/sX", params={"lang": "en", "demo": 1}).text
    assert "Firm sX" not in masked and "Case card" in masked
    from api import main as api
    monkeypatch.setattr(api, "API_TOKEN", "secret")
    assert client.get("/case/cX/sX").status_code == 401
    assert client.get("/case/cX/sX", params={"key": "secret"}).status_code == 200
