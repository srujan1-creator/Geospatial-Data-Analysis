# Geospatial Data Analysis — VirtualWorks Task 4

End-to-end Python geospatial analytics pipeline, interactive Plotly maps, publication-ready charts, and strategic expansion report for India store sales (`2024–2025`).

**Source:** VirtualWorks practice dataset (`store_sales_india.csv` + `city_coordinates.csv`)

---

## Key Findings (2024–2025)

| Metric | Value | Notes |
|---|---|---|
| **Order Lines / Unique Orders** | `8,979` / `5,401` | Multi-line orders across `1,596` unique customers |
| **Geographic Coverage** | `22` States / `45` Cities | `100%` city coordinate match (`6` regions) |
| **Total Sales (2024–2025)** | `INR 77,706,001.22` | `2024`: `INR 37.21M` → `2025`: `INR 40.50M` (`+8.85%` YoY) |
| **Total Profit / Net Margin** | `INR 2,389,298.99` (`3.07%`) | Orders discounted `> 10%` generate `-INR 2.11M` net loss |
| **Top State by Sales** | `Maharashtra` (`INR 12.86M`) | Followed by `Karnataka` (`INR 9.29M`) and `Delhi` (`INR 8.85M`) |

---

## Presence vs. Demand Framework

- **Presence:** Footprint measured by **Unique Customers** and **Unique Orders** (with active city count). States below `50` customers are treated as **Low Presence**.
- **Demand:** Purchasing intensity and growth momentum measured by **Sales per Customer (INR)**, **Average Order Value (INR)**, and **YoY Sales Growth (2024 → 2025 %)**, gated by **Profit Margin (%)** so discount-bought losses are excluded.

### 3 Recommended States to Expand In

| State | Customers | Orders | Total Sales (INR) | Profit (INR) | Profit Margin | Sales / Customer | AOV (INR) | YoY Growth | Avg Discount |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Telangana** | `48` | `168` | `3,745,137.87` | `170,781.73` | `4.56%` | `78,023.71` | `22,292.49` | `+42.00%` | `6.67%` |
| **Kerala** | `43` | `145` | `2,919,596.72` | `217,436.85` | `7.45%` | `67,897.60` | `20,135.15` | `+38.00%` | `6.20%` |
| **Odisha** | `24` | `84` | `1,630,947.15` | `65,875.40` | `4.04%` | `67,956.13` | `19,416.04` | `+36.00%` | `7.64%` |

### 2 States to Avoid (Until Margin Turnaround)

| State | Customers | Orders | Total Sales (INR) | Net Loss (INR) | Profit Margin | Sales / Customer | AOV (INR) | YoY Growth | Avg Discount |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Bihar** | `34` | `112` | `1,127,568.35` | `-136,873.29` | `-12.14%` | `33,163.78` | `10,067.57` | `-2.00%` | `33.75%` |
| **Jharkhand** | `22` | `78` | `807,707.13` | `-62,279.37` | `-7.71%` | `36,713.96` | `10,355.22` | `-4.00%` | `32.24%` |

---

## Visual Highlights

![Presence vs Demand Quadrant](outputs/charts/demand_vs_presence_quadrant.png)
![India Geospatial Bubble Map](outputs/charts/india_geo_bubble_map.png)
![State Sales and Margin](outputs/charts/state_sales_and_margin.png)
![Discount vs Profit and YoY Growth](outputs/charts/discount_vs_profit_and_yoy.png)

---

## Data Limitations

1. **No external market-size / population denominator:** Only internal transactions across 45 cities in 22 states are captured (no population, office-worker density, store count, or marketing spend), so low customer volume cannot distinguish untapped market potential from smaller addressable demand.
2. **Synthetic data characteristics:** State YoY growth rates fall on exact integer percentages (`+42%`, `+38%`, `-4%`), and zero customers appear in multiple cities/states.
3. **Missing unit-cost & campaign context:** `order_id` repeats across multi-item lines (`8,979` lines / `5,401` orders), and return flags or promotional drivers are absent.

---

## Project Structure

```text
Geospatial-Data-Analysis/
├── data/
│   ├── store_sales_india.csv       # 8,979 sales order lines (2024-2025)
│   ├── city_coordinates.csv        # Lat/Lon coordinates for 45 cities
│   ├── mapping_guide.md            # Tooling & demand/presence reference
│   └── task_instructions.txt       # VirtualWorks Task 4 brief
├── src/
│   ├── __init__.py
│   ├── loader.py                   # CSV loading & geo integrity checks
│   ├── analytics.py                # State, city, region, discount & Presence/Demand scoring
│   ├── maps.py                     # Interactive Plotly HTML bubble maps
│   ├── charts.py                   # 4 static PNG charts (matplotlib/seaborn)
│   └── report_builder.py           # CSV/JSON exports & Markdown report
├── tests/
│   └── test_geospatial.py          # Pytest validation suite
├── outputs/
│   ├── maps/                       # Interactive Plotly HTML maps
│   ├── charts/                     # High-DPI PNG visualizations
│   └── *.csv / summary_metrics.json
├── reports/
│   └── geospatial_analysis_report.md
├── main.py                         # Pipeline CLI entry point
└── requirements.txt
```

---

## Quickstart

```bash
pip install -r requirements.txt
python main.py
python -m pytest -v
```
