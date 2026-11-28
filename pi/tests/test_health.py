from fastapi.testclient import TestClient

from riftsort import __version__
from riftsort.app import create_app


def test_health(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json() == {"ok": True, "version": __version__}


def test_api_is_never_cached(client):
    assert client.get("/api/health").headers["cache-control"] == "no-store"


def test_security_headers(client):
    headers = client.get("/api/health").headers
    assert "default-src 'self'" in headers["content-security-policy"]
    assert headers["x-content-type-options"] == "nosniff"
    assert headers["x-frame-options"] == "DENY"
    assert "server" not in headers


def test_unknown_route_has_german_message(client):
    res = client.get("/api/doesnotexist")
    assert res.status_code == 404
    assert res.json() == {"error": "Nicht gefunden"}


def test_no_api_docs(client):
    for path in ("/docs", "/redoc", "/openapi.json"):
        assert client.get(path).status_code == 404


def test_internal_error_without_details(db):
    app = create_app(db)

    @app.get("/api/broken")
    def broken():
        raise RuntimeError("secret details")

    with TestClient(app, raise_server_exceptions=False) as c:
        res = c.get("/api/broken")
    assert res.status_code == 500
    assert res.json() == {"error": "Interner Serverfehler"}
    assert "secret" not in res.text


def test_validation_error_is_400_with_german_message(db):
    app = create_app(db)

    @app.get("/api/bins/{number}")
    def bin_(number: int):
        return {"number": number}

    with TestClient(app) as c:
        res = c.get("/api/bins/abc")
    assert res.status_code == 400
    assert res.json()["error"].startswith("Ungültige Eingabe")
