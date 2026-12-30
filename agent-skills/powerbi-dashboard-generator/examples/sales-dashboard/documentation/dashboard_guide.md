# Sales Dashboard

## Pages
- **Overview**: Total Revenue by month; Total Revenue by Category; Total Revenue by Country
- **Breakdown**: Total Revenue by Country and Category; Total Revenue by Product Name; KPIs by Category
- **Distribution**: Distribution of Revenue; Total Revenue vs Total Quantity by Country
- **Details**: Explore Total Revenue; Record details

## Model
- `Data[Product ID]` → `Dim Product[Product ID]` (many-to-one)
- `Data[Order Date]` → `Date[Date]` (many-to-one)

## Assumptions
- `Revenue` aggregated by **sum** (inferred from its name).
- `Profit` aggregated by **sum** (inferred from its name).
- `Quantity` aggregated by **sum** (inferred from its name).
