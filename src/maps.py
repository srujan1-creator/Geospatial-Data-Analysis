"""Interactive Plotly geospatial bubble maps for India city & state performance."""

from __future__ import annotations

from pathlib import Path

import plotly.express as px
import plotly.graph_objects as go

from src.analytics import AnalyticsResults

STRATEGY_COLORS = {
    "Expand (High Demand, Low Presence)": "#16a34a",
    "Core Market (High Presence)": "#2563eb",
    "Selective Watchlist": "#f59e0b",
    "Caution (Negative Margin)": "#ea580c",
    "Avoid (Severe Loss & Contraction)": "#dc2626",
}


def generate_interactive_maps(results: AnalyticsResults, maps_dir: Path) -> list[Path]:
    """Build interactive Plotly HTML maps and return saved file paths."""
    maps_dir.mkdir(parents=True, exist_ok=True)
    city_df = results.city_summary.copy()

    # 1. City Sales & Profit Margin Bubble Map (following mapping_guide.md + enriched hover)
    fig_sales = px.scatter_geo(
        city_df,
        lat="latitude",
        lon="longitude",
        size="sales_inr",
        color="profit_margin_pct",
        color_continuous_scale=["#dc2626", "#f59e0b", "#22c55e", "#15803d"],
        color_continuous_midpoint=2.5,
        hover_name="city",
        hover_data={
            "state": True,
            "region": True,
            "sales_inr": ":,.0f",
            "profit_inr": ":,.0f",
            "profit_margin_pct": ":.2f",
            "orders": ":,",
            "customers": ":,",
            "yoy_growth_pct": ":.1f",
            "avg_discount_pct": ":.1f",
            "latitude": False,
            "longitude": False,
        },
        size_max=42,
        scope="asia",
        title="India City Sales & Profit Margin (2024-2025)",
        labels={
            "sales_inr": "Total Sales (INR)",
            "profit_inr": "Total Profit (INR)",
            "profit_margin_pct": "Profit Margin (%)",
            "yoy_growth_pct": "YoY Growth (%)",
            "avg_discount_pct": "Avg Discount (%)",
        },
    )
    fig_sales.update_geos(
        fitbounds="locations",
        showcountries=True,
        countrycolor="#cbd5e1",
        showland=True,
        landcolor="#f8fafc",
        showocean=True,
        oceancolor="#eff6ff",
        showcoastlines=True,
        coastlinecolor="#94a3b8",
    )
    fig_sales.update_layout(
        margin={"r": 20, "t": 60, "l": 20, "b": 20},
        title_font_size=18,
    )
    sales_map_path = maps_dir / "india_city_sales_map.html"
    fig_sales.write_html(sales_map_path, include_plotlyjs="cdn")

    # 2. Strategic Expansion & Risk Map by City / State Segment
    fig_strategy = go.Figure()
    for segment, color in STRATEGY_COLORS.items():
        sub = city_df[city_df["strategy_segment"] == segment]
        if sub.empty:
            continue
        fig_strategy.add_trace(
            go.Scattergeo(
                lat=sub["latitude"],
                lon=sub["longitude"],
                name=segment,
                mode="markers+text" if "Expand" in segment or "Avoid" in segment else "markers",
                text=sub["city"] if "Expand" in segment or "Avoid" in segment else None,
                textposition="top center",
                textfont={"size": 10, "color": "#0f172a"},
                marker={
                    "size": (sub["sales_inr"] / city_df["sales_inr"].max()) * 38 + 8,
                    "color": color,
                    "opacity": 0.85,
                    "line": {"width": 1, "color": "#ffffff"},
                },
                customdata=sub[
                    [
                        "city",
                        "state",
                        "region",
                        "sales_inr",
                        "profit_inr",
                        "profit_margin_pct",
                        "customers",
                        "orders",
                        "yoy_growth_pct",
                    ]
                ].values,
                hovertemplate=(
                    "<b>%{customdata[0]}</b> (%{customdata[1]}, %{customdata[2]})<br>"
                    "Sales: INR %{customdata[3]:,.0f}<br>"
                    "Profit: INR %{customdata[4]:,.0f} (%{customdata[5]:.2f}%)<br>"
                    "Customers: %{customdata[6]:,} | Orders: %{customdata[7]:,}<br>"
                    "YoY Growth: %{customdata[8]:+.1f}%<extra>%{fullData.name}</extra>"
                ),
            )
        )

    fig_strategy.update_geos(
        scope="asia",
        fitbounds="locations",
        showcountries=True,
        countrycolor="#cbd5e1",
        showland=True,
        landcolor="#f8fafc",
        showocean=True,
        oceancolor="#eff6ff",
        showcoastlines=True,
        coastlinecolor="#94a3b8",
    )
    fig_strategy.update_layout(
        title="India Expansion Opportunities & Risk Markets (2024-2025)",
        title_font_size=18,
        legend={"title": {"text": "Strategic Segment"}, "x": 0.01, "y": 0.98},
        margin={"r": 20, "t": 60, "l": 20, "b": 20},
    )
    strategy_map_path = maps_dir / "india_expansion_opportunities_map.html"
    fig_strategy.write_html(strategy_map_path, include_plotlyjs="cdn")

    return [sales_map_path, strategy_map_path]
