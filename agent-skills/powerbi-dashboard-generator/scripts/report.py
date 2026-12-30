"""PBIR report definition + theme."""
import json, os, hashlib
from model import table_of

S = "https://developer.microsoft.com/json-schemas/fabric/"
R = S + "item/report/definition/"
THEME = "PbiDashTheme.json"

def dump(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)

def lit(v):
    return {"expr": {"Literal": {"Value": v}}}

def text_lit(v):
    return lit("'" + v.replace("'", "''") + "'")

def theme(plan):
    solid = lambda c: {"solid": {"color": c}}
    return {"name": "PbiDashTheme", "dataColors": plan["palette"], "background": "#FFFFFF", "foreground": "#1F2937",
            "tableAccent": plan["palette"][0],
            "textClasses": {"title": {"fontFace": "Segoe UI Semibold", "fontSize": 12, "color": "#1F2937"},
                            "label": {"fontFace": "Segoe UI", "fontSize": 9, "color": "#4B5563"},
                            "callout": {"fontFace": "Segoe UI Semibold", "fontSize": 24, "color": plan["palette"][0]}},
            "visualStyles": {"*": {"*": {"background": [{"show": True, "color": solid("#FFFFFF"), "transparency": 0}],
                                         "border": [{"show": True, "color": solid("#E5E7EB"), "radius": 8}]}},
                             "page": {"*": {"background": [{"color": solid("#F3F4F6"), "transparency": 0}]}}}}

def col_field(entity, prop):
    return {"Column": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}}

def projection(field, entity, prop):
    return {"field": field, "queryRef": f"{entity}.{prop}", "nativeQueryRef": prop}

class Fields:
    def __init__(self, plan):
        self.plan = plan
        self.measures = {m["name"] for m in plan["measures"]}
    def __call__(self, name):
        if name == "@month":
            return projection(col_field("Date", "Month Start"), "Date", "Month Start")
        if name in self.measures:
            f = {"Measure": {"Expression": {"SourceRef": {"Entity": "Data"}}, "Property": name}}
            return projection(f, "Data", name)
        t = table_of(self.plan, name)
        return projection(col_field(t, name), t, name)

def roles(v, F):
    t = v["type"]
    P = lambda *names: {"projections": [F(n) for n in names]}
    if t in ("line", "bar", "donut", "waterfall", "histogram"):
        kind = {"line": "lineChart", "bar": "clusteredBarChart", "donut": "donutChart",
                "waterfall": "waterfallChart", "histogram": "clusteredColumnChart"}[t]
        return kind, {"Category": P(v["x"]), "Y": P(v["y"])}
    if t == "stacked":
        return "columnChart", {"Category": P(v["x"]), "Series": P(v["series"]), "Y": P(v["y"])}
    if t == "treemap":
        return "treemap", {"Group": P(v["x"]), "Values": P(v["y"])}
    if t == "map":
        return "map", {"Category": P(v["x"]), "Size": P(v["y"])}
    if t == "scatter":
        return "scatterChart", {"Category": P(v["detail"]), "X": P(v["x"]), "Y": P(v["y"])}
    if t == "matrix":
        return "pivotTable", {"Rows": P(v["x"]), "Values": P(*v["values"])}
    if t == "table":
        return "tableEx", {"Values": P(*v["columns"])}
    if t == "decomposition":
        return "decompositionTreeVisual", {"Analyze": P(v["y"]), "ExplainBy": P(*v["by"])}
    if t == "card":
        return "card", {"Values": P(v["y"])}
    return "slicer", {"Values": P(v["x"])}

def layout(n, top):
    W, H, g = 1248, 704 - top, 12
    half_w, half_h = (W - g) / 2, (H - g) / 2
    if n == 1:
        return [(16, top, W, H)]
    if n == 2:
        return [(16, top, half_w, H), (28 + half_w, top, half_w, H)]
    boxes = [(16, top, W, half_h)] if n == 3 else [(16, top, half_w, half_h), (28 + half_w, top, half_w, half_h)]
    return boxes + [(16, top + half_h + g, half_w, half_h), (28 + half_w, top + half_h + g, half_w, half_h)]

