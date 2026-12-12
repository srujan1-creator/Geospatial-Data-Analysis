"""CLI entry point for the VirtualWorks Task 4 Geospatial Data Analysis pipeline."""

from __future__ import annotations

import argparse
from pathlib import Path

from src.analytics import compute_all_analytics
from src.charts import generate_all_charts
from src.loader import load_and_validate_data
from src.maps import generate_interactive_maps
from src.report_builder import build_markdown_report, export_tabular_outputs


def run_pipeline(project_root: Path) -> None:
    """Execute validation, geospatial analytics, maps, charts, and report generation."""
    data_dir = project_root / "data"
    outputs_dir = project_root / "outputs"
    maps_dir = outputs_dir / "maps"
    charts_dir = outputs_dir / "charts"
    reports_dir = project_root / "reports"

    sales, coords, validation = load_and_validate_data(data_dir)
    results = compute_all_analytics(sales, coords)

    export_tabular_outputs(results, validation, outputs_dir)
    map_paths = generate_interactive_maps(results, maps_dir)
    chart_paths = generate_all_charts(results, charts_dir)
    report_path = build_markdown_report(results, reports_dir / "geospatial_analysis_report.md")

    k = results.kpis
    print(f"Geospatial Data Analysis Pipeline Complete ({k['date_range']})")
    print(
        f"Lines: {k['order_lines']:,} | Orders: {k['unique_orders']:,} | "
        f"Customers: {k['unique_customers']:,} | States: {k['states_covered']} | Cities: {k['cities_covered']}"
    )
    print(
        f"Total Sales: INR {k['total_sales_inr']:,.2f} | "
        f"Total Profit: INR {k['total_profit_inr']:,.2f} ({k['overall_profit_margin_pct']:.2f}%) | "
        f"YoY Growth: {k['overall_yoy_growth_pct']:+.2f}%"
    )
    print(f"Expand Recommendations (3): {', '.join(k['expand_recommendations'])}")
    print(f"Avoid Recommendations  (2): {', '.join(k['avoid_recommendations'])}")
    print(f"Generated {len(map_paths)} interactive maps, {len(chart_paths)} PNG charts, and {report_path.name}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run VirtualWorks Task 4 Geospatial Data Analysis pipeline."
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent,
        help="Project root directory containing data/, outputs/, reports/.",
    )
    args = parser.parse_args()
    run_pipeline(args.root)


if __name__ == "__main__":
    main()
