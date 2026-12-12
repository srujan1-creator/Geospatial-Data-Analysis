"""Geospatial, state, city, category, and Presence-vs-Demand expansion analytics."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


PRESENCE_DEFINITION = (
    "Presence measures existing market footprint in a state: primary metric is Unique Customers "
    "(supported by Unique Orders and active Cities). States with fewer than 50 unique customers "
    "(below the national expansion threshold) are classified as Low Presence."
)

DEMAND_DEFINITION = (
    "Demand measures purchasing intensity and momentum: Sales per Customer (INR), "
    "Average Order Value / AOV (INR), and YoY Sales Growth (2024 to 2025 %), paired with "
    "Profit Margin (%) as a unit-economics guardrail so discount-driven losses are excluded."
)


@dataclass(frozen=True)
class AnalyticsResults:
    """Container for all aggregated geospatial and business analytics tables."""

    kpis: dict
    state_summary: pd.DataFrame
    city_summary: pd.DataFrame
    region_summary: pd.DataFrame
    category_summary: pd.DataFrame
    discount_summary: pd.DataFrame
    expand_states: pd.DataFrame
    avoid_states: pd.DataFrame
    limitations: list[str]


def _min_max_normalize(series: pd.Series) -> pd.Series:
    """Scale a numeric series to [0, 1] safely even if constant."""
    span = series.max() - series.min()
    if span == 0:
        return pd.Series(np.full(len(series), 0.5), index=series.index)
    return (series - series.min()) / span


def _classify_state_strategy(row: pd.Series, low_presence_cutoff: float, high_demand_cutoff: float) -> str:
    """Assign each state to a strategic market action bucket."""
    if row["profit_margin_pct"] < -5.0 and row["yoy_growth_pct"] < 0:
        return "Avoid (Severe Loss & Contraction)"
    if row["profit_margin_pct"] < 0:
        return "Caution (Negative Margin)"
    if row["customers"] < low_presence_cutoff and row["demand_index"] >= high_demand_cutoff and row["profit_margin_pct"] >= 3.0:
        return "Expand (High Demand, Low Presence)"
    if row["customers"] >= low_presence_cutoff:
        return "Core Market (High Presence)"
    return "Selective Watchlist"


def _compute_geo_metrics(
    sales: pd.DataFrame,
    group_cols: list[str],
    yoy_key: str,
) -> pd.DataFrame:
    """Aggregate sales, profit, orders, customers, YoY growth, and unit economics."""
    agg = sales.groupby(group_cols, as_index=False).agg(
        order_lines=("order_id", "count"),
        orders=("order_id", "nunique"),
        customers=("customer_id", "nunique"),
        quantity=("quantity", "sum"),
        sales_inr=("sales_inr", "sum"),
        profit_inr=("profit_inr", "sum"),
        avg_discount=("discount", "mean"),
        loss_lines=("profit_inr", lambda x: int((x < 0).sum())),
    )

    if "city" not in group_cols:
        city_counts = sales.groupby(group_cols[0], as_index=False)["city"].nunique().rename(columns={"city": "cities"})
        agg = agg.merge(city_counts, on=group_cols[0])

    agg["profit_margin_pct"] = (agg["profit_inr"] / agg["sales_inr"]) * 100.0
    agg["sales_per_customer_inr"] = agg["sales_inr"] / agg["customers"]
    agg["aov_inr"] = agg["sales_inr"] / agg["orders"]
    agg["orders_per_customer"] = agg["orders"] / agg["customers"]
    agg["avg_discount_pct"] = agg["avg_discount"] * 100.0
    agg["loss_line_share_pct"] = (agg["loss_lines"] / agg["order_lines"]) * 100.0

    yoy = sales.pivot_table(index=yoy_key, columns="year", values="sales_inr", aggfunc="sum").reset_index()
    yoy = yoy.rename(columns={2024: "sales_2024_inr", 2025: "sales_2025_inr"})
    yoy["yoy_growth_pct"] = ((yoy["sales_2025_inr"] - yoy["sales_2024_inr"]) / yoy["sales_2024_inr"]) * 100.0

    agg = agg.merge(yoy[[yoy_key, "sales_2024_inr", "sales_2025_inr", "yoy_growth_pct"]], on=yoy_key)
    return agg


def compute_all_analytics(sales: pd.DataFrame, coords: pd.DataFrame) -> AnalyticsResults:
    """Compute state, city, region, category, and expansion recommendations."""
    state_df = _compute_geo_metrics(sales, ["state", "region"], yoy_key="state")

    # Presence & Demand composite indices (0-100 scale)
    state_df["presence_index"] = (
        0.5 * _min_max_normalize(state_df["customers"])
        + 0.5 * _min_max_normalize(state_df["orders"])
    ) * 100.0

    state_df["demand_index"] = (
        0.35 * _min_max_normalize(state_df["sales_per_customer_inr"])
        + 0.30 * _min_max_normalize(state_df["aov_inr"])
        + 0.35 * _min_max_normalize(state_df["yoy_growth_pct"])
    ) * 100.0

    # Expansion score rewards high demand + healthy margin + low existing presence
    state_df["expansion_score"] = (
        0.50 * state_df["demand_index"]
        + 0.30 * (_min_max_normalize(state_df["profit_margin_pct"]) * 100.0)
        + 0.20 * (100.0 - state_df["presence_index"])
    )

    low_presence_cutoff = 50.0
    high_demand_cutoff = 65.0
    state_df["strategy_segment"] = state_df.apply(
        _classify_state_strategy,
        axis=1,
        low_presence_cutoff=low_presence_cutoff,
        high_demand_cutoff=high_demand_cutoff,
    )
    state_df = state_df.sort_values("sales_inr", ascending=False).reset_index(drop=True)

    # City-level metrics merged with coordinates
    city_df = _compute_geo_metrics(sales, ["city", "state", "region"], yoy_key="city")
    city_df = city_df.merge(coords[["city", "latitude", "longitude"]], on="city", how="left")
    city_df = city_df.merge(state_df[["state", "strategy_segment"]], on="state", how="left")
    city_df = city_df.sort_values("sales_inr", ascending=False).reset_index(drop=True)

    # Region-level summary
    region_df = _compute_geo_metrics(sales, ["region"], yoy_key="region")
    region_states = sales.groupby("region", as_index=False)["state"].nunique().rename(columns={"state": "states"})
    region_df = region_df.merge(region_states, on="region")
    region_df = region_df.sort_values("sales_inr", ascending=False).reset_index(drop=True)

    # Category & sub-category summary
    category_df = (
        sales.groupby(["category", "sub_category"], as_index=False)
        .agg(
            order_lines=("order_id", "count"),
            quantity=("quantity", "sum"),
            sales_inr=("sales_inr", "sum"),
            profit_inr=("profit_inr", "sum"),
            avg_discount_pct=("discount", lambda x: float(x.mean() * 100.0)),
        )
        .sort_values(["category", "sales_inr"], ascending=[True, False])
        .reset_index(drop=True)
    )
    category_df["profit_margin_pct"] = (category_df["profit_inr"] / category_df["sales_inr"]) * 100.0

    # Discount tier impact summary
    discount_bins = [-0.01, 0.0, 0.10, 0.20, 0.30, 1.0]
    discount_labels = ["0% (No Discount)", "1% - 10%", "11% - 20%", "21% - 30%", "> 30%"]
    sales_disc = sales.copy()
    sales_disc["discount_tier"] = pd.cut(sales_disc["discount"], bins=discount_bins, labels=discount_labels)
    discount_df = (
        sales_disc.groupby("discount_tier", observed=False, as_index=False)
        .agg(
            order_lines=("order_id", "count"),
            sales_inr=("sales_inr", "sum"),
            profit_inr=("profit_inr", "sum"),
        )
    )
    discount_df["profit_margin_pct"] = (discount_df["profit_inr"] / discount_df["sales_inr"]) * 100.0

    # Top 3 states to expand in (High Demand, Low Presence, Strong Margins)
    expand_candidates = state_df[state_df["strategy_segment"] == "Expand (High Demand, Low Presence)"]
    expand_states = expand_candidates.sort_values("expansion_score", ascending=False).head(3).reset_index(drop=True)

    # Top 2 states to avoid (Negative Margins & Contracting Sales)
    avoid_candidates = state_df[state_df["profit_margin_pct"] < 0].sort_values("profit_margin_pct", ascending=True)
    avoid_states = avoid_candidates.head(2).reset_index(drop=True)

    total_sales = float(sales["sales_inr"].sum())
    total_profit = float(sales["profit_inr"].sum())
    sales_2024 = float(sales.loc[sales["year"] == 2024, "sales_inr"].sum())
    sales_2025 = float(sales.loc[sales["year"] == 2025, "sales_inr"].sum())
    total_orders = int(sales["order_id"].nunique())
    total_customers = int(sales["customer_id"].nunique())

    kpis = {
        "date_range": f"{sales['order_date'].min().strftime('%Y-%m-%d')} to {sales['order_date'].max().strftime('%Y-%m-%d')}",
        "order_lines": int(len(sales)),
        "unique_orders": total_orders,
        "unique_customers": total_customers,
        "states_covered": int(sales["state"].nunique()),
        "cities_covered": int(sales["city"].nunique()),
        "total_sales_inr": round(total_sales, 2),
        "total_profit_inr": round(total_profit, 2),
        "overall_profit_margin_pct": round((total_profit / total_sales) * 100.0, 2),
        "sales_2024_inr": round(sales_2024, 2),
        "sales_2025_inr": round(sales_2025, 2),
        "overall_yoy_growth_pct": round(((sales_2025 - sales_2024) / sales_2024) * 100.0, 2),
        "national_aov_inr": round(total_sales / total_orders, 2),
        "national_sales_per_customer_inr": round(total_sales / total_customers, 2),
        "avg_discount_pct": round(float(sales["discount"].mean() * 100.0), 2),
        "top_state_by_sales": str(state_df.iloc[0]["state"]),
        "top_state_sales_inr": round(float(state_df.iloc[0]["sales_inr"]), 2),
        "expand_recommendations": expand_states["state"].tolist(),
        "avoid_recommendations": avoid_states["state"].tolist(),
    }

    limitations = [
        (
            "No external market-size or population denominator: The dataset only tracks internal "
            "orders across 45 cities in 22 states (leaving 14 Indian states/UTs unrepresented) and "
            "lacks state population, office-worker density, store counts, or marketing spend. "
            "Low customer counts may reflect either untapped market potential or a smaller addressable base."
        ),
        (
            "Synthetic dataset patterns: State-level YoY growth rates fall on exact integer percentages "
            "(e.g., +42.0%, +38.0%, +36.0%, -4.0%), and zero customers span multiple cities or states, "
            "so results demonstrate analytical methodology rather than real-world consumer behavior."
        ),
        (
            "Line-item granularity & missing cost drivers: `order_id` repeats across multi-item orders "
            "(8,979 lines across 5,401 orders), and there are no shipping cost, return/refund, or "
            "promotional campaign flags to separate organic demand from discount-driven purchasing."
        ),
    ]

    return AnalyticsResults(
        kpis=kpis,
        state_summary=state_df,
        city_summary=city_df,
        region_summary=region_df,
        category_summary=category_df,
        discount_summary=discount_df,
        expand_states=expand_states,
        avoid_states=avoid_states,
        limitations=limitations,
    )
