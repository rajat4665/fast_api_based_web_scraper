# FastAPI Web Scraper

A small REST API built with FastAPI, Requests and BeautifulSoup. It scrapes product names, prices and image URLs from a paginated shop and saves them to JSON.

## Features

- Token-protected endpoint (`X-API-Key` header)
- Validated page limit (1 to 50)
- Retries for failed pages, a random delay between pages and an optional proxy
- In-memory cache for each page count
- JSON storage that updates a product when its price changes
- Tests that run without network access

## Quick start

```bash
git clone https://github.com/rajat4665/fast_api_based_web_scraper.git
cd fast_api_based_web_scraper
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then set API_TOKEN
uvicorn main:app --reload
```

```bash
curl -H "X-API-Key: change-me" "http://127.0.0.1:8000/scrape/?num_pages=2"
```

```json
{"status": "success", "scraped_products_count": 48, "cached": false}
```

The count is an example. Products are saved to `products.json`, and interactive docs are at <http://127.0.0.1:8000/docs>.

## Configuration

| Variable | Required | Default | Purpose |
|---|---|---|---|
| `API_TOKEN` | Yes | | Value expected in `X-API-Key` |
| `NUM_PAGES` | No | `1` | Pages to scrape when the request gives no number |
| `PROXY` | No | | Proxy URL for outgoing requests |

## Structure

| File | Role |
|---|---|
| `main.py` | API endpoint, authentication and caching |
| `scraper.py` | Fetching, retries and HTML parsing |
| `storage.py` | JSON storage and price updates |
| `cache.py` | In-memory cache |
| `config.py` | Settings from `.env` |

## Tests

```bash
pip install pytest httpx
pytest
```

## Limitations

- The parser matches one shop's HTML, so another site needs its own selectors.
- The cache lives in one process, never expires and is lost on restart. Use Redis with a TTL for several workers.
- Check a site's terms and `robots.txt` before scraping it.

## Author

Rajat Sharma, Senior Backend Engineer: [GitHub](https://github.com/rajat4665) · [LinkedIn](https://www.linkedin.com/in/rajat-sharma-dev/) · [Portfolio](https://rajat4665.github.io/rajat_portfolio/)
