# Geospatial Data Analysis Report — India Store Sales (2024–2025)

**Task:** VirtualWorks Data Analytics Internship — Task 4 (Geospatial Data Analysis)  
**Coverage:** 2024-01-01 to 2025-12-31 | **8,979** order lines | **5,401** orders | **1,596** customers across **45** cities in **22** states

---

## 1. Executive Summary

| Metric | Value | Notes |
|---|---:|---|
| **Total Sales (2024–2025)** | `INR 77,706,001.22` | 2024: `INR 37,206,108.49` → 2025: `INR 40,499,892.73` (`+8.85%` YoY) |
| **Total Profit (2024–2025)** | `INR 2,389,298.99` | Overall net profit margin: `3.07%` |
| **Unique Orders / Customers** | `5,401` / `1,596` | `INR 14,387.34` AOV; `INR 48,687.97` sales/customer |
| **Average Discount** | `10.50%` | Orders above `10%` discount drive net losses |
| **Top State by Sales** | `Maharashtra` | `INR 12,857,731.05` across 4 cities |
| **Recommended Expansion States (3)** | `Telangana, Kerala, Odisha` | Low presence + highest demand & healthy margins |
| **States to Avoid (2)** | `Bihar, Jharkhand` | Severe negative margins, heavy discounting & shrinking YoY sales |

---

## 2. Definitions: Presence vs. Demand

Before comparing states, **Presence** and **Demand** are defined explicitly as independent dimensions:

- **Market Presence:** Presence measures existing market footprint in a state: primary metric is Unique Customers (supported by Unique Orders and active Cities). States with fewer than 50 unique customers (below the national expansion threshold) are classified as Low Presence.
- **Customer Demand:** Demand measures purchasing intensity and momentum: Sales per Customer (INR), Average Order Value / AOV (INR), and YoY Sales Growth (2024 to 2025 %), paired with Profit Margin (%) as a unit-economics guardrail so discount-driven losses are excluded.

States with **Low Presence (`< 50` customers)**, **High Demand (`Demand Index >= 65`)**, and **Healthy Unit Economics (`Profit Margin >= 3.0%`)** form the prime expansion quadrant.

---

## 3. Strategic Recommendations (With Numbers)

### Top 3 States to Expand In

| Rank | State | Region | Cities | Customers | Orders | Total Sales (INR) | Profit (INR) | Profit Margin | Sales / Customer | AOV (INR) | YoY Growth | Avg Discount |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | **Telangana** | South | 2 | 48 | 168 | 3,745,137.87 | 170,781.73 | 4.56% | 78,023.71 | 22,292.49 | +42.00% | 6.67% |
| 2 | **Kerala** | South | 3 | 43 | 145 | 2,919,596.72 | 217,436.85 | 7.45% | 67,897.60 | 20,135.15 | +38.00% | 6.20% |
| 3 | **Odisha** | East | 1 | 24 | 84 | 1,630,947.15 | 65,875.40 | 4.04% | 67,956.13 | 19,416.04 | +36.00% | 7.64% |

**Why these 3 states:**
1. **Telangana** leads India in purchasing intensity (`INR 78,023.71` sales/customer, `INR 22,292.49` AOV) and YoY momentum (`+42.00%`), yet has only `48` customers across `2` cities (Hyderabad, Warangal), maintaining a `4.56%` profit margin at a low `6.67%` average discount.
2. **Kerala** delivers India's highest profit margin (`7.45%`, `INR 217,436.85` profit) alongside `+38.00%` YoY growth, `INR 67,897.60` sales/customer, and `INR 20,135.15` AOV across just `43` customers (`6.20%` average discount).
3. **Odisha** operates out of a single city (Bhubaneswar, `24` customers, `84` orders) yet ranks #2 nationally in sales/customer (`INR 67,956.13`), #3 in AOV (`INR 19,416.04`), and #3 in YoY growth (`+36.00%`) with a `4.04%` profit margin.

### 2 States to Avoid (For Immediate Expansion)

