# Measures

## Average Salary
Average of Salary. Format `#,0.00`.

```dax
AVERAGE('Data'[Salary])
```

## Min Salary
Smallest Salary. Format `#,0.00`.

```dax
MIN('Data'[Salary])
```

## Max Salary
Largest Salary. Format `#,0.00`.

```dax
MAX('Data'[Salary])
```

## Average Age
Average of Age. Format `#,0.00`.

```dax
AVERAGE('Data'[Age])
```

## Min Age
Smallest Age. Format `#,0.00`.

```dax
MIN('Data'[Age])
```

## Max Age
Largest Age. Format `#,0.00`.

```dax
MAX('Data'[Age])
```

## Average Performance Rating
Average of Performance Rating. Format `#,0.00`.

```dax
AVERAGE('Data'[Performance Rating])
```

## Min Performance Rating
Smallest Performance Rating. Format `#,0.00`.

```dax
MIN('Data'[Performance Rating])
```

## Max Performance Rating
Largest Performance Rating. Format `#,0.00`.

```dax
MAX('Data'[Performance Rating])
```

## Records
Number of rows. Format `#,0`.

```dax
COUNTROWS('Data')
```

## Attrition Rate
Share of rows where Attrition = Yes. Format `0.0%`.

```dax
DIVIDE(
    CALCULATE(COUNTROWS('Data'), KEEPFILTERS('Data'[Attrition] = "Yes")) + 0,
    COUNTA('Data'[Attrition])
)
```