def build(plan, root):
    base = os.path.join(root, "dashboard.Report")
    d = os.path.join(base, "definition")
    F = Fields(plan)
    dump(os.path.join(root, "dashboard.pbip"), {"$schema": S + "pbip/pbipProperties/1.0.0/schema.json", "version": "1.0",
         "artifacts": [{"report": {"path": "dashboard.Report"}}], "settings": {"enableAutoRecovery": True}})
    dump(os.path.join(base, "definition.pbir"), {"$schema": S + "item/report/definitionProperties/2.0.0/schema.json",
         "version": "4.0", "datasetReference": {"byPath": {"path": "../dashboard.SemanticModel"}}})
    dump(os.path.join(d, "version.json"), {"$schema": R + "versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
    at = {"visual": "2.4.0", "report": "3.0.0", "page": "2.0.0"}
    dump(os.path.join(d, "report.json"), {"$schema": R + "report/3.0.0/schema.json",
         "themeCollection": {"baseTheme": {"name": "CY24SU06", "reportVersionAtImport": at, "type": "SharedResources"},
                             "customTheme": {"name": THEME, "reportVersionAtImport": at, "type": "RegisteredResources"}},
         "resourcePackages": [{"name": "RegisteredResources", "type": "RegisteredResources",
                               "items": [{"name": THEME, "path": THEME, "type": "CustomTheme"}]}]})
    dump(os.path.join(base, "StaticResources", "RegisteredResources", THEME), theme(plan))
    dump(os.path.join(root, "theme", "theme.json"), theme(plan))
    order = []
    for i, page in enumerate(plan["pages"]):
        pid = f"page{i+1:02d}" + hashlib.md5(page["title"].encode()).hexdigest()[:14]
        order.append(pid)
        pdir = os.path.join(d, "pages", pid)
        dump(os.path.join(pdir, "page.json"), {"$schema": R + "page/2.0.0/schema.json", "name": pid,
             "displayName": page["title"], "displayOption": "FitToPage", "height": 720, "width": 1280})
        items = [({"type": "title", "title": f"{plan['title']} | {page['title']}"}, (16, 8, 1248, 40))]
        slicers = ([("Date", True)] if plan["date"] else []) + [(s, False) for s in plan["slicers"]]
        top = 56
        for j, (name, is_date) in enumerate(slicers[:4]):
            items.append(({"type": "slicer", "title": name, "x": name, "date": is_date}, (16 + j * 315, top, 303, 72)))
        top += 84 if slicers else 0
        if i == 0:
            n = len(plan["cards"])
            w = (1248 - 12 * (n - 1)) / n
            for j, c in enumerate(plan["cards"]):
                items.append(({"type": "card", "title": c, "y": c}, (16 + j * (w + 12), top, w, 96)))
            top += 108
        items += list(zip(page["visuals"], layout(len(page["visuals"]), top)))
        for j, (v, (x, y, w, h)) in enumerate(items):
            vid = hashlib.md5(f"{pid}-{j}".encode()).hexdigest()[:20]
            if v["type"] == "title":
                visual = {"visualType": "textbox", "objects": {"general": [{"properties": {"paragraphs": [
                    {"textRuns": [{"value": v["title"], "textStyle": {"fontSize": "16pt", "fontWeight": "bold"}}]}]}}]}}
            else:
                if v["type"] == "slicer" and v.get("date"):
                    kind, state = "slicer", {"Values": {"projections": [projection(col_field("Date", "Date"), "Date", "Date")]}}
                else:
                    kind, state = roles(v, F)
                visual = {"visualType": kind, "query": {"queryState": state}, "drillFilterOtherVisuals": True,
                          "visualContainerObjects": {"title": [{"properties": {"show": lit("true"), "text": text_lit(v["title"])}}]}}
                if kind == "slicer":
                    visual["objects"] = {"data": [{"properties": {"mode": text_lit("Between" if v.get("date") else "Dropdown")}}]}
                if v["type"] == "card":
                    visual["visualContainerObjects"]["title"][0]["properties"]["show"] = lit("true")
                    visual["objects"] = {"categoryLabels": [{"properties": {"show": lit("false")}}]}
                if v["type"] in ("bar", "donut", "treemap", "line", "waterfall", "histogram"):
                    key, direction = (v["x"], "Ascending") if v["type"] in ("line", "histogram") else (v["y"], "Descending")
                    visual["query"]["sortDefinition"] = {"sort": [{"field": F(key)["field"], "direction": direction}]}
            dump(os.path.join(pdir, "visuals", vid, "visual.json"), {"$schema": R + "visualContainer/2.4.0/schema.json",
                 "name": vid, "position": {"x": x, "y": y, "z": j * 100, "width": w, "height": h, "tabOrder": j * 100},
                 "visual": visual})
    dump(os.path.join(d, "pages", "pages.json"), {"$schema": R + "pagesMetadata/1.0.0/schema.json",
         "pageOrder": order, "activePageName": order[0]})
