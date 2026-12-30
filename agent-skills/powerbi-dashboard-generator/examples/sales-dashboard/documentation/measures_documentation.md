# Measures

## Total Revenue
Sum of Revenue. Format `#,0.00`.

```dax
SUM('Data'[Revenue])
```

## Min Revenue
Smallest Revenue. Format `#,0.00`.

```dax
MIN('Data'[Revenue])
```

## Max Revenue
Largest Revenue. Format `#,0.00`.

```dax
MAX('Data'[Revenue])
```

## Total Profit
Sum of Profit. Format `#,0.00`.

```dax
SUM('Data'[Profit])
```

## Min Profit
Smallest Profit. Format `#,0.00`.

```dax
MIN('Data'[Profit])
```

## Max Profit
Largest Profit. Format `#,0.00`.

```dax
MAX('Data'[Profit])
```

## Total Quantity
Sum of Quantity. Format `#,0`.

```dax
SUM('Data'[Quantity])
```

## Min Quantity
Smallest Quantity. Format `#,0`.

```dax
MIN('Data'[Quantity])
```

## Max Quantity
Largest Quantity. Format `#,0`.

```dax
MAX('Data'[Quantity])
```

## Records
Number of rows. Format `#,0`.

```dax
COUNTROWS('Data')
```

## Profit Margin %
Profit / revenue. Format `0.0%`.

```dax
DIVIDE(SUM('Data'[Profit]), SUM('Data'[Revenue]))
```

## Distinct Order ID
Unique values of Order ID. Format `#,0`.

```dax
DISTINCTCOUNTNOBLANK('Data'[Order ID])
```

## Total Revenue MoM %
Latest month in context vs the month before (latest may be partial). Format `+0.0%;-0.0%;0.0%`.

```dax
VAR LastD = CALCULATE(MAX('Data'[Order Date]))
VAR Cur = CALCULATE([Total Revenue], DATESBETWEEN('Date'[Date], EOMONTH(LastD, -1) + 1, EOMONTH(LastD, 0)))
VAR Prev = CALCULATE([Total Revenue], DATESBETWEEN('Date'[Date], EOMONTH(LastD, -2) + 1, EOMONTH(LastD, -1)))
RETURN
    IF(NOT ISBLANK(Prev), DIVIDE(Cur - Prev, ABS(Prev)))
```

## Total Revenue YoY %
Year to latest date vs the same period a year earlier. Format `+0.0%;-0.0%;0.0%`.

```dax
VAR LastD = CALCULATE(MAX('Data'[Order Date]))
VAR Cur = CALCULATE([Total Revenue], DATESBETWEEN('Date'[Date], DATE(YEAR(LastD), 1, 1), LastD))
VAR Prev = CALCULATE([Total Revenue], DATESBETWEEN('Date'[Date], DATE(YEAR(LastD) - 1, 1, 1), EDATE(LastD, -12)))
RETURN
    IF(NOT ISBLANK(Prev), DIVIDE(Cur - Prev, ABS(Prev)))
```

## Running Total Revenue
Cumulative from the first date. Format `#,0.00`.

```dax
CALCULATE([Total Revenue], DATESBETWEEN('Date'[Date], BLANK(), MAX('Date'[Date])))
```

## Total Revenue Share %
Share of the selected total. Format `0.0%`.

```dax
DIVIDE([Total Revenue], CALCULATE([Total Revenue], ALLSELECTED()))
```
