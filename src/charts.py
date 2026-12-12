"""Publication-ready static PNG charts using matplotlib and seaborn."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import seaborn as sns

from src.analytics import AnalyticsResults

sns.set_theme(style="whitegrid", context="notebook")

STRATEGY_PALETTE = {
    "Expand (High Demand, Low Presence)": "#16a34a",
    "Core Market (High Presence)": "#2563eb",
    "Selective Watchlist": "#f59e0b",
    "Caution (Negative Margin)": "#ea580c",
    "Avoid (Severe Loss & Contraction)": "#dc2626",
}


def _plot_state_sales_and_margin(results: AnalyticsResults, out_path: Path) -> Path:
    df = results.state_summary.sort_values("sales_inr", ascending=True).copy()
    df["sales_lakhs"] = df["sales_inr"] / 1e5
    colors = [STRATEGY_PALETTE.get(seg, "#64748b") for seg in df["strategy_segment"]]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 9), sharey=True, gridspec_kw={"width_ratios": [1.35, 1]})

    ax1.barh(df["state"], df["sales_lakhs"], color=colors, edgecolor="white", linewidth=0.6)
    ax1.set_title("Total Sales by State (INR Lakhs)", fontsize=13, fontweight="bold", pad=10)
    ax1.set_xlabel("Total Sales (INR Lakhs)", fontsize=11)
    ax1.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:,.0f}L"))
    for i, val in enumerate(df["sales_lakhs"]):
        ax1.text(val + 1.5, i, f"INR {val:,.1f}L", va="center", fontsize=8.5, color="#1e293b")
    ax1.set_xlim(0, df["sales_lakhs"].max() * 1.18)

    margin_colors = ["#dc2626" if m < 0 else "#16a34a" if m >= 4.0 else "#2563eb" for m in df["profit_margin_pct"]]
    ax2.barh(df["state"], df["profit_margin_pct"], color=margin_colors, edgecolor="white", linewidth=0.6)
    ax2.axvline(0, color="#0f172a", linewidth=1.0)
    ax2.set_title("Profit Margin by State (%)", fontsize=13, fontweight="bold", pad=10)
    ax2.set_xlabel("Profit Margin (%)", fontsize=11)
    for i, val in enumerate(df["profit_margin_pct"]):
        offset = 0.25 if val >= 0 else -0.25
        ha = "left" if val >= 0 else "right"
        ax2.text(val + offset, i, f"{val:+.2f}%", va="center", ha=ha, fontsize=8.5, color="#1e293b")
    ax2.set_xlim(df["profit_margin_pct"].min() - 3.2, df["profit_margin_pct"].max() + 2.5)

    handles = [
        plt.Line2D([0], [0], color=col, lw=7, label=lbl)
        for lbl, col in STRATEGY_PALETTE.items()
    ]
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=True, fontsize=9.5, bbox_to_anchor=(0.5, 0.01))
    fig.suptitle(
        "India State Sales Volume & Profitability Overview (2024-2025)",
        fontsize=15,
        fontweight="bold",
        y=0.98,
    )
    plt.tight_layout(rect=[0, 0.07, 1, 0.95])
    fig.savefig(out_path, dpi=200)
    plt.close(fig)
    return out_path


def _plot_demand_vs_presence(results: AnalyticsResults, out_path: Path) -> Path:
    df = results.state_summary.copy()

    fig, ax = plt.subplots(figsize=(12.5, 8))
    for segment, color in STRATEGY_PALETTE.items():
        sub = df[df["strategy_segment"] == segment]
        if sub.empty:
            continue
        ax.scatter(
            sub["customers"],
            sub["sales_per_customer_inr"] / 1e3,
            s=sub["orders"] * 1.15 + 70,
            color=color,
            alpha=0.85,
            edgecolors="#0f172a",
            linewidths=0.8,
            label=segment,
            zorder=3,
        )

    # Quadrant reference lines
    ax.axvline(50, color="#475569", linestyle="--", linewidth=1.2, zorder=2)
    ax.axhline(55, color="#475569", linestyle="--", linewidth=1.2, zorder=2)

    # Shaded expansion sweet spot (Low Presence < 50 customers, High Demand >= 55k/customer)
    ax.axvspan(0, 50, ymin=0.45, ymax=1.0, color="#dcfce7", alpha=0.35, zorder=1)
    ax.text(
        6,
        80.5,
        "EXPANSION SWEET SPOT\n(Low Presence + High Demand)",
        fontsize=10,
        fontweight="bold",
        color="#15803d",
    )

    label_offsets = {
        "Telangana": (8, 0.8),
        "Odisha": (10, 2.2),
        "Kerala": (10, -2.5),
        "Assam": (10, -3.2),
        "Bihar": (8, -1.2),
        "Jharkhand": (10, -2.0),
        "Chhattisgarh": (10, -1.0),
        "Madhya Pradesh": (8, -2.4),
        "Uttar Pradesh": (-24, -4.2),
        "Maharashtra": (-30, 2.8),
        "Karnataka": (8, 2.0),
        "Delhi": (8, -2.8),
        "Gujarat": (8, 2.0),
        "Tamil Nadu": (8, -2.5),
        "West Bengal": (8, -2.5),
        "Rajasthan": (8, 2.0),
        "Haryana": (8, 2.2),
        "Andhra Pradesh": (10, 3.8),
        "Chandigarh": (-14, 5.2),
        "Uttarakhand": (-12, -3.5),
        "Goa": (-10, -6.5),
        "Punjab": (8, -2.2),
    }

    for _, row in df.iterrows():
        state = row["state"]
        dx, dy = label_offsets.get(state, (5, 0.6))
        weight = "bold" if ("Expand" in row["strategy_segment"] or "Avoid" in row["strategy_segment"]) else "normal"
        ax.annotate(
            f"{state} ({row['yoy_growth_pct']:+.0f}% YoY)",
            xy=(row["customers"], row["sales_per_customer_inr"] / 1e3),
            xytext=(row["customers"] + dx, row["sales_per_customer_inr"] / 1e3 + dy),
            fontsize=8.2,
            fontweight=weight,
            color="#0f172a",
            arrowprops={"arrowstyle": "-", "color": "#94a3b8", "lw": 0.6},
        )

    ax.set_title(
        "Presence vs. Demand Matrix: Identifying Expansion & Avoid States (2024-2025)",
        fontsize=14,
        fontweight="bold",
        pad=12,
    )
    ax.set_xlabel("Market Presence: Unique Customers in State", fontsize=11)
    ax.set_ylabel("Customer Demand: Sales per Customer (INR Thousands)", fontsize=11)
    ax.set_xlim(0, df["customers"].max() + 30)
    ax.set_ylim(28, 84)
    ax.legend(title="Strategic Segment (bubble size = orders)", loc="upper right", frameon=True, fontsize=9)

    plt.tight_layout()
    fig.savefig(out_path, dpi=200)
    plt.close(fig)
    return out_path


def _plot_geo_bubble_map(results: AnalyticsResults, out_path: Path) -> Path:
    city_df = results.city_summary.copy()

    fig, ax = plt.subplots(figsize=(10.5, 11))
    ax.set_facecolor("#f8fafc")

    # Bubble size scaled by sales, color by profit margin
    sizes = (city_df["sales_inr"] / city_df["sales_inr"].max()) * 1100 + 80
    scatter = ax.scatter(
        city_df["longitude"],
        city_df["latitude"],
        s=sizes,
        c=city_df["profit_margin_pct"],
        cmap="RdYlGn",
        vmin=-13,
        vmax=8,
        alpha=0.86,
        edgecolors="#0f172a",
        linewidths=0.9,
        zorder=3,
    )
    cbar = plt.colorbar(scatter, ax=ax, shrink=0.72, pad=0.02)
    cbar.set_label("Profit Margin (%)", fontsize=11)

    highlight_cities = {
        "Mumbai": (-3.0, -1.1),
        "Delhi": (-2.4, 0.7),
        "Bengaluru": (0.5, -0.9),
        "Hyderabad": (-3.6, -0.7),
        "Warangal": (0.6, 0.5),
        "Kochi": (-2.6, -0.5),
        "Thiruvananthapuram": (0.5, -0.45),
        "Bhubaneswar": (0.6, -0.5),
        "Patna": (-3.0, 0.6),
        "Ranchi": (-3.0, -0.6),
        "Chennai": (0.5, 0.45),
        "Kolkata": (0.6, -0.6),
        "Ahmedabad": (-3.2, 0.5),
        "Guwahati": (-2.8, 0.65),
    }

    for _, row in city_df.iterrows():
        city = row["city"]
        if city in highlight_cities:
            dx, dy = highlight_cities[city]
            sales_l = row["sales_inr"] / 1e5
            ax.annotate(
                f"{city}\n(INR {sales_l:.1f}L | {row['profit_margin_pct']:+.1f}%)",
                xy=(row["longitude"], row["latitude"]),
                xytext=(row["longitude"] + dx, row["latitude"] + dy),
                fontsize=8.2,
                fontweight="bold" if row["state"] in {"Telangana", "Kerala", "Odisha", "Bihar", "Jharkhand"} else "normal",
                color="#0f172a",
                bbox={"boxstyle": "round,pad=0.2", "fc": "white", "ec": "#cbd5e1", "alpha": 0.85},
                arrowprops={"arrowstyle": "->", "color": "#64748b", "lw": 0.7},
                zorder=4,
            )

    ax.set_xlim(68.0, 95.5)
    ax.set_ylim(6.8, 34.0)
    ax.set_xlabel("Longitude (°E)", fontsize=11)
    ax.set_ylabel("Latitude (°N)", fontsize=11)
    ax.set_title(
        "Geospatial Footprint: 45 Cities by Sales Volume & Profit Margin (2024-2025)",
        fontsize=13.5,
        fontweight="bold",
        pad=12,
    )
    ax.grid(True, linestyle=":", alpha=0.6, color="#94a3b8")

    plt.tight_layout()
    fig.savefig(out_path, dpi=200)
    plt.close(fig)
    return out_path


def _plot_discount_and_yoy(results: AnalyticsResults, out_path: Path) -> Path:
    df = results.state_summary.copy()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6.5))

    # Left: Average Discount % vs Profit Margin %
    colors = [STRATEGY_PALETTE.get(seg, "#64748b") for seg in df["strategy_segment"]]
    ax1.scatter(
        df["avg_discount_pct"],
        df["profit_margin_pct"],
        s=df["sales_inr"] / 80000 + 60,
        c=colors,
        alpha=0.85,
        edgecolors="#0f172a",
        linewidths=0.8,
        zorder=3,
    )
    ax1.axhline(0, color="#0f172a", linewidth=1.0, linestyle="--")

    # Fit linear trendline
    m, b = np.polyfit(df["avg_discount_pct"], df["profit_margin_pct"], 1)
    x_line = np.linspace(df["avg_discount_pct"].min(), df["avg_discount_pct"].max(), 100)
    ax1.plot(x_line, m * x_line + b, color="#475569", linestyle=":", linewidth=1.6, label="Linear trend")

    disc_offsets = {
        "Kerala": (0.8, 0.1),
        "Telangana": (1.8, 1.2),
        "Assam": (2.2, -0.2),
        "Odisha": (-2.1, -1.3),
        "Madhya Pradesh": (0.7, -0.6),
        "Uttar Pradesh": (0.9, 0.6),
        "Jharkhand": (-2.4, 0.9),
        "Bihar": (-1.8, 0.9),
    }
    for _, row in df.iterrows():
        if row["state"] in disc_offsets:
            dx, dy = disc_offsets[row["state"]]
            ax1.annotate(
                row["state"],
                xy=(row["avg_discount_pct"], row["profit_margin_pct"]),
                xytext=(row["avg_discount_pct"] + dx, row["profit_margin_pct"] + dy),
                fontsize=8.5,
                fontweight="bold",
                arrowprops={"arrowstyle": "-", "color": "#94a3b8", "lw": 0.6},
            )

    ax1.set_title("Discounting Erosion: Avg Discount (%) vs. Profit Margin (%)", fontsize=12.5, fontweight="bold")
    ax1.set_xlabel("Average Discount (%)", fontsize=11)
    ax1.set_ylabel("Profit Margin (%)", fontsize=11)
    ax1.legend(loc="upper right")

    # Right: YoY Sales Growth (2024 -> 2025)
    yoy_df = df.sort_values("yoy_growth_pct", ascending=True)
    yoy_colors = [
        "#dc2626" if g < 0 else "#16a34a" if g >= 30 else "#2563eb"
        for g in yoy_df["yoy_growth_pct"]
    ]
    ax2.barh(yoy_df["state"], yoy_df["yoy_growth_pct"], color=yoy_colors, edgecolor="white")
    ax2.axvline(0, color="#0f172a", linewidth=1.0)
    ax2.set_title("YoY Sales Growth by State (2024 to 2025 %)", fontsize=12.5, fontweight="bold")
    ax2.set_xlabel("YoY Sales Growth (%)", fontsize=11)
    for i, val in enumerate(yoy_df["yoy_growth_pct"]):
        offset = 0.7 if val >= 0 else -0.7
        ha = "left" if val >= 0 else "right"
        ax2.text(val + offset, i, f"{val:+.1f}%", va="center", ha=ha, fontsize=8.2)
    ax2.set_xlim(yoy_df["yoy_growth_pct"].min() - 7, yoy_df["yoy_growth_pct"].max() + 8)

    fig.suptitle(
        "Profitability Drivers & Growth Momentum Across Indian States",
        fontsize=14.5,
        fontweight="bold",
        y=0.98,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(out_path, dpi=200)
    plt.close(fig)
    return out_path


def generate_all_charts(results: AnalyticsResults, charts_dir: Path) -> list[Path]:
    """Generate all PNG charts and return their file paths."""
    charts_dir.mkdir(parents=True, exist_ok=True)
    return [
        _plot_state_sales_and_margin(results, charts_dir / "state_sales_and_margin.png"),
        _plot_demand_vs_presence(results, charts_dir / "demand_vs_presence_quadrant.png"),
        _plot_geo_bubble_map(results, charts_dir / "india_geo_bubble_map.png"),
        _plot_discount_and_yoy(results, charts_dir / "discount_vs_profit_and_yoy.png"),
    ]
