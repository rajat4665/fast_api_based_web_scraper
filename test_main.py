import os

import pytest

os.environ["API_TOKEN"] = "test-token"

from fastapi.testclient import TestClient  # noqa: E402

import main  # noqa: E402
from scraper import Scraper  # noqa: E402
from storage import Storage  # noqa: E402

HEADERS = {"X-API-Key": "test-token"}
PRODUCT = {"product_title": "Mirror", "product_price": "₹100", "path_to_image": "m.jpg"}
HTML = """<div class="mf-shop-content"><ul><li class="product">
<img src="m.jpg"><h2 class="woo-loop-product__title"><a href="https://x.test/product/mouth-mirror/">M</a></h2>
<span class="price"><bdi>₹100</bdi></span></li></ul></div>"""


@pytest.fixture
def calls(monkeypatch, tmp_path):
    calls = []

    def fake_scrape(num_pages):
        calls.append(num_pages)
        return [PRODUCT] * num_pages

    main.cache.clear()
    monkeypatch.setattr(main.scraper, "scrape_products", fake_scrape)
    monkeypatch.setattr(main, "storage", Storage(str(tmp_path / "products.json")))
    return calls


client = TestClient(main.app)


def test_rejects_wrong_token(calls):
    assert client.get("/scrape/", headers={"X-API-Key": "nope"}).status_code == 403
    assert calls == []


def test_num_pages_is_an_integer_and_validated(calls):
    assert client.get("/scrape/?num_pages=2", headers=HEADERS).json()["scraped_products_count"] == 2
    assert client.get("/scrape/?num_pages=0", headers=HEADERS).status_code == 422


def test_cache_is_per_page_count(calls):
    client.get("/scrape/?num_pages=1", headers=HEADERS)
    assert client.get("/scrape/?num_pages=1", headers=HEADERS).json()["cached"] is True
    assert client.get("/scrape/?num_pages=3", headers=HEADERS).json()["cached"] is False
    assert calls == [1, 3]


def test_empty_scrape_is_an_error_and_not_cached(calls, monkeypatch):
    monkeypatch.setattr(main.scraper, "scrape_products", lambda num_pages: [])
    assert client.get("/scrape/", headers=HEADERS).status_code == 502
    assert main.cache.get(1) is None


def test_storage_updates_changed_price(tmp_path):
    storage = Storage(str(tmp_path / "p.json"))
    storage.store_products([dict(PRODUCT)])
    storage.store_products([{**PRODUCT, "product_price": "₹90"}])
    assert [p["product_price"] for p in storage._load_data()] == ["₹90"]


def test_parser():
    products = Scraper("https://x.test")._get_product_data_from_html(HTML)
    assert products == [
        {"product_title": "Mouth Mirror", "product_price": "₹100", "path_to_image": "m.jpg"}
    ]
    assert Scraper("https://x.test")._get_product_data_from_html("<p>empty</p>") == []
