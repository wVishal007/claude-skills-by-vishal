"""Static validation. This does NOT open anything in Power BI Desktop."""
import csv, glob, json, os, re, shutil, subprocess, sys, zipfile

SCHEMAS = os.path.join(os.path.dirname(__file__), "..", "references", "schemas")
PREFIX = "https://developer.microsoft.com/json-schemas/"

def read(path):
    with open(path, encoding="utf-8-sig") as f:
        return f.read()

def schema_check(root, errors):
    try:
        from jsonschema import Draft7Validator
        from referencing import Registry, Resource
        from referencing.jsonschema import DRAFT7
    except ImportError:
        return "SKIPPED (pip install jsonschema referencing)"
    if not os.path.isdir(SCHEMAS):
        return "SKIPPED (schemas live in the skill folder; run the skill's validate.py)"
    def retrieve(uri):
        return Resource.from_contents(json.loads(read(os.path.join(SCHEMAS, uri.split(PREFIX)[1].split("#")[0]))),
                                      default_specification=DRAFT7)
    reg, n = Registry(retrieve=retrieve), 0
    for path in glob.glob(os.path.join(root, "**", "*.pbi*"), recursive=True) + \
                glob.glob(os.path.join(root, "dashboard.Report", "definition", "**", "*.json"), recursive=True):
        if not os.path.isfile(path):
            continue
        doc = json.loads(read(path))
        try:
            v = Draft7Validator({"$ref": doc["$schema"]}, registry=reg)
            for e in list(v.iter_errors(doc))[:3]:
                errors.append(f"schema {os.path.relpath(path, root)}: {e.json_path} {e.message[:200]}")
            n += 1
        except Exception as e:
            errors.append(f"schema {os.path.relpath(path, root)}: could not validate ({type(e).__name__}: {e})")
    return f"{n} files checked against vendored Microsoft schemas"

def unq(n):
    return n[1:-1].replace("''", "'") if n.startswith("'") else n

NAME = r"('(?:[^']|'')+'|[^\s=.]+)"

def parse_model(root):
    tables = {}
    for path in glob.glob(os.path.join(root, "dashboard.SemanticModel", "definition", "tables", "*.tmdl")):
        text = read(path)
        t = unq(re.search(rf"^table {NAME}", text, re.M).group(1))
        tables[t] = {"columns": [unq(x) for x in re.findall(rf"^\tcolumn {NAME}", text, re.M)],
                     "measures": {unq(m.group(1)): m.group(2) for m in re.finditer(
                         rf"^\tmeasure {NAME} =(.*?)^\t\tformatString", text, re.M | re.S)}, "text": text}
    return tables

def model_check(root, errors):
    tables = parse_model(root)
    base = os.path.join(root, "dashboard.SemanticModel", "definition")
    refs = [unq(x) for x in re.findall(rf"^ref table {NAME}", read(os.path.join(base, "model.tmdl")), re.M)]
    if sorted(refs) != sorted(tables):
        errors.append(f"model.tmdl refs {refs} differ from table files {list(tables)}")
    cols = {(t, c) for t, v in tables.items() for c in v["columns"]}
    measures = [m for v in tables.values() for m in v["measures"]]
    low = [m.casefold() for m in measures]
    if len(low) != len(set(low)) or set(low) & {c.casefold() for _, c in cols}:
        errors.append("Duplicate measure name, or measure name equals a column name.")
    for t, v in tables.items():
        if any(line.startswith(" ") for line in v["text"].split("\n") if line.strip() and "\t" not in line):
            errors.append(f"{t}: TMDL line indented with spaces")
        for name, expr in v["measures"].items():
            bare = re.sub(r'"(?:[^"]|"")*"|\[[^\]]*\]|\'(?:[^\']|\'\')*\'', "", expr)
            if bare.count("(") != bare.count(")"):
                errors.append(f"DAX [{name}]: unbalanced parentheses")
            for tq, tb, col in re.findall(r"(?:'((?:[^']|'')+)'|(\b[A-Za-z]\w*))?\[([^\]]+)\]", re.sub(r'"(?:[^"]|"")*"', '""', expr)):
                table = tq.replace("''", "'") or tb
                if (table and (table, col) not in cols) or (not table and col not in measures):
                    errors.append(f"DAX [{name}]: unresolved reference {table}[{col}]")
    rel = os.path.join(base, "relationships.tmdl")
    if os.path.exists(rel):
        for _, t, c in re.findall(rf"(from|to)Column: {NAME}\.{NAME}", read(rel)):
            if (unq(t), unq(c)) not in cols:
                errors.append(f"Relationship column missing: {t}.{c}")
    return tables, cols, set(measures)

