# Seller Financial Insights - E-Commerce & Financial Analytics

An end-to-end analytics project built using the **Brazilian E-Commerce Public Dataset by Olist**. The goal is to evaluate seller performance, revenue concentration, business activity, and payment behavior to identify target segments for fintech products such as **working capital financing** and **receivables anticipation** (*adelanto de cobros*).

---

## Business Objective

Marketplace growth does not mean all sellers perform equally. While a small group drives the majority of total volume, others operate with lower tickets or irregular activity. From a financial and commercial perspective, this project answers three core questions:

1. **Growth & Performance:** How have GMV, order volume, and active sellers evolved over time?
2. **Seller Concentration & Activity:** What share of platform GMV comes from top sellers, and how consistently do they generate sales?
3. **Payment Behavior & Financial Opportunities:** Which payment methods dominate transaction volume, and what does that imply for embedded financial services?

---

## Key Findings

| Metric / Dimension | Result | Business & Fintech Implication |
| :--- | :--- | :--- |
| **Revenue Concentration (Pareto)** | **17.95%** of sellers (533) generate **80%** of total GMV (top 20% = **82.29%**) | High-value core segment ideal for tailored credit lines and retention programs. |
| **GMV Skewness** | Average GMV: **R$4,451** vs. Median GMV: **R$846** | Strong long-tail distribution; automated scoring is required to filter viable borrowers. |
| **Seller Activity** | **5.41 active months** on average | Combining tenure/recurrence with GMV separates seasonal spikes from creditworthy merchants. |
| **Payment Behavior** | **78.46%** Credit Card · **17.96%** Boleto | High credit card share creates a clear addressable market for receivables anticipation (*adelanto de cobros*). |

> **Analytical Note:** These metrics identify high-potential seller segments for financial products; however, because the dataset lacks seller bank balances, operating costs, and net cash flows, actual financing eligibility cannot be measured directly.

---

## Product Proposal & Competitive Benchmark

### 1. Competitive Context
In Latin America, digital accounts and fintech ecosystems (such as Ualá Bis, Naranja X, and traditional banks) compete for merchant liquidity through instant settlement, remunerated balances, and working capital lines. To reduce cash-out to external bank accounts, seller account products need to solve both **settlement lag** and **idle balance yield**.

### 2. Data-Driven Product Initiatives
* **Automated Receivables Anticipation (*Adelanto de Cobros*):** With credit cards representing **78.46%** of total payment volume, merchants face deferred cash inflows. Targeting the top **17.95% of sellers (who drive 80% of GMV)** with one-click receivables anticipation addresses working capital friction for high-volume accounts.
* **Remunerated Seller Account (*Cuenta Remunerada*):** Sellers average **5.41 active months**, with a wide gap between median GMV (**R$846**) and average GMV (**R$4,451**). Offering automatic daily yield with instant liquidity on idle balances incentivizes recurring mid-tier merchants to keep funds inside the platform ecosystem.

### 3. Target Success Metrics (KPIs)
* **Product Adoption Rate:** Percentage of eligible active sellers opting into receivables anticipation or remunerated balances within 30 days.
* **Retained TPV:** Share of seller payouts remaining inside the platform account versus transferred out to external banks.
* **90-Day Seller Retention Lift:** Cohort retention comparison between product adopters and non-adopters.

---

## Dashboard

The interactive Power BI report is structured into three analytical views:

### 1. Commercial Overview
Platform-wide KPIs tracking total GMV, order volume, active sellers, and monthly growth trends.

![Commercial Overview](assets/commercial_overview.png)

### 2. Seller Analysis
Deep dive into GMV segmentation, recurrence metrics, revenue distribution, and the cumulative Pareto curve.

![Seller Analysis](assets/seller_analysis.png)

### 3. Payment Analysis
Breakdown of payment methods by share of total payment value and average ticket size.

![Payment Analysis](assets/payment_analysis.png)

## Interactive Dashboard (Tableau Public)

[![Seller Financial Insights - Tableau Public Dashboard](assets/tableau_dashboard.png)](https://public.tableau.com/app/profile/octavio.palacios/viz/SellerFinancialInsights/ExecutiveOverview)

- **Live Interactive Version:** [Open in Tableau Public](https://public.tableau.com/app/profile/octavio.palacios/viz/SellerFinancialInsights/ExecutiveOverview)
- **Key Insights:** **78.46%** of total payment volume is concentrated in credit cards, while **17.95%** of sellers drive **80% of total GMV** (with an average active seller tenure of **5.41 months**).
---

## Tech Stack & Data Workflow

- **Python (Pandas):** Data ingestion, cleaning, exploratory analysis, and CSV exports.
- **DuckDB & SQL:** Analytical queries, aggregations, window functions, cohort/recurrence tracking, and Pareto calculations.
- **Power BI:** Star-schema data modeling, DAX KPIs, and interactive dashboard design.

**Pipeline:** `Raw Olist CSVs` ➔ `Python & DuckDB` ➔ `SQL Transformations` ➔ `6 Processed Datasets` ➔ `Power BI Dashboard`

### Processed Datasets
- `monthly_performance.csv` - Time-series trends for GMV, orders, and active sellers.
- `seller_performance.csv` - Aggregated revenue, order count, and ticket metrics per seller.
- `seller_pareto.csv` - Cumulative GMV contribution and seller ranking.
- `seller_recurrence.csv` - Active months, activity span, and selling consistency.
- `seller_segmentation.csv` - Seller tiers grouped by volume and activity profile.
- `payment_analysis.csv` - Transaction volume and value distribution by payment type.

---

## Repository Structure

```text
seller-financial-insights/
│
├── assets/
│   ├── commercial_overview.png
│   ├── seller_analysis.png
│   └── payment_analysis.png
│
├── data/
│   ├── raw/
│   └── processed/
│       ├── seller_performance.csv
│       ├── monthly_performance.csv
│       ├── seller_pareto.csv
│       ├── seller_recurrence.csv
│       ├── seller_segmentation.csv
│       └── payment_analysis.csv
│
├── dashboard/
│   ├── seller_financial_insights.pbix
│   └── seller_financial_insights.pdf
│
├── analysis.py
└── README.md
```

---

## How to Explore

1. **Interactive Dashboard:** Download `dashboard/seller_financial_insights.pbix` and open it with Power BI Desktop.
2. **Static Report:** Open `dashboard/seller_financial_insights.pdf` for a quick visual walkthrough.
3. **Code & SQL Logic:** Inspect `analysis.py` to review the DuckDB queries, window functions, and data transformations.
