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
