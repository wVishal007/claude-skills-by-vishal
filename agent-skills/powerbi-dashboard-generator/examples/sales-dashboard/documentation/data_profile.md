# Data profile: sales.csv

603 rows, 9 columns, 3 duplicate rows. Encoding utf-8-sig, delimiter ','. Detected domain: **sales**.

| Column | Type | Role | Missing | Unique | Min | Max | IQR outliers |
|---|---|---|---|---|---|---|---|
| Order ID | text | identifier | 0 | 600 |  |  |  |
| Order Date | date | date | 0 | 400 | 2024-01-01 | 2025-11-29 |  |
| Product ID | text | identifier | 0 | 12 |  |  |  |
| Product Name | text | category | 0 | 12 |  |  |  |
| Category | text | category | 0 | 3 |  |  |  |
| Country | text | category | 0 | 4 |  |  |  |
| Quantity | int | measure | 0 | 9 | 1.0 | 9.0 | 0 |
| Revenue | float | measure | 0 | 599 | 51.16 | 898.39 | 0 |
| Profit | float | measure | 0 | 595 | -73.93 | 353.91 | 5 |
