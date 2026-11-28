import pytest
from fastapi.testclient import TestClient

from riftsort.app import create_app


@pytest.fixture
def web(db, tmp_path):
    dist = tmp_path / "dist"
    (dist / "assets").mkdir(parents=True)
    (dist / "index.html").write_text("<!doctype html><title>Riftsort</title>")
    (dist / "assets" / "index-abc123.js").write_text("console.log(1)")
    (tmp_path / "secret.txt").write_text("do not serve")
    with TestClient(create_app(db, static_dir=dist)) as c:
        yield c


def test_index_not_cached(web):
    res = web.get("/")
    assert res.status_code == 200
    assert "Riftsort" in res.text
    assert res.headers["cache-control"] == "no-cache"


def test_assets_cacheable_forever(web):
    res = web.get("/assets/index-abc123.js")
    assert res.headers["cache-control"] == "public, max-age=31536000, immutable"


def test_spa_fallback(web):
    assert "Riftsort" in web.get("/collection/anything").text


def test_api_does_not_fall_back_to_index(web):
    res = web.get("/api/doesnotexist")
    assert res.status_code == 404
    assert res.json() == {"error": "Nicht gefunden"}


@pytest.mark.parametrize("path", ["/%2e%2e/secret.txt", "/assets/%2e%2e/%2e%2e/secret.txt", "/..%2fsecret.txt"])
def test_no_access_outside_static_dir(web, path):
    assert "do not serve" not in web.get(path).text
