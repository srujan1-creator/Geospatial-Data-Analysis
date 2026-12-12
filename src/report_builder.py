"""Export tabular CSV/JSON analytics outputs and build the Markdown analysis report."""

from __future__ import annotations

import json
from pathlib import Path

from src.analytics import DEMAND_DEFINITION, PRESENCE_DEFINITION, AnalyticsResults
from src.loader import ValidationSummary


def export_tabular_outputs(
    results: AnalyticsResults,
    validation: ValidationSummary,
    outputs_dir: Path,
) -> None:
    """Save aggregated CSV summaries and KPI JSON to outputs_dir."""
    outputs_dir.mkdir(parents=True, exist_ok=True)

    results.state_summary.to_csv(outputs_dir / "state_summary.csv", index=False)
    results.city_summary.to_csv(outputs_dir / "city_summary.csv", index=False)
    results.region_summary.to_csv(outputs_dir / "region_summary.csv", index=False)
    results.category_summary.to_csv(outputs_dir / "category_summary.csv", index=False)
    results.discount_summary.to_csv(outputs_dir / "discount_summary.csv", index=False)

    payload = {
        "kpis": results.kpis,
        "validation": {
            "sales_rows": validation.sales_rows,
            "coord_rows": validation.coord_rows,
            "null_count": validation.null_count,
            "unmatched_cities": validation.unmatched_cities,
            "state_mismatches": validation.state_mismatches,
            "date_min": validation.date_min,
            "date_max": validation.date_max,
        },
        "definitions": {
            "presence": PRESENCE_DEFINITION,
            "demand": DEMAND_DEFINITION,
        },
        "expand_states": results.expand_states[
            [
                "state",
                "region",
                "cities",
                "customers",
                "orders",
                "sales_inr",
                "profit_inr",
                "profit_margin_pct",
                "sales_per_customer_inr",
                "aov_inr",
                "yoy_growth_pct",
                "avg_discount_pct",
                "expansion_score",
            ]
        ].to_dict(orient="records"),
        "avoid_states": results.avoid_states[
            [
                "state",
                "region",
                "cities",
                "customers",
                "orders",
                "sales_inr",
                "profit_inr",
                "profit_margin_pct",
                "sales_per_customer_inr",
                "aov_inr",
                "yoy_growth_pct",
                "avg_discount_pct",
                "loss_line_share_pct",
            ]
        ].to_dict(orient="records"),
        "limitations": results.limitations,
    }

    (outputs_dir / "summary_metrics.json").write_text(
        json.dumps(payload, indent=2),
        encoding="utf-8",
    )


