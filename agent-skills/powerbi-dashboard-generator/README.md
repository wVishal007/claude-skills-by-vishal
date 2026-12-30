# powerbi-dashboard-generator

## Install in Claude Code
```bash
mkdir -p ~/.claude/skills
unzip powerbi-dashboard-generator.zip -d ~/.claude/skills/
pip install -r ~/.claude/skills/powerbi-dashboard-generator/requirements.txt
```
Windows PowerShell:
```powershell
Expand-Archive powerbi-dashboard-generator.zip -DestinationPath "$env:USERPROFILE\.claude\skills"
pip install -r "$env:USERPROFILE\.claude\skills\powerbi-dashboard-generator\requirements.txt"
```
Start a new Claude Code session and say: "Create a Power BI dashboard from sales.csv".

## Test
`python tests/test_pipeline.py` (optional browser checks: `pip install playwright && playwright install chromium`).

## Test results (Linux, Python 3.12, 30 Dec 2026)
35 of 35 passed: 3 sample datasets (sales, HR, category-only), preview KPIs against pandas with and without a slicer, MoM, rejected bad files, and edge cases including 150,000 rows. See `TEST_RESULTS.txt`.

## Known limitations
- **Never opened in Power BI Desktop.** Validation is static. The first real open is the true test.
- TMDL, DAX and M are generated from templates and linted, not compiled. DAX results were not executed; the preview's JavaScript mirrors them and is what was tested.
- Visual role names and formatting are not covered by Microsoft's JSON schema.
- One input CSV per project. Dimensions are derived only from strict one-to-many patterns.
- The data path is absolute; set the `DataFolder` parameter after moving the project. Refresh is required on first open.
- The whole CSV is held in memory (tested to 150k rows). The preview samples above 100k rows and says so.
- The preview shows maps as bars, the decomposition tree as a drill-down bar, and long bar charts as top 15.
- MoM compares the latest month in context, which may be incomplete.
- Identical rows can collapse in the Power BI detail table.
- English column names drive KPI and domain detection; numbers with decimal commas (1.234,56) are not parsed and stay text.
- Python was tested on 3.12, not 3.11 specifically.
