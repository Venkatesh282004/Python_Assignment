"""Pipeline entry point: scrape the first 20 countries and load them into countries.db."""

from database import Country, CountryDatabaseManager
from scraper import scrape_countries


def load_countries(db: CountryDatabaseManager, records: list[dict]) -> tuple[int, int]:
    """Create new countries and update existing ones. Returns (created, updated) counts."""
    created = updated = 0
    for record in records:
        if db.get(record["name"]) is None:
            db.create(Country(**record))
            created += 1
        else:
            db.update(
                record["name"],
                capital=record["capital"],
                population=record["population"],
                area=record["area"],
            )
            updated += 1
    return created, updated


def main() -> None:
    records = scrape_countries()
    print(f"Scraped {len(records)} countries.")
    db = CountryDatabaseManager()
    created, updated = load_countries(db, records)
    print(f"Database updated: {created} created, {updated} updated ({db.db_path}).")


if __name__ == "__main__":
    main()
