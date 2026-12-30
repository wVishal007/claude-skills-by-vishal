# Format notes

Official documentation:
- https://learn.microsoft.com/power-bi/developer/projects/projects-report
- https://learn.microsoft.com/power-bi/developer/projects/projects-dataset
- https://github.com/microsoft/json-schemas (vendored subset in `schemas/`)

Versions emitted: PBIP 1.0; definition.pbir 4.0; PBIR version.json 2.0.0; report 3.0.0; page 2.0.0; visualContainer 2.4.0; definition.pbism 4.2; TMDL compatibility level 1600.

## Untested assumptions (check these first if Desktop rejects the project)
- `version.json` content "2.0.0" and base theme `CY24SU06` referenced by name, with no copy of the base theme file.
- The JSON schemas do not check visual data-role names (`Category`, `Y`, `Values`, `ExplainBy`...) or formatting object properties. A wrong one shows as an empty or default-styled visual.
- `decompositionTreeVisual` roles are the least certain.
- The `map` visual needs map visuals enabled in Desktop/tenant settings and sends location names to Bing.

The reliable way to fix one: build that visual by hand in Desktop, save as PBIP, compare its `visual.json`, and update `scripts/report.py`.
