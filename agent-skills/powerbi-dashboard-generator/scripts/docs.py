"""Markdown documentation, .dax and .pq exports."""
import os
from dax import expression

def table(head, rows):
    esc = lambda v: str(v).replace("|", "\\|")
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
                     + ["| " + " | ".join(map(esc, r)) + " |" for r in rows])

def build(root, plan, prof, meta, log, issues, queries, rels, data_folder, source):
    def w(rel, text):
        p = os.path.join(root, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            f.write(text.rstrip() + "\n")
    w("dax/measures.dax", "\n\n".join(f"[{m['name']}] =\n{expression(m, plan)}" for m in plan["measures"]))
    w("power-query/transformations.pq", "\n\n".join(f"// ===== {n} =====\n{c}" for n, c in queries.items()))
    w("documentation/data_profile.md",
      f"# Data profile: {source}\n\n{prof['rows']} rows, {prof['columns']} columns, {prof['duplicate_rows']} duplicate rows. "
      f"Encoding {meta['encoding']}, delimiter {meta['delimiter']!r}. Detected domain: **{plan['domain']}**.\n\n"
      + table(["Column", "Type", "Role", "Missing", "Unique", "Min", "Max", "IQR outliers"],
              [[c["name"], c["type"], c["role"], c["missing"], c["unique"], c.get("min", ""), c.get("max", ""), c.get("outliers", "")]
               for c in prof["cols"]]))
    bullets = lambda x: "\n".join(f"- {i}" for i in x) or "- None"
    w("documentation/cleaning_report.md",
      f"# Cleaning report\n\n`data/original.csv` is an untouched copy. No records were removed; "
      f"{prof['duplicate_rows']} duplicate rows were kept and count toward totals. Outliers were flagged, not changed.\n\n"
      f"## Loading\n{bullets(meta['notes'])}\n\n## Changes\n{bullets(log)}\n\n## Needs your judgement\n{bullets(issues)}")
    w("documentation/measures_documentation.md", "# Measures\n\n" + "\n\n".join(
        f"## {m['name']}\n{m['desc']}. Format `{m['fmt']}`.\n\n```dax\n{expression(m, plan)}\n```" for m in plan["measures"]))
    pages = "\n".join(f"- **{p['title']}**: " + "; ".join(v["title"] for v in p["visuals"]) for p in plan["pages"])
    model = "\n".join(f"- `{a}[{b}]` → `{c}[{d}]` (many-to-one)" for a, b, c, d in rels) or "- Single table"
    w("documentation/dashboard_guide.md",
      f"# {plan['title']}\n\n## Pages\n{pages}\n\n## Model\n{model}\n\n## Assumptions\n{bullets(plan['notes'])}")
    w("README.md", f"""# {plan['title']}

## Open in Power BI Desktop (Windows)
1. Use a current Power BI Desktop. If it rejects the project, enable the PBIP, TMDL and PBIR options under Options > Preview features.
2. Open `dashboard.pbip`.
3. If this folder moved: Transform data > Edit parameters > **DataFolder** = the full path of `data/` (currently `{data_folder}`).
4. Click **Refresh**. The project ships without a data cache, so visuals are empty until then.

## Preview
Open `preview/index.html` in any browser. It works offline.

## Status
Validated statically only. Not opened or tested in Power BI Desktop. See `documentation/validation.json`.

## Preview vs Power BI
The preview shows maps as ranked bars and the decomposition tree as a drill-down bar chart, and limits long bar charts to the top 15.
""")
