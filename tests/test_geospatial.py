"""Pytest validation suite for the Geospatial Data Analysis pipeline."""

from __future__ import annotations

from pathlib import Path

import pytest

from main import run_pipeline
from src.analytics import compute_all_analytics
from src.loader import load_and_validate_data

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def test_data_integrity_and_geo_join() -> None:
    sales, coords, validation = load_and_validate_data(PROJECT_ROOT / "data")
    assert validation.sales_rows == 8979
    assert validation.coord_rows == 45
    assert validation.null_count == 0
    assert validation.unmatched_cities == []
    assert validation.state_mismatches == 0
    assert validation.unique_orders == 5401
    assert validation.unique_customers == 1596
    assert validation.unique_states == 22
    assert validation.unique_cities == 45
    assert len(sales) == 8979
    assert len(coords) == 45


def test_state_aggregations_and_recommendations() -> None:
    sales, coords, _ = load_and_validate_data(PROJECT_ROOT / "data")
    results = compute_all_analytics(sales, coords)

    assert len(results.state_summary) == 22
    assert len(results.city_summary) == 45
    assert results.state_summary["sales_inr"].sum() == pytest.approx(results.kpis["total_sales_inr"], abs=0.5)
    assert results.state_summary["profit_inr"].sum() == pytest.approx(results.kpis["total_profit_inr"], abs=0.5)
    assert results.state_summary["orders"].sum() == results.kpis["unique_orders"]
    assert results.state_summary["customers"].sum() == results.kpis["unique_customers"]

    expand = results.kpis["expand_recommendations"]
    avoid = results.kpis["avoid_recommendations"]
    assert len(expand) == 3
    assert set(expand) == {"Telangana", "Kerala", "Odisha"}
    assert len(avoid) == 2
    assert avoid == ["Bihar", "Jharkhand"]


def test_full_pipeline_generates_artifacts(tmp_path: Path) -> None:
    # Copy data into tmp_path so test exercises full generation cleanly
    data_dst = tmp_path / "data"
    data_dst.mkdir()
    for fname in ("store_sales_india.csv", "city_coordinates.csv"):
        (data_dst / fname).write_bytes((PROJECT_ROOT / "data" / fname).read_bytes())

    run_pipeline(tmp_path)

    expected_files = [
        tmp_path / "outputs" / "state_summary.csv",
        tmp_path / "outputs" / "city_summary.csv",
        tmp_path / "outputs" / "region_summary.csv",
        tmp_path / "outputs" / "category_summary.csv",
        tmp_path / "outputs" / "discount_summary.csv",
        tmp_path / "outputs" / "summary_metrics.json",
        tmp_path / "outputs" / "maps" / "india_city_sales_map.html",
        tmp_path / "outputs" / "maps" / "india_expansion_opportunities_map.html",
        tmp_path / "outputs" / "charts" / "state_sales_and_margin.png",
        tmp_path / "outputs" / "charts" / "demand_vs_presence_quadrant.png",
        tmp_path / "outputs" / "charts" / "india_geo_bubble_map.png",
        tmp_path / "outputs" / "charts" / "discount_vs_profit_and_yoy.png",
        tmp_path / "reports" / "geospatial_analysis_report.md",
    ]
    for path in expected_files:
        assert path.exists(), f"Expected artifact missing: {path}"
        assert path.stat().st_size > 0, f"Generated file is empty: {path}"
