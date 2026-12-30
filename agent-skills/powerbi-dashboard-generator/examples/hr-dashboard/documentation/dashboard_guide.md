# Hr Dashboard

## Pages
- **Overview**: Records by month; Average Salary by Gender; Average Salary by Attrition
- **Breakdown**: KPIs by Gender
- **Distribution**: Distribution of Age; Distribution of Salary; Average Salary vs Average Age by Department
- **Details**: Explore Average Salary; Record details

## Model
- `Data[Hire Date]` → `Date[Date]` (many-to-one)

## Assumptions
- `Salary` aggregated by **average** (inferred from its name).
- `Age` aggregated by **average** (inferred from its name).
- `Performance Rating` aggregated by **average** (inferred from its name).
- `Hire Date` describes each record, so the trend shows record counts and growth KPIs are omitted.
