#!/usr/bin/env python3
"""CSV -> Power BI project + HTML preview + docs + ZIP."""
import argparse, json, os, shutil, sys
import ingest, clean, discover, model, report, preview, docs, validate, package

def run(csv_path, out, data_folder=None, config=None, title=None, dayfirst=None, encoding=None, delimiter=None, force=False):
    cfg = json.load(open(config, encoding="utf-8")) if config else {}
    if title:
        cfg["title"] = title
    df, meta = ingest.load(csv_path, encoding or cfg.get("encoding"), delimiter or cfg.get("delimiter"))
    if len(df.columns) > 300:
        raise ingest.CSVError("More than 300 columns: unsupported wide structure. Select or unpivot columns first.")
    data, cols, log, issues = clean.clean(df, dayfirst if dayfirst is not None else cfg.get("dayfirst"))
    prof = clean.profile(data, cols)
    for key, names in (("measures", cfg.get("measures", {})), ("date_column", [cfg["date_column"]] if "date_column" in cfg else [])):
        unknown = [n for n in names if n not in data.columns]
        if unknown:
            raise ingest.CSVError(f"Config '{key}' names missing columns {unknown}. Available: {list(data.columns)}")
    name = os.path.splitext(os.path.basename(csv_path))[0]
    plan = discover.plan(data, cols, cfg, name.replace("_", " ").replace("-", " ").title() + " Dashboard")
    root = os.path.join(out, "powerbi-dashboard")
    if os.path.exists(root):
        if not force:
            raise ingest.CSVError(f"{root} already exists. Use --force to replace it or choose another --out.")
        shutil.rmtree(root)
    for d in ("data", "scripts"):
        os.makedirs(os.path.join(root, d))
    shutil.copyfile(csv_path, os.path.join(root, "data", "original.csv"))
    data.to_csv(os.path.join(root, "data", "cleaned_data.csv"), index=False, encoding="utf-8",
                date_format="%Y-%m-%d", lineterminator="\r\n")
    folder = data_folder or os.path.abspath(os.path.join(root, "data"))
    queries, rels = model.build(plan, cols, root, folder)
    report.build(plan, root)
    preview.build(plan, data, cols, root)
    docs.build(root, plan, prof, meta, log, issues, queries, rels, folder, os.path.basename(csv_path))
    here = os.path.dirname(os.path.abspath(__file__))
    for f in os.listdir(here):
        if f in ("validate.py", "package.py"):
            shutil.copy(os.path.join(here, f), os.path.join(root, "scripts", f))
    result = validate.validate(root)
    with open(os.path.join(root, "documentation", "validation.json"), "w") as f:
        json.dump(result, f, indent=2)
    zip_path = package.make_zip(root, os.path.join(out, "powerbi-dashboard.zip"))
    return plan, prof, issues, result, root, zip_path

def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("csv")
    a.add_argument("--out", default="output")
    a.add_argument("--data-folder", help="Path of the data folder on the Power BI machine")
    a.add_argument("--config", help="JSON overrides: title, domain, date_column, dayfirst, measures{col: sum|average|none}")
    a.add_argument("--title")
    a.add_argument("--dayfirst", action=argparse.BooleanOptionalAction, default=None)
    a.add_argument("--encoding")
    a.add_argument("--delimiter")
    a.add_argument("--force", action="store_true")
    x = a.parse_args()
    try:
        plan, prof, issues, res, root, z = run(x.csv, x.out, x.data_folder, x.config, x.title, x.dayfirst,
                                               x.encoding, x.delimiter, x.force)
    except (ingest.CSVError, OSError, UnicodeError, LookupError, ValueError) as e:
        sys.exit(f"ERROR: {e}")
    print(json.dumps({"project": root, "zip": z, "domain": plan["domain"], "rows": prof["rows"],
                      "duplicates": prof["duplicate_rows"], "cards": plan["cards"],
                      "pages": [p["title"] for p in plan["pages"]], "assumptions": plan["notes"],
                      "needs_judgement": issues, "validation": res}, indent=2))
    sys.exit(0 if res["passed"] else 2)

if __name__ == "__main__":
    main()
