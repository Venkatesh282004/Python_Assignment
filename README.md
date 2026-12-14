# Country Data Pipeline & Analytics

End-to-end pipeline: scrape the first 20 countries from
[scrapethissite.com/pages/simple](https://www.scrapethissite.com/pages/simple/),
store them in SQLite (`countries.db`, keyed by country name), expose them through a
FastAPI service, and consume them with a client that prints, exports CSV, and plots.

## Files

| File | Purpose |
| --- | --- |
| `scraper.py` | Scrapes and parses the first 20 country records (numbers converted to int/float). |
| `database.py` | `CountryDatabaseManager` — SQLite CRUD; `name` is the `PRIMARY KEY`. |
| `pipeline.py` | Runs the scraper and loads records into `countries.db`. |
| `api.py` | FastAPI app with `GET/POST /countries`, `GET/PUT/DELETE /countries/{country_name}`. |
| `client.py` | `requests`-based client: prints a DataFrame, writes `exported_countries.csv`, and saves `population_vs_area.png`. |
| `tests/` | pytest suite for the database layer, parser, and API. |

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Run

```powershell
# 1. Scrape and load the database
python pipeline.py

# 2. Start the API (leave running)
uvicorn api:app --reload

# 3. In another terminal, run the client
python client.py
```

The client reads the API URL from `COUNTRY_API_URL` (default `http://127.0.0.1:8000`).

## Tests

```powershell
python -m pytest
```
