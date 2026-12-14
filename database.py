"""SQLite storage layer for country records, keyed by the country name."""

import sqlite3
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Optional

DEFAULT_DB_PATH = Path(__file__).resolve().parent / "countries.db"


class CountryNotFoundError(LookupError):
    """Raised when a country name is not present in the database."""


class CountryAlreadyExistsError(ValueError):
    """Raised when creating a country whose name is already stored."""


@dataclass
class Country:
    name: str
    capital: str
    population: int
    area: float

    def to_dict(self) -> dict:
        return asdict(self)


class CountryDatabaseManager:
    """Full CRUD access to the `countries` table. `name` is the PRIMARY KEY."""

    def __init__(self, db_path: str | Path = DEFAULT_DB_PATH):
        self.db_path = str(db_path)
        self._create_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _create_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS countries (
                    name       TEXT PRIMARY KEY,
                    capital    TEXT NOT NULL,
                    population INTEGER NOT NULL CHECK (population >= 0),
                    area       REAL NOT NULL CHECK (area > 0)
                )
                """
            )
        # Context manager commits/rolls back but does not close the connection.
        conn.close()

    @staticmethod
    def _row_to_country(row: sqlite3.Row) -> Country:
        return Country(
            name=row["name"],
            capital=row["capital"],
            population=row["population"],
            area=row["area"],
        )

    def create(self, country: Country) -> Country:
        if self.get(country.name) is not None:
            raise CountryAlreadyExistsError(country.name)
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO countries (name, capital, population, area) VALUES (?, ?, ?, ?)",
                (country.name, country.capital, country.population, country.area),
            )
        return country

    def get_all(self) -> list[Country]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT name, capital, population, area FROM countries ORDER BY name"
            ).fetchall()
        return [self._row_to_country(row) for row in rows]

    def get(self, name: str) -> Optional[Country]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT name, capital, population, area FROM countries WHERE name = ?",
                (name,),
            ).fetchone()
        return self._row_to_country(row) if row else None

    def update(self, name: str, capital: str, population: int, area: float) -> Country:
        """Replace the details of an existing country. The name itself is the key and does not change."""
        if self.get(name) is None:
            raise CountryNotFoundError(name)
        with self._connect() as conn:
            conn.execute(
                "UPDATE countries SET capital = ?, population = ?, area = ? WHERE name = ?",
                (capital, population, area, name),
            )
        return Country(name=name, capital=capital, population=population, area=area)

    def delete(self, name: str) -> None:
        with self._connect() as conn:
            cursor = conn.execute("DELETE FROM countries WHERE name = ?", (name,))
        if cursor.rowcount == 0:
            raise CountryNotFoundError(name)
