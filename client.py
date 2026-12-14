"""Standalone client: fetch countries from the API, print them, export CSV, and plot population vs. area."""

import os

import matplotlib.pyplot as plt
import pandas as pd
import requests

API_BASE_URL = os.environ.get("COUNTRY_API_URL", "http://127.0.0.1:8000")
CSV_PATH = "exported_countries.csv"
PLOT_PATH = "population_vs_area.png"


def fetch_countries(base_url: str = API_BASE_URL) -> pd.DataFrame:
    response = requests.get(f"{base_url}/countries", timeout=10)
    response.raise_for_status()
    return pd.DataFrame(response.json())


def export_csv(df: pd.DataFrame, path: str = CSV_PATH) -> None:
    df.to_csv(path, index=False)


def plot_population_vs_area(df: pd.DataFrame, path: str = PLOT_PATH) -> None:
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.scatter(df["population"], df["area"], alpha=0.7, edgecolors="k")
    for _, row in df.iterrows():
        ax.annotate(row["name"], (row["population"], row["area"]), fontsize=7,
                    xytext=(4, 4), textcoords="offset points")
    ax.set_title("Population vs. Area of the First 20 Countries")
    ax.set_xlabel("Population")
    ax.set_ylabel("Area (sq. km)")
    ax.grid(True, linestyle="--", alpha=0.6)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main() -> None:
    df = fetch_countries()
    if df.empty:
        print("No countries returned by the API. Run pipeline.py first.")
        return
    print(df.to_string(index=False))
    export_csv(df)
    print(f"\nExported {len(df)} rows to {CSV_PATH}")
    plot_population_vs_area(df)
    print(f"Saved scatter plot to {PLOT_PATH}")


if __name__ == "__main__":
    main()