| Rank | State | Region | Customers | Orders | Total Sales (INR) | Net Loss (INR) | Profit Margin | Loss Lines (%) | Sales / Customer | AOV (INR) | YoY Growth | Avg Discount |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | **Bihar** | East | 34 | 112 | 1,127,568.35 | -136,873.29 | -12.14% | 66.1% | 33,163.78 | 10,067.57 | -2.00% | 33.75% |
| 2 | **Jharkhand** | East | 22 | 78 | 807,707.13 | -62,279.37 | -7.71% | 59.0% | 36,713.96 | 10,355.22 | -4.00% | 32.24% |

**Why avoid these 2 states:**
1. **Bihar** posts the worst profitability in India (`-12.14%` margin, `-INR 136,873.29` net loss) with `66.15%` of order lines losing money (`127 / 192`), driven by excessive `33.75%` average discounting, the lowest AOV (`INR 10,067.57`), and `-2.00%` YoY sales contraction.
2. **Jharkhand** exhibits the steepest revenue contraction (`-4.00%` YoY) and second-worst profitability (`-7.71%` margin, `-INR 62,279.37` net loss) with `32.24%` average discounting and `58.96%` unprofitable order lines (`79 / 134`).

---

## 4. Full State-Level Performance Table (22 States)

| State | Region | Cities | Orders | Customers | Sales (INR) | Profit (INR) | Margin | Sales/Cust | AOV (INR) | YoY Growth | Avg Disc | Strategy Segment |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Maharashtra | West | 4 | 894 | 261 | 12,857,731.05 | 446,570.81 | 3.47% | 49,263.34 | 14,382.25 | +5.00% | 9.45% | Core Market (High Presence) |
| Karnataka | South | 3 | 615 | 181 | 9,287,337.92 | 436,737.73 | 4.70% | 51,311.26 | 15,101.36 | +8.00% | 8.90% | Core Market (High Presence) |
| Delhi | North | 1 | 615 | 185 | 8,845,083.76 | 409,934.42 | 4.63% | 47,811.26 | 14,382.25 | +4.00% | 8.46% | Core Market (High Presence) |
| Tamil Nadu | South | 3 | 447 | 134 | 6,107,422.31 | 242,547.85 | 3.97% | 45,577.78 | 13,663.14 | +6.00% | 8.79% | Core Market (High Presence) |
| Gujarat | West | 4 | 391 | 119 | 5,623,459.66 | 229,967.39 | 4.09% | 47,255.96 | 14,382.25 | +7.00% | 8.95% | Core Market (High Presence) |
| Uttar Pradesh | North | 5 | 447 | 134 | 5,464,535.79 | -31,709.09 | -0.58% | 40,780.12 | 12,224.91 | +10.00% | 13.23% | Caution (Negative Margin) |
| Telangana | South | 2 | 168 | 48 | 3,745,137.87 | 170,781.73 | 4.56% | 78,023.71 | 22,292.49 | +42.00% | 6.67% | Expand (High Demand, Low Presence) |
| West Bengal | East | 2 | 280 | 84 | 3,624,327.00 | 79,475.58 | 2.19% | 43,146.75 | 12,944.02 | +2.00% | 11.67% | Core Market (High Presence) |
| Haryana | North | 2 | 224 | 66 | 3,382,705.16 | 151,453.24 | 4.48% | 51,253.11 | 15,101.36 | +6.00% | 8.92% | Core Market (High Presence) |
| Kerala | South | 3 | 145 | 43 | 2,919,596.72 | 217,436.85 | 7.45% | 67,897.60 | 20,135.15 | +38.00% | 6.20% | Expand (High Demand, Low Presence) |
| Rajasthan | North | 2 | 224 | 66 | 2,899,461.59 | 91,576.27 | 3.16% | 43,931.24 | 12,944.02 | +3.00% | 9.18% | Core Market (High Presence) |
| Madhya Pradesh | Central | 2 | 157 | 45 | 1,919,311.22 | -39,590.73 | -2.06% | 42,651.36 | 12,224.91 | +0.00% | 14.09% | Caution (Negative Margin) |
| Punjab | North | 2 | 134 | 38 | 1,830,860.50 | -6,043.09 | -0.33% | 48,180.54 | 13,663.14 | +0.00% | 12.66% | Caution (Negative Margin) |
| Andhra Pradesh | South | 2 | 123 | 35 | 1,769,016.70 | 56,789.79 | 3.21% | 50,543.33 | 14,382.25 | +12.00% | 8.84% | Selective Watchlist |
| Odisha | East | 1 | 84 | 24 | 1,630,947.15 | 65,875.40 | 4.04% | 67,956.13 | 19,416.04 | +36.00% | 7.64% | Expand (High Demand, Low Presence) |
| Bihar | East | 1 | 112 | 34 | 1,127,568.35 | -136,873.29 | -12.14% | 33,163.78 | 10,067.57 | -2.00% | 33.75% | Avoid (Severe Loss & Contraction) |
| Assam | North-East | 1 | 56 | 16 | 1,047,027.77 | 45,669.19 | 4.36% | 65,439.24 | 18,696.92 | +33.00% | 7.00% | Expand (High Demand, Low Presence) |
| Chandigarh | North | 1 | 56 | 17 | 845,676.26 | 31,924.43 | 3.78% | 49,745.66 | 15,101.36 | +4.00% | 8.63% | Selective Watchlist |
| Jharkhand | East | 1 | 78 | 22 | 807,707.13 | -62,279.37 | -7.71% | 36,713.96 | 10,355.22 | -4.00% | 32.24% | Avoid (Severe Loss & Contraction) |
| Goa | West | 1 | 45 | 14 | 679,561.30 | 1,560.78 | 0.23% | 48,540.09 | 15,101.36 | +6.00% | 9.35% | Selective Watchlist |
| Uttarakhand | North | 1 | 50 | 13 | 647,201.26 | -8,482.71 | -1.31% | 49,784.71 | 12,944.03 | +5.00% | 13.01% | Caution (Negative Margin) |
| Chhattisgarh | Central | 1 | 56 | 17 | 644,324.75 | -4,024.19 | -0.62% | 37,901.46 | 11,505.80 | +2.00% | 15.31% | Caution (Negative Margin) |

