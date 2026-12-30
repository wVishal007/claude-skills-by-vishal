"""Domain recognition, KPI discovery, star-schema detection and dashboard planning."""
import re
from clean import words

DOMAINS = {
    "sales": "sales revenue order product customer quantity discount profit price store",
    "finance": "account transaction balance budget expense income asset liability actual forecast ledger amount",
    "hr": "employee salary department attrition hire tenure performance job manager leave",
    "marketing": "campaign impressions clicks spend conversions channel ctr leads roi ad",
    "healthcare": "patient diagnosis hospital treatment admission doctor bmi blood readmitted discharge",
    "education": "student grade score course attendance school teacher exam gpa enrollment",
}
PALETTES = {
    "sales": ["#2563EB", "#0D9488", "#F59E0B", "#8B5CF6", "#EF4444", "#64748B"],
    "finance": ["#1E3A8A", "#047857", "#B45309", "#475569", "#9F1239", "#0E7490"],
    "hr": ["#7C3AED", "#0891B2", "#DB2777", "#65A30D", "#EA580C", "#64748B"],
    "marketing": ["#C026D3", "#2563EB", "#EA580C", "#059669", "#E11D48", "#6366F1"],
    "healthcare": ["#0E7490", "#059669", "#3B82F6", "#D97706", "#BE123C", "#64748B"],
    "education": ["#4338CA", "#0F766E", "#D97706", "#BE185D", "#0284C7", "#64748B"],
    "general": ["#334155", "#2563EB", "#0D9488", "#D97706", "#9333EA", "#DC2626"],
}
NON_ADDITIVE = r"\b(price|rate|ratio|percent|pct|age|score|rating|grade|gpa|temperature|index|margin|average|avg|bmi|latitude|longitude|lat|lon|lng|tenure|experience|salary|balance|stock|inventory|level|pressure|height|weight|duration|days|attendance|discount)\b"
GEO = {"country": "Country", "state": "StateOrProvince", "province": "StateOrProvince", "city": "City",
       "county": "County", "continent": "Continent"}
PRIORITY = r"\b(revenue|sales|profit|amount|spend|cost|income|quantity|units|salary|conversions|clicks|impressions|score|charges|expense|budget|actual)\b"

def domain_of(cols):
    tokens = set()
    for c in cols:
        tokens |= set(words(c["name"]).split())
    score = {d: len(tokens & set(k.split())) for d, k in DOMAINS.items()}
    best = max(score, key=score.get)
    return best if score[best] >= 2 else "general"

def find_col(cols, pattern, roles=("measure",)):
    return next((c for c in cols if c["role"] in roles and re.search(pattern, words(c["name"]))), None)

def star(data, cols):
    """Split out a dimension when an ID/category key strictly determines other category columns."""
    dims, used = [], set()
    cats = [c for c in cols if c["role"] in ("category", "identifier")]
    n = len(data)
    for key in sorted(cats, key=lambda c: -c["unique"]):
        k = key["name"]
        if k in used or key["missing"] or not 1 < key["unique"] <= .5 * n or n < 20:
            continue
        if not re.search(r"\b(id|code|key|sku|product|customer|employee|student|patient|store|campaign)\b", words(k)):
            continue
        if key["type"] == "text" and data[k].str.casefold().nunique() != key["unique"]:
            continue
        g = data.groupby(k, sort=False)
        attrs = [c["name"] for c in cats if c["name"] != k and c["name"] not in used and c["role"] == "category"
                 and c["unique"] <= key["unique"] and g[c["name"]].nunique(dropna=False).max() == 1]
        if attrs:
            base = re.sub(r"(?i)[ _\-]*(id|code|key)$", "", k).strip() or k
            dims.append({"table": f"Dim {base}", "key": k, "attrs": attrs})
            used |= set(attrs) | {k}
    return dims