def build_markdown_report(results: AnalyticsResults, output_path: Path) -> Path:
    """Write the complete VirtualWorks Task 4 Geospatial Data Analysis report."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    k = results.kpis

    lines: list[str] = [
        "# Geospatial Data Analysis Report — India Store Sales (2024–2025)",
        "",
        "**Task:** VirtualWorks Data Analytics Internship — Task 4 (Geospatial Data Analysis)  ",
        f"**Coverage:** {k['date_range']} | **{k['order_lines']:,}** order lines | **{k['unique_orders']:,}** orders | **{k['unique_customers']:,}** customers across **{k['cities_covered']}** cities in **{k['states_covered']}** states",
        "",
        "---",
        "",
        "## 1. Executive Summary",
        "",
        "| Metric | Value | Notes |",
        "|---|---:|---|",
        f"| **Total Sales (2024–2025)** | `INR {k['total_sales_inr']:,.2f}` | 2024: `INR {k['sales_2024_inr']:,.2f}` → 2025: `INR {k['sales_2025_inr']:,.2f}` (`{k['overall_yoy_growth_pct']:+.2f}%` YoY) |",
        f"| **Total Profit (2024–2025)** | `INR {k['total_profit_inr']:,.2f}` | Overall net profit margin: `{k['overall_profit_margin_pct']:.2f}%` |",
        f"| **Unique Orders / Customers** | `{k['unique_orders']:,}` / `{k['unique_customers']:,}` | `INR {k['national_aov_inr']:,.2f}` AOV; `INR {k['national_sales_per_customer_inr']:,.2f}` sales/customer |",
        f"| **Average Discount** | `{k['avg_discount_pct']:.2f}%` | Orders above `10%` discount drive net losses |",
        f"| **Top State by Sales** | `{k['top_state_by_sales']}` | `INR {k['top_state_sales_inr']:,.2f}` across 4 cities |",
        f"| **Recommended Expansion States (3)** | `{', '.join(k['expand_recommendations'])}` | Low presence + highest demand & healthy margins |",
        f"| **States to Avoid (2)** | `{', '.join(k['avoid_recommendations'])}` | Severe negative margins, heavy discounting & shrinking YoY sales |",
        "",
        "---",
        "",
        "## 2. Definitions: Presence vs. Demand",
        "",
        "Before comparing states, **Presence** and **Demand** are defined explicitly as independent dimensions:",
        "",
        f"- **Market Presence:** {PRESENCE_DEFINITION}",
        f"- **Customer Demand:** {DEMAND_DEFINITION}",
        "",
        "States with **Low Presence (`< 50` customers)**, **High Demand (`Demand Index >= 65`)**, and **Healthy Unit Economics (`Profit Margin >= 3.0%`)** form the prime expansion quadrant.",
        "",
        "---",
        "",
        "## 3. Strategic Recommendations (With Numbers)",
        "",
        "### Top 3 States to Expand In",
        "",
        "| Rank | State | Region | Cities | Customers | Orders | Total Sales (INR) | Profit (INR) | Profit Margin | Sales / Customer | AOV (INR) | YoY Growth | Avg Discount |",
        "|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]

    for idx, (_, row) in enumerate(results.expand_states.iterrows(), start=1):
        lines.append(
            f"| {idx} | **{row['state']}** | {row['region']} | {int(row['cities'])} | {int(row['customers'])} | "
            f"{int(row['orders'])} | {row['sales_inr']:,.2f} | {row['profit_inr']:,.2f} | "
            f"{row['profit_margin_pct']:.2f}% | {row['sales_per_customer_inr']:,.2f} | "
            f"{row['aov_inr']:,.2f} | {row['yoy_growth_pct']:+.2f}% | {row['avg_discount_pct']:.2f}% |"
        )

    lines.extend(
        [
            "",
            "**Why these 3 states:**",
            "1. **Telangana** leads India in purchasing intensity (`INR 78,023.71` sales/customer, `INR 22,292.49` AOV) and YoY momentum (`+42.00%`), yet has only `48` customers across `2` cities (Hyderabad, Warangal), maintaining a `4.56%` profit margin at a low `6.67%` average discount.",
            "2. **Kerala** delivers India's highest profit margin (`7.45%`, `INR 217,436.85` profit) alongside `+38.00%` YoY growth, `INR 67,897.60` sales/customer, and `INR 20,135.15` AOV across just `43` customers (`6.20%` average discount).",
            "3. **Odisha** operates out of a single city (Bhubaneswar, `24` customers, `84` orders) yet ranks #2 nationally in sales/customer (`INR 67,956.13`), #3 in AOV (`INR 19,416.04`), and #3 in YoY growth (`+36.00%`) with a `4.04%` profit margin.",
            "",
            "### 2 States to Avoid (For Immediate Expansion)",
            "",
            "| Rank | State | Region | Customers | Orders | Total Sales (INR) | Net Loss (INR) | Profit Margin | Loss Lines (%) | Sales / Customer | AOV (INR) | YoY Growth | Avg Discount |",
            "|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )

    for idx, (_, row) in enumerate(results.avoid_states.iterrows(), start=1):
        lines.append(
            f"| {idx} | **{row['state']}** | {row['region']} | {int(row['customers'])} | {int(row['orders'])} | "
            f"{row['sales_inr']:,.2f} | {row['profit_inr']:,.2f} | {row['profit_margin_pct']:.2f}% | "
            f"{row['loss_line_share_pct']:.1f}% | {row['sales_per_customer_inr']:,.2f} | "
            f"{row['aov_inr']:,.2f} | {row['yoy_growth_pct']:+.2f}% | {row['avg_discount_pct']:.2f}% |"
        )

    lines.extend(
        [
            "",
            "**Why avoid these 2 states:**",
            "1. **Bihar** posts the worst profitability in India (`-12.14%` margin, `-INR 136,873.29` net loss) with `66.15%` of order lines losing money (`127 / 192`), driven by excessive `33.75%` average discounting, the lowest AOV (`INR 10,067.57`), and `-2.00%` YoY sales contraction.",
            "2. **Jharkhand** exhibits the steepest revenue contraction (`-4.00%` YoY) and second-worst profitability (`-7.71%` margin, `-INR 62,279.37` net loss) with `32.24%` average discounting and `58.96%` unprofitable order lines (`79 / 134`).",
            "",
            "---",
            "",
            "## 4. Full State-Level Performance Table (22 States)",
            "",
            "| State | Region | Cities | Orders | Customers | Sales (INR) | Profit (INR) | Margin | Sales/Cust | AOV (INR) | YoY Growth | Avg Disc | Strategy Segment |",
            "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|",
        ]
    )

    for _, row in results.state_summary.iterrows():
        lines.append(
            f"| {row['state']} | {row['region']} | {int(row['cities'])} | {int(row['orders'])} | "
            f"{int(row['customers'])} | {row['sales_inr']:,.2f} | {row['profit_inr']:,.2f} | "
            f"{row['profit_margin_pct']:.2f}% | {row['sales_per_customer_inr']:,.2f} | "
            f"{row['aov_inr']:,.2f} | {row['yoy_growth_pct']:+.2f}% | {row['avg_discount_pct']:.2f}% | "
            f"{row['strategy_segment']} |"
        )

    lines.extend(
        [
            "",
            "---",
            "",
            "## 5. Discounting Impact & Category Insights",
            "",
            "| Discount Tier | Order Lines | Sales (INR) | Profit (INR) | Profit Margin |",
            "|---|---:|---:|---:|---:|",
        ]
    )

    for _, row in results.discount_summary.iterrows():
        lines.append(
            f"| {row['discount_tier']} | {int(row['order_lines']):,} | {row['sales_inr']:,.2f} | "
            f"{row['profit_inr']:,.2f} | {row['profit_margin_pct']:.2f}% |"
        )

    lines.extend(
        [
            "",
            "- Discounts above **10%** turn unit economics sharply negative (`-INR 2,106,942.30` combined loss across `3,815` lines).",
            "- By category, **Technology** (`INR 49.19M` sales, `INR 1.79M` profit) and **Office Supplies** (`INR 10.91M` sales, `INR 0.78M` profit) drive all profits, whereas **Furniture** (`INR 17.61M` sales, `-INR 0.18M` net loss) drags margins due to `Bookcases` (`-INR 250,138.06`) and `Tables` (`-INR 189,190.87`).",
            "",
            "---",
            "",
            "## 6. Data Limitations",
            "",
        ]
    )

    for idx, lim in enumerate(results.limitations, start=1):
        lines.append(f"{idx}. {lim}")

    lines.append("")
    output_path.write_text("\n".join(lines), encoding="utf-8")
    return output_path
