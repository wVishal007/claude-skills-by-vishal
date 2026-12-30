# Inference rules and overrides

| Topic | Rule |
|---|---|
| Missing | blank, NA, N/A, null, none, nan, -, --, ?, #N/A |
| Numbers | ≥95% parse; currency, grouping and % removed; leading-zero codes stay text |
| Dates | ≥90% parse, years 1900-2200; time of day removed; ambiguous order defaults to month-first and is flagged |
| Identifier | name ends in id/code/key/no/zip/phone/sku, a running sequence, or near-unique text |
| Average vs sum | names such as price, rate, age, score, salary, balance, discount, and percentages are averaged; other numbers summed |
| Dimensions | an ID/code/product/customer-like key that strictly determines category columns, with ≤50% as many values as rows |
| Time KPIs | need ≥2 months (MoM) or ≥13 (YoY); hire/birth/signup dates give count trends only |
| Ratios | profit margin, gross margin, CTR, cost per click, conversion rate, when the columns exist |
| Outliers | 1.5×IQR, reported only |

Domain detection (sales, finance, hr, marketing, healthcare, education, general) sets the palette.

## Override file
```json
{"title": "Q4 Review", "domain": "finance", "date_column": "Posting Date", "dayfirst": true,
 "measures": {"Balance": "average", "Amount": "sum", "Zone Number": "none"},
 "encoding": "cp1252", "delimiter": ";"}
```
All keys are optional. Custom KPIs, fixed targets and page layouts are not configurable; edit the project or `scripts/discover.py`.