def measures(data, cols, cfg, dom):
    """Each KPI is one spec used by both DAX and the HTML preview."""
    out, notes = [], []
    names = {c["name"].casefold() for c in cols}
    def add(name, kind, fmt, desc, **kw):
        while name.casefold() in names:
            name += " KPI"
        names.add(name.casefold())
        out.append(dict(name=name, kind=kind, fmt=fmt, desc=desc, **kw))
        return name
    nums = [c for c in cols if c["role"] == "measure"]
    override = cfg.get("measures", {})
    order = re.findall(r"[a-z]+", PRIORITY[3:-3])
    nums.sort(key=lambda c: min([order.index(w) for w in words(c["name"]).split() if w in order] or [len(order)]))
    for c in nums:
        col, w = c["name"], words(c["name"])
        agg = override.get(col) or ("average" if re.search(NON_ADDITIVE, w) or c["percent"] else "sum")
        if agg == "none":
            continue
        if col not in override:
            notes.append(f"`{col}` aggregated by **{agg}** (inferred from its name).")
        ratio = c["percent"]
        fmt = "0.0%" if ratio else "#,0" if c["type"] == "int" and agg == "sum" else "#,0.00"
        label = ("Total " if agg == "sum" else "Average ") + col
        main = add(label, "sum" if agg == "sum" else "average", fmt, f"{agg.title()} of {col}", col=col, primary=True)
        add(f"Min {col}", "min", fmt, f"Smallest {col}", col=col)
        add(f"Max {col}", "max", fmt, f"Largest {col}", col=col)
        c["measure"] = main
    add("Records", "count", "#,0", "Number of rows")
    ident = next((c for c in cols if c["role"] == "identifier" and c["unique"] > 1), None)
    if ident and ident["unique"] < len(data):
        add(f"Distinct {ident['name']}", "distinct", "#,0", f"Unique values of {ident['name']}", col=ident["name"], primary=True)
    for c in cols:
        if c["role"] == "flag":
            vals = {str(x).lower(): str(x) for x in data[c["name"]].dropna().unique()}
            yes = next((vals[k] for k in ("yes", "true", "y", "1") if k in vals), None)
            if yes is not None:
                add(f"{c['name']} Rate", "flag", "0.0%", f"Share of rows where {c['name']} = {yes}",
                    col=c["name"], value=yes, primary=True)
    def ratio(name, a, b, fmt, desc, minus=False):
        x, y = find_col(cols, a), find_col(cols, b)
        if x and y and x is not y:
            add(name, "margin" if minus else "ratio", fmt, desc, a=x["name"], b=y["name"], primary=True)
    ratio("Profit Margin %", r"^(total )?profit$", r"^(total )?(revenue|sales|sales amount)$", "0.0%", "Profit / revenue")
    if not find_col(cols, r"\bprofit\b"):
        ratio("Gross Margin %", r"^(total )?(revenue|sales|sales amount)$", r"^(total )?cost$", "0.0%", "(Revenue - cost) / revenue", True)
    ratio("CTR %", r"^clicks$", r"^impressions$", "0.00%", "Clicks / impressions")
    ratio("Cost per Click", r"^(spend|cost|ad spend)$", r"^clicks$", "#,0.00", "Spend / clicks")
    ratio("Conversion Rate %", r"^conversions$", r"^clicks$", "0.00%", "Conversions / clicks")
    out.sort(key=lambda m: m["kind"] == "distinct")   # ratios ahead of ID counts on cards
    return out, notes

