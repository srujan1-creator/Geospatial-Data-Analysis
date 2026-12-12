"""Data loading and integrity validation for India store sales and coordinates."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd

REQUIRED_SALES_COLUMNS = {
    "order_id",
    "order_date",
    "ship_mode",
    "customer_id",
    "segment",
    "city",
    "state",
    "region",
    "category",
    "sub_category",
    "quantity",
    "sales_inr",
    "discount",
    "profit_inr",
}

REQUIRED_COORD_COLUMNS = {"city", "state", "region", "latitude", "longitude"}


@dataclass(frozen=True)
class ValidationSummary:
    """Summary of cross-file data quality and integrity checks."""

    sales_rows: int
    coord_rows: int
    null_count: int
    unmatched_cities: list[str]
    state_mismatches: int
    date_min: str
    date_max: str
    unique_orders: int
    unique_customers: int
    unique_states: int
    unique_cities: int


def load_and_validate_data(
    data_dir: Path,
) -> tuple[pd.DataFrame, pd.DataFrame, ValidationSummary]:
    """Load sales and coordinate CSVs and verify schema, types, and geographic joins."""
    sales_path = data_dir / "store_sales_india.csv"
    coords_path = data_dir / "city_coordinates.csv"

    if not sales_path.exists():
        raise FileNotFoundError(f"Missing sales dataset: {sales_path}")
    if not coords_path.exists():
        raise FileNotFoundError(f"Missing coordinates dataset: {coords_path}")

    sales = pd.read_csv(sales_path)
    coords = pd.read_csv(coords_path)

    missing_sales_cols = REQUIRED_SALES_COLUMNS - set(sales.columns)
    if missing_sales_cols:
        raise ValueError(f"Sales CSV missing columns: {sorted(missing_sales_cols)}")

    missing_coord_cols = REQUIRED_COORD_COLUMNS - set(coords.columns)
    if missing_coord_cols:
        raise ValueError(f"Coordinates CSV missing columns: {sorted(missing_coord_cols)}")

    null_count = int(sales.isnull().sum().sum() + coords.isnull().sum().sum())
    if null_count > 0:
        raise ValueError(f"Unexpected missing values detected: {null_count}")

    sales["order_date"] = pd.to_datetime(sales["order_date"], format="%Y-%m-%d")
    sales["year"] = sales["order_date"].dt.year
    sales["quarter"] = sales["order_date"].dt.to_period("Q").astype(str)

    if (sales["quantity"] <= 0).any() or (sales["sales_inr"] <= 0).any():
        raise ValueError("Sales and quantity values must be strictly positive.")

    if not coords["latitude"].between(6.0, 38.0).all() or not coords["longitude"].between(68.0, 98.0).all():
        raise ValueError("City coordinates fall outside expected India bounding box.")

    unmatched_cities = sorted(set(sales["city"]) - set(coords["city"]))
    if unmatched_cities:
        raise ValueError(f"Cities missing coordinates: {unmatched_cities}")

    geo_check = (
        sales[["city", "state", "region"]]
        .drop_duplicates()
        .merge(coords[["city", "state", "region"]], on="city", suffixes=("_sales", "_coord"))
    )
    state_mismatches = int(
        (
            (geo_check["state_sales"] != geo_check["state_coord"])
            | (geo_check["region_sales"] != geo_check["region_coord"])
        ).sum()
    )
    if state_mismatches > 0:
        raise ValueError(f"Found {state_mismatches} city-to-state/region mapping mismatches.")

    summary = ValidationSummary(
        sales_rows=len(sales),
        coord_rows=len(coords),
        null_count=null_count,
        unmatched_cities=unmatched_cities,
        state_mismatches=state_mismatches,
        date_min=sales["order_date"].min().strftime("%Y-%m-%d"),
        date_max=sales["order_date"].max().strftime("%Y-%m-%d"),
        unique_orders=int(sales["order_id"].nunique()),
        unique_customers=int(sales["customer_id"].nunique()),
        unique_states=int(sales["state"].nunique()),
        unique_cities=int(sales["city"].nunique()),
    )
    return sales, coords, summary
