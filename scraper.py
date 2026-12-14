"""Scrapes country records from scrapethissite.com's simple countries page."""

import re
from typing import Any

import requests
from bs4 import BeautifulSoup

SOURCE_URL = "https://www.scrapethissite.com/pages/simple/"
DEFAULT_LIMIT = 20
REQUEST_TIMEOUT_SECONDS = 15


def _parse_int(text: str) -> int:
    """Convert a raw numeric string such as '31,411,753' or '84000' to int."""
    return int(re.sub(r"[^\d]", "", text))


def _parse_float(text: str) -> float:
    """Convert a raw numeric string such as '647500.0' to float."""
    return float(re.sub(r"[^\d.]", "", text))


def parse_countries(html: str, limit: int = DEFAULT_LIMIT) -> list[dict[str, Any]]:
    """Extract up to `limit` country records from the page HTML, in page order."""
    soup = BeautifulSoup(html, "html.parser")
    records = []
    for block in soup.select("div.country")[:limit]:
        records.append(
            {
                "name": block.select_one(".country-name").get_text(strip=True),
                "capital": block.select_one(".country-capital").get_text(strip=True),
                "population": _parse_int(block.select_one(".country-population").get_text()),
                "area": _parse_float(block.select_one(".country-area").get_text()),
            }
        )
    return records


def scrape_countries(url: str = SOURCE_URL, limit: int = DEFAULT_LIMIT) -> list[dict[str, Any]]:
    """Download the page and return the first `limit` countries."""
    response = requests.get(
        url,
        timeout=REQUEST_TIMEOUT_SECONDS,
        headers={"User-Agent": "Country-Capstone-Scraper/1.0"},
    )
    response.raise_for_status()
    return parse_countries(response.text, limit)
