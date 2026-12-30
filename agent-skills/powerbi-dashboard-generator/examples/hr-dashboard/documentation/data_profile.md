# Data profile: hr.csv

400 rows, 8 columns, 0 duplicate rows. Encoding utf-8-sig, delimiter ','. Detected domain: **hr**.

| Column | Type | Role | Missing | Unique | Min | Max | IQR outliers |
|---|---|---|---|---|---|---|---|
| Employee ID | int | identifier | 0 | 400 |  |  |  |
| Hire Date | date | date | 0 | 362 | 2018-01-01 | 2024-10-25 |  |
| Department | text | category | 0 | 5 |  |  |  |
| Gender | text | category | 0 | 2 |  |  |  |
| Age | int | measure | 7 | 39 | 22.0 | 60.0 | 0 |
| Salary | int | measure | 0 | 131 | 40000.0 | 179000.0 | 0 |
| Performance Rating | int | measure | 0 | 5 | 1.0 | 5.0 | 0 |
| Attrition | bool | flag | 0 | 2 |  |  |  |