---

## 5. Discounting Impact & Category Insights

| Discount Tier | Order Lines | Sales (INR) | Profit (INR) | Profit Margin |
|---|---:|---:|---:|---:|
| 0% (No Discount) | 3,507 | 34,707,770.54 | 4,279,510.18 | 12.33% |
| 1% - 10% | 1,657 | 14,586,271.89 | 216,731.11 | 1.49% |
| 11% - 20% | 3,331 | 25,796,180.83 | -1,435,383.70 | -5.56% |
| 21% - 30% | 336 | 2,126,910.07 | -425,614.86 | -20.01% |
| > 30% | 148 | 488,867.89 | -245,943.74 | -50.31% |

- Discounts above **10%** turn unit economics sharply negative (`-INR 2,106,942.30` combined loss across `3,815` lines).
- By category, **Technology** (`INR 49.19M` sales, `INR 1.79M` profit) and **Office Supplies** (`INR 10.91M` sales, `INR 0.78M` profit) drive all profits, whereas **Furniture** (`INR 17.61M` sales, `-INR 0.18M` net loss) drags margins due to `Bookcases` (`-INR 250,138.06`) and `Tables` (`-INR 189,190.87`).

---

## 6. Data Limitations

1. No external market-size or population denominator: The dataset only tracks internal orders across 45 cities in 22 states (leaving 14 Indian states/UTs unrepresented) and lacks state population, office-worker density, store counts, or marketing spend. Low customer counts may reflect either untapped market potential or a smaller addressable base.
2. Synthetic dataset patterns: State-level YoY growth rates fall on exact integer percentages (e.g., +42.0%, +38.0%, +36.0%, -4.0%), and zero customers span multiple cities or states, so results demonstrate analytical methodology rather than real-world consumer behavior.
3. Line-item granularity & missing cost drivers: `order_id` repeats across multi-item orders (8,979 lines across 5,401 orders), and there are no shipping cost, return/refund, or promotional campaign flags to separate organic demand from discount-driven purchasing.