def walk(o):
    if isinstance(o, dict):
        for k in ("Column", "Measure"):
            if k in o and "Property" in o[k]:
                yield k, o[k]["Expression"]["SourceRef"]["Entity"], o[k]["Property"]
        for v in o.values():
            yield from walk(v)
    elif isinstance(o, list):
        for v in o:
            yield from walk(v)

def validate(root):
    errors, warnings, results = [], [], {}
    for p in glob.glob(os.path.join(root, "**", "*.json"), recursive=True) + \
             glob.glob(os.path.join(root, "**", "*.pbi*"), recursive=True):
        if os.path.isfile(p):
            try:
                json.loads(read(p))
            except ValueError as e:
                errors.append(f"Invalid JSON {p}: {e}")
    if errors:
        return {"passed": False, "errors": errors, "warnings": warnings, "checks": results}
    results["json"] = "all parse"
    results["schemas"] = schema_check(root, errors)
    tables, cols, measures = model_check(root, errors)
    results["tmdl_dax"] = f"static lint: {len(tables)} tables, {len(measures)} measures (not a real TMDL/DAX parser)"
    pbip = json.loads(read(os.path.join(root, "dashboard.pbip")))
    rep = os.path.join(root, pbip["artifacts"][0]["report"]["path"])
    pbir = json.loads(read(os.path.join(rep, "definition.pbir")))
    if not os.path.isfile(os.path.join(rep, pbir["datasetReference"]["byPath"]["path"], "definition.pbism")):
        errors.append("definition.pbir does not point to a semantic model")
    n = 0
    for p in glob.glob(os.path.join(rep, "definition", "pages", "*", "visuals", "*", "visual.json")):
        for kind, t, prop in walk(json.loads(read(p))):
            n += 1
            ok = (t, prop) in cols if kind == "Column" else prop in measures
            if not ok:
                errors.append(f"Visual references missing {kind} {t}[{prop}]")
    results["report_references"] = f"{n} field references resolved"
    with open(os.path.join(root, "data", "cleaned_data.csv"), encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))
    if any(len(r) != len(rows[0]) for r in rows):
        errors.append("cleaned_data.csv has ragged rows")
    missing = set(re.findall(r'\{"((?:[^"]|"")+)", (?:type |Int64)', read(os.path.join(root, "dashboard.SemanticModel", "definition", "expressions.tmdl"))))
    if {m.replace('""', '"') for m in missing} != set(rows[0]):
        errors.append("Power Query typed columns differ from cleaned CSV header")
    results["data"] = f"{len(rows) - 1} cleaned records, {len(rows[0])} columns"
    folder = re.search(r'expression DataFolder = "((?:[^"]|"")*)"', read(os.path.join(root, "dashboard.SemanticModel", "definition", "expressions.tmdl"))).group(1)
    if not os.path.isfile(os.path.join(folder, "cleaned_data.csv")):
        warnings.append(f"DataFolder '{folder}' is not reachable from this machine; set the parameter in Power BI Desktop.")
    html = read(os.path.join(root, "preview", "index.html"))
    for ref in re.findall(r'(?:src|href)="([^"]+)"', html):
        if ref.startswith("http") or not os.path.isfile(os.path.join(root, "preview", ref)):
            errors.append(f"HTML asset missing or remote: {ref}")
    if shutil.which("node"):
        for f in ("app.js", "data.js"):
            r = subprocess.run(["node", "--check", os.path.join(root, "preview", "assets", f)], capture_output=True, text=True)
            if r.returncode:
                errors.append(f"JS syntax error in {f}: {r.stderr[:200]}")
        results["html"] = "assets present, JS syntax OK (no browser test)"
    else:
        results["html"] = "assets present (node not found; JS not checked)"
    results["power_bi_desktop"] = "NOT TESTED"
    return {"passed": not errors, "errors": errors, "warnings": warnings, "checks": results}

def check_zip(path):
    with zipfile.ZipFile(path) as z:
        return z.testzip() is None

if __name__ == "__main__":
    r = validate(sys.argv[1])
    print(json.dumps(r, indent=2))
    sys.exit(0 if r["passed"] else 1)
