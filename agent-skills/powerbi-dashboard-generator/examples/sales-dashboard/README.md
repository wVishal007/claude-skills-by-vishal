# Sales Dashboard

## Open in Power BI Desktop (Windows)
1. Use a current Power BI Desktop. If it rejects the project, enable the PBIP, TMDL and PBIR options under Options > Preview features.
2. Open `dashboard.pbip`.
3. If this folder moved: Transform data > Edit parameters > **DataFolder** = the full path of `data/` (currently `C:\PowerBI\sales\powerbi-dashboard\data`).
4. Click **Refresh**. The project ships without a data cache, so visuals are empty until then.

## Preview
Open `preview/index.html` in any browser. It works offline.

## Status
Validated statically only. Not opened or tested in Power BI Desktop. See `documentation/validation.json`.

## Preview vs Power BI
The preview shows maps as ranked bars and the decomposition tree as a drill-down bar chart, and limits long bar charts to the top 15.
