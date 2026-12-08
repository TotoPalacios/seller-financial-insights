\# Seller Financial Insights - E-Commerce \& Financial Analytics



An end-to-end analytics project built using the \*\*Brazilian E-Commerce Public Dataset by Olist\*\*. The goal is to understand seller performance, revenue concentration, business activity and payment behavior, and explore how these insights could help identify potential opportunities for financial products such as working capital financing and receivables anticipation (\*adelanto de cobros\*).



\## Business Objective



Marketplace growth doesn't necessarily mean that all sellers are performing equally. Some generate a large share of total sales, while others have lower volumes or less consistent activity.



From a financial and business perspective, this project focuses on three main questions:



1\. \*\*Growth \& Performance:\*\* How have GMV, order volume and the number of active sellers evolved over time?

2\. \*\*Seller Concentration \& Activity:\*\* How much of the platform's GMV comes from its top sellers? How consistently do sellers generate sales?

3\. \*\*Payment Behavior \& Financial Opportunities:\*\* Which payment methods account for the largest share of payment volume, and what could this tell us about potential financial services for sellers?



\## Tech Stack \& Data Workflow



\- \*\*Python (Pandas):\*\* Data handling, exploratory analysis and exporting results.

\- \*\*DuckDB \& SQL:\*\* Data querying, aggregations, window functions, seller recurrence and Pareto analysis.

\- \*\*Power BI:\*\* Data modeling, KPI tracking and interactive dashboard development.



The workflow is pretty straightforward:



Raw Olist CSVs

&#x20;     ↓

Python \& DuckDB

&#x20;     ↓

SQL Analysis and Transformations

&#x20;     ↓

6 Processed CSV Files

&#x20;     ↓

Power BI Dashboard



The analysis is organized into six datasets:



\- `seller\_performance`

\- `monthly\_performance`

\- `seller\_pareto`

\- `seller\_recurrence`

\- `seller\_segmentation`

\- `payment\_analysis`



\## Key Findings



\- \*\*Revenue concentration:\*\* The top 20% of sellers account for approximately \*\*82.29% of total GMV\*\*. Even more notably, just 533 sellers (17.95% of the seller base) are enough to reach 80% of total GMV.



\- \*\*Differences in seller performance:\*\* The average seller generates significantly more GMV than the median seller. Median GMV is approximately \*\*R$846\*\*, compared to an average of \*\*R$4,451\*\*. This highlights how strongly sales are concentrated among a smaller group of sellers.



\- \*\*Seller activity:\*\* Sellers record an average of \*\*5.41 active months\*\*. Looking at activity alongside GMV helps distinguish high-volume sellers from those with lower or less consistent sales.



\- \*\*Payment behavior:\*\* Credit cards represent \*\*78.46% of total payment value\*\*, followed by boleto at \*\*17.96%\*\*. This provides a better understanding of how customers pay on the platform, although it does not directly show how or when sellers receive their money.



These findings can help identify seller profiles worth exploring for financial products. However, the dataset does not include seller bank balances, operating costs or actual cash flow, so financing needs cannot be measured directly.



\## Dashboard



The Power BI dashboard is organized into three sections.



\### 1. Commercial Overview



A general view of platform performance, including total GMV, order volume, active sellers and monthly sales trends.



\### 2. Seller Analysis



A closer look at seller performance, including GMV segmentation, activity metrics, revenue distribution and the cumulative Pareto curve.



\### 3. Payment Analysis



An overview of payment methods, their share of total payment value and average payment amounts.



\## Repository Structure



seller-financial-insights/

│

├── assets/

│   ├── commercial\_overview.png

│   ├── seller\_analysis.png

│   └── payment\_analysis.png

│

├── data/

│   ├── raw/

│   └── processed/

│       ├── seller\_performance.csv

│       ├── monthly\_performance.csv

│       ├── seller\_pareto.csv

│       ├── seller\_recurrence.csv

│       ├── seller\_segmentation.csv

│       └── payment\_analysis.csv

│

├── dashboard/

│   ├── seller\_financial\_insights.pbix

│   └── seller\_financial\_insights.pdf

│

├── analysis.py

└── README.md





\## How to Explore



1\. \*\*Power BI Dashboard:\*\* Download `seller\_financial\_insights.pbix` from the `dashboard/` folder and open it using Power BI Desktop.

2\. \*\*PDF Report:\*\* Open `seller\_financial\_insights.pdf` for a static version of the dashboard.

3\. \*\*Analysis:\*\* Explore `analysis.py` to review the SQL queries, calculations and data processing workflow.

