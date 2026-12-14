"""FastAPI microservice exposing the country database over REST."""

from typing import Optional

from fastapi import FastAPI, HTTPException, Response, status
from pydantic import BaseModel, Field

from database import (
    DEFAULT_DB_PATH,
    Country,
    CountryAlreadyExistsError,
    CountryDatabaseManager,
    CountryNotFoundError,
)


class CountryIn(BaseModel):
    name: str = Field(min_length=1)
    capital: str = Field(min_length=1)
    population: int = Field(ge=0)
    area: float = Field(gt=0)


class CountryUpdate(BaseModel):
    capital: str = Field(min_length=1)
    population: int = Field(ge=0)
    area: float = Field(gt=0)


def create_app(db_path=DEFAULT_DB_PATH) -> FastAPI:
    db = CountryDatabaseManager(db_path)
    app = FastAPI(title="Country Data API", version="1.0.0")

    @app.get("/countries", response_model=list[Country])
    def list_countries():
        return db.get_all()

    @app.get("/countries/{country_name}", response_model=Country)
    def get_country(country_name: str):
        country = db.get(country_name)
        if country is None:
            raise HTTPException(status_code=404, detail=f"Country '{country_name}' not found")
        return country

    @app.post("/countries", response_model=Country, status_code=status.HTTP_201_CREATED)
    def create_country(payload: CountryIn):
        try:
            return db.create(Country(**payload.model_dump()))
        except CountryAlreadyExistsError:
            raise HTTPException(status_code=409, detail=f"Country '{payload.name}' already exists")

    @app.put("/countries/{country_name}", response_model=Country)
    def update_country(country_name: str, payload: CountryUpdate):
        try:
            return db.update(country_name, **payload.model_dump())
        except CountryNotFoundError:
            raise HTTPException(status_code=404, detail=f"Country '{country_name}' not found")

    @app.delete(
        "/countries/{country_name}",
        status_code=status.HTTP_204_NO_CONTENT,
        response_class=Response,
    )
    def delete_country(country_name: str):
        try:
            db.delete(country_name)
        except CountryNotFoundError:
            raise HTTPException(status_code=404, detail=f"Country '{country_name}' not found")
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    return app


app = create_app()