def plan(data, cols, cfg, title):
    dom = cfg.get("domain") or domain_of(cols)
    ms, notes = measures(data, cols, cfg, dom)
    dims = star(data, cols)
    dates = [c for c in cols if c["role"] == "date"]
    date = next((c for c in dates if c["name"] == cfg.get("date_column")), None) or \
           (max(dates, key=lambda c: (-c["missing"], c["unique"])) if dates else None)
    if len(dates) > 1:
        notes.append(f"Several date columns; `{date['name']}` drives time analysis (set date_column to change).")
    months = data[date["name"]].dropna().dt.to_period("M").nunique() if date else 0
    primary = [m for m in ms if m.get("primary")] or [m for m in ms if m["name"] == "Records"]
    main = primary[0]
    # A hire/birth/signup date describes the entity, not an event series: trend counts, not values.
    attribute_date = bool(date and re.search(r"\b(hire|hired|join|joined|birth|dob|signup|registration|admission|enrol\w*|created)\b", words(date["name"])))
    if attribute_date:
        notes.append(f"`{date['name']}` describes each record, so the trend shows record counts and growth KPIs are omitted.")
    time_ms = []
    if date and months >= 2 and not attribute_date:
        def t(name, kind, fmt, desc):
            time_ms.append(dict(name=name, kind=kind, fmt=fmt, desc=desc, base=main["name"]))
        t(f"{main['name']} MoM %", "mom", "+0.0%;-0.0%;0.0%", "Latest month in context vs the month before (latest may be partial)")
        if months >= 13:
            t(f"{main['name']} YoY %", "yoy", "+0.0%;-0.0%;0.0%", "Year to latest date vs the same period a year earlier")
        if main["kind"] in ("sum", "count"):
            t(f"Running {main['name']}", "running", main["fmt"], "Cumulative from the first date")
    if main["kind"] in ("sum", "count"):
        time_ms.append(dict(name=f"{main['name']} Share %", kind="share", fmt="0.0%", base=main["name"],
                            desc="Share of the selected total"))
    ms += time_ms
    cats = [c for c in cols if c["role"] in ("category", "flag") and c["unique"] > 1]
    geo = next((dict(col=c["name"], type=GEO[words(c["name"]).split()[-1]]) for c in cats
                if words(c["name"]).split()[-1:] and words(c["name"]).split()[-1] in GEO), None)
    cats.sort(key=lambda c: (not 2 <= c["unique"] <= 12, c["unique"]))
    nums = [c for c in cols if c["role"] == "measure"]
    additive = main["kind"] in ("sum", "count")
    nonneg = main["kind"] == "count" or (main["kind"] == "sum" and all(
        c.get("negative", 0) == 0 for c in nums if c["name"] == main.get("col")))
    cards = [m["name"] for m in primary[:4]]
    if "Records" not in cards and len(cards) < 4:
        cards.append("Records")
    cards += [m["name"] for m in time_ms if m["kind"] in ("mom", "yoy")][-1:]
    pages = []
    def page(title, visuals):
        if visuals:
            pages.append({"title": title, "visuals": visuals})
    V = lambda type_, title, **kw: dict(type=type_, title=title, **kw)
    m = main["name"]
    over = []
    if date and months >= 2:
        tm = "Records" if attribute_date else m
        over.append(V("line", f"{tm} by month", x="@month", y=tm))
    for c in cats[:2]:
        over.append(V("donut" if nonneg and 2 <= c["unique"] <= 5 and over else "bar",
                      f"{m} by {c['name']}", x=c["name"], y=m))
    if geo:
        over = over[:2] + [V("map", f"{m} by {geo['col']}", x=geo["col"], y=m, geo=geo["type"])]
    page("Overview", over[:3])
    br = []
    small = [c for c in cats if c["unique"] <= 6]
    if len(cats) >= 2 and small and additive:
        s = small[0]
        x = next(c for c in cats if c is not s)
        br.append(V("stacked", f"{m} by {x['name']} and {s['name']}", x=x["name"], series=s["name"], y=m))
    wide = next((c for c in cats if c["unique"] > 6), None)
    if wide and nonneg:
        br.append(V("treemap", f"{m} by {wide['name']}", x=wide["name"], y=m))
    wf = next((c for c in cats if 3 <= c["unique"] <= 10), None)
    if wf and main["kind"] == "sum" and not nonneg:
        br.append(V("waterfall", f"Contribution to {m} by {wf['name']}", x=wf["name"], y=m))
    if cats:
        br.append(V("matrix", f"KPIs by {cats[0]['name']}", x=cats[0]["name"],
                    values=[p["name"] for p in primary[:3]]))
    page("Breakdown", br[:4])
    dist = []
    for c in nums[:2]:
        if c["unique"] > 10:
            dist.append(V("histogram", f"Distribution of {c['name']}", col=c["name"], x=f"{c['name']} Band", y="Records"))
    avg = [c for c in nums if c.get("measure")]
    if len(avg) >= 2:
        detail = next((c for c in cats if c["unique"] >= 4), None) or (cats[0] if cats else None)
        if detail:
            dist.append(V("scatter", f"{avg[1]['measure']} vs {avg[0]['measure']} by {detail['name']}",
                          x=avg[0]["measure"], y=avg[1]["measure"], detail=detail["name"]))
    page("Distribution", dist[:3])
    det = []
    if len(cats) >= 3:
        det.append(V("decomposition", f"Explore {m}", y=m, by=[c["name"] for c in cats[:4]]))
    det.append(V("table", "Record details", columns=[c["name"] for c in cols if c["role"] != "empty"][:12]))
    page("Details", det)
    slicers = [c["name"] for c in cats if c["unique"] <= 100][:3]
    bins = {}
    for p in pages:
        for v in p["visuals"]:
            if v["type"] == "histogram":
                s = data[v["col"]].dropna()
                step = float((s.max() - s.min()) / 10) or 1.0
                mag = 10 ** __import__("math").floor(__import__("math").log10(step))
                step = next(k * mag for k in (1, 2, 2.5, 5, 10) if k * mag >= step)
                bins[v["x"]] = {"col": v["col"], "step": step}
    return {"title": cfg.get("title") or title, "domain": dom, "palette": PALETTES[dom], "measures": ms,
            "dims": dims, "date": date["name"] if date else None, "cards": cards[:5], "slicers": slicers,
            "pages": pages, "bins": bins, "notes": notes}
