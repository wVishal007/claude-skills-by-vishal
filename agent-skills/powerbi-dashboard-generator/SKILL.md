---
name: powerbi-dashboard-generator
description: Turn any CSV into a Power BI Project (.pbip with PBIR report and TMDL model), DAX measures, Power Query, a theme, an offline interactive HTML preview, documentation and a ZIP. Use whenever the user provides a CSV (or tabular export) and wants a Power BI dashboard, report, PBIP, DAX model or an interactive dashboard from it, even if they only say "make a dashboard from this".
---

# Power BI Dashboard Generator

The user only has to give a CSV. Run the pipeline, review its decisions, report honestly.

## Requirements
Python 3.11+, `pandas>=2.0`, `numpy` (required); `jsonschema`, `referencing` (schema validation; without them it is reported as SKIPPED).
`pip install -r <skill>/requirements.txt`. Power BI Desktop (Windows) is needed only to open the result.

## Workflow
1. Run (paths relative to this skill's folder):
   ```bash
   python scripts/run_pipeline.py <file.csv> --out <dir>
   ```
   The pipeline inspects, profiles, cleans (never removes records), classifies columns, detects dimensions, picks KPIs, writes TMDL/M/DAX, lays out PBIR pages, builds the preview, validates and zips.
   If Power BI runs on another machine than this one, add `--data-folder "C:\path\to\powerbi-dashboard\data"`.
2. Read the JSON summary. Check `assumptions` and `needs_judgement` against the column meanings.
3. If an inference is wrong, write an override file and rerun with `--config overrides.json --force`. See `references/decisions.md`.
4. Ask the user only if a wrong guess would change the headline numbers and the data cannot settle it (for example ambiguous day/month order, or whether a column should be summed or averaged). Otherwise proceed and state the assumption.
5. Deliver the folder and ZIP. State the KPIs, assumptions, warnings and the validation status.

`--force` deletes the existing `<dir>/powerbi-dashboard`. Do not use it if the user may have edited that project in Power BI; choose a new `--out` instead.

## Errors
| Message | Action |
|---|---|
| NUL bytes / binary file | Ask for a real CSV export |
| Records with more fields than header / malformed | Show the line numbers; fix quoting or `--delimiter`. Do not delete rows yourself |
| Garbled characters | `--encoding <codec>` |
| Config names missing columns | Use names from the error list |
| More than 300 columns | Ask which columns matter, or unpivot a copy |
| Exit code 2 | Validation failed: read `documentation/validation.json`, fix, rerun. Never hand over as successful |

## Output
`powerbi-dashboard/`: `dashboard.pbip`, `dashboard.Report/` (PBIR), `dashboard.SemanticModel/` (TMDL), `data/{original,cleaned_data}.csv`, `dax/`, `power-query/`, `preview/`, `theme/`, `documentation/`, `scripts/`, `README.md`; plus `powerbi-dashboard.zip`.

## Validation and honesty
Checks: JSON, Microsoft JSON schemas, report-to-model field references, TMDL/DAX lint, CSV vs Power Query columns, preview assets and JS syntax, ZIP integrity.
These are static. Never say the project opens or works in Power BI Desktop unless the user or you actually did it. If Desktop reports an error, fix the generator or project from the error text; see `references/formats.md`.

The ZIP and preview contain the data. Mention this if it looks personal or confidential.
