import logging
import secrets

from fastapi import Depends, FastAPI, Header, HTTPException, Query

from cache import Cache
from config import Settings
from scraper import Scraper
from storage import Storage

logger = logging.getLogger("uvicorn.error")

app = FastAPI(title="FastAPI web scraper")
settings = Settings()
cache = Cache()
scraper = Scraper(base_url="https://dentalstall.com/shop", proxy=settings.proxy)
storage = Storage(storage_file="products.json")


def verify_token(x_api_key: str = Header(...)):
    if not secrets.compare_digest(x_api_key.encode(), settings.api_token.encode()):
        raise HTTPException(status_code=403, detail="Forbidden")


# A plain `def` endpoint runs in FastAPI's thread pool, so the blocking
# requests/sleep calls in the scraper do not stall the event loop.
@app.get("/scrape/", dependencies=[Depends(verify_token)])
def scrape_products(num_pages: int = Query(default=settings.num_pages, ge=1, le=50)):
    cached = cache.get(num_pages)
    if cached is not None:
        return {**cached, "cached": True}

    products = scraper.scrape_products(num_pages=num_pages)
    if not products:
        raise HTTPException(status_code=502, detail="No products could be scraped")

    storage.store_products(products)
    logger.info("Scraped %d products from %d page(s)", len(products), num_pages)

    result = {"status": "success", "scraped_products_count": len(products)}
    cache.set(num_pages, result)
    return {**result, "cached": False}
