"""Standalone offline HTML preview from the same plan and cleaned data."""
import json, os, shutil

T = os.path.join(os.path.dirname(__file__), "..", "templates")
MAX_ROWS = 100_000

def build(plan, data, cols, root):
    assets = os.path.join(root, "preview", "assets")
    os.makedirs(assets, exist_ok=True)
    total = len(data)
    if total > MAX_ROWS:
        data = data.sample(MAX_ROWS, random_state=0).sort_index()
    types = {c["name"]: c["type"] for c in cols}
    arrays = {}
    for name in data.columns:
        s = data[name]
        if types[name] == "date":
            s = s.dt.strftime("%Y-%m-%d")
        arrays[name] = [None if v != v or v is None else v for v in s.astype(object).where(s.notna(), None)]
    for band, b in plan["bins"].items():
        arrays[band] = [None if v is None else (v // b["step"]) * b["step"] for v in arrays[b["col"]]]
    payload = {"plan": plan, "columns": list(data.columns), "rows": len(data), "data": arrays,
               "sampled": total if total > len(data) else 0}
    with open(os.path.join(assets, "data.js"), "w", encoding="utf-8") as f:
        f.write("window.DATA=" + json.dumps(payload, ensure_ascii=False, default=lambda o: o.item()) + ";\n")
    shutil.copy(os.path.join(T, "index.html"), os.path.join(root, "preview", "index.html"))
    for n in ("app.js", "style.css", "echarts.min.js", "echarts.LICENSE"):
        shutil.copy(os.path.join(T, n), os.path.join(assets, n))
