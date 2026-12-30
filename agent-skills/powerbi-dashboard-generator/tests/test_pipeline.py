"""Run: python tests/test_pipeline.py  (browser checks run only if Playwright + Chromium exist)."""
import json, os, sys, tempfile, zipfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))
sys.path.insert(0, os.path.join(HERE, "..", "examples"))
import pandas as pd
import run_pipeline, ingest, make_samples

ex = os.path.join(HERE, "..", "examples")
tmp = tempfile.mkdtemp()
passed = failed = 0

def check(name, ok, detail=""):
    global passed, failed
    passed, failed = passed + bool(ok), failed + (not ok)
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  {detail}"))

def browser_values(root):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1280, "height": 900})
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("request", lambda r: r.url.startswith("http") and errs.append("network " + r.url))
        pg.goto("file://" + os.path.join(root, "preview", "index.html"))
        values = pg.evaluate("computeAll()")
        pg.screenshot(path=os.path.join(tmp, os.path.basename(os.path.dirname(root)) + ".png"), full_page=True)
        for i in range(pg.locator("#tabs button").count()):
            pg.locator("#tabs button").nth(i).click()
        pg.locator("#tabs button").first.click()
        filtered = None
        if pg.locator("#filters select").count():
            sel = pg.locator("#filters select").first
            opt = sel.locator("option").nth(1).inner_text()
            sel.select_option(opt)
            filtered = (opt, pg.evaluate("computeAll()"))
        pg.set_viewport_size({"width": 390, "height": 800})
        pg.wait_for_timeout(300)
        overflow = pg.evaluate("document.documentElement.scrollWidth > window.innerWidth")
        b.close()
    return values, filtered, errs, overflow

for sample in ("sales", "hr", "survey"):
    plan, prof, issues, res, root, z = run_pipeline.run(os.path.join(ex, sample + ".csv"), os.path.join(tmp, sample))
    check(f"{sample}: static validation", res["passed"], res["errors"])
    check(f"{sample}: zip integrity", zipfile.ZipFile(z).testzip() is None)
    original = pd.read_csv(os.path.join(ex, sample + ".csv"))
    cleaned = pd.read_csv(os.path.join(root, "data", "cleaned_data.csv"))
    check(f"{sample}: no rows removed", len(original) == len(cleaned))
    try:
        values, filtered, errs, overflow = browser_values(root)
    except Exception as e:
        print(f"SKIP {sample}: browser test ({e})".split("\n")[0])
        continue
    check(f"{sample}: preview has no JS errors or network requests", not errs, errs[:3])
    check(f"{sample}: no horizontal overflow at 390px", not overflow)
    def oracle(df):
        out = {}
        for m in plan["measures"]:
            k, c = m["kind"], m.get("col")
            if k in ("sum", "average", "min", "max"):
                out[m["name"]] = getattr(df[c], {"average": "mean"}.get(k, k))()
            elif k == "count":
                out[m["name"]] = len(df)
            elif k == "distinct":
                out[m["name"]] = df[c].nunique()
            elif k == "flag":
                out[m["name"]] = (df[c] == m["value"]).sum() / df[c].count()
            elif k == "ratio":
                out[m["name"]] = df[m["a"]].sum() / df[m["b"]].sum()
        return out
    same = lambda exp, got: [n for n, v in exp.items() if abs(got[n] - v) > 1e-6 * max(1, abs(v))]
    check(f"{sample}: preview KPIs equal pandas", not same(oracle(cleaned), values), same(oracle(cleaned), values))
    if filtered:
        opt, got = filtered
        col = plan["slicers"][0]
        exp = oracle(cleaned[cleaned[col].astype(str) == opt])
        check(f"{sample}: slicer-filtered KPIs equal pandas", not same(exp, got), same(exp, got))
    if sample == "sales":
        d = pd.to_datetime(cleaned["Order Date"])
        last = d.max()
        month = lambda p: cleaned.loc[d.dt.to_period("M") == p, "Revenue"].sum()
        cur, prev = month(last.to_period("M")), month(last.to_period("M") - 1)
        check("sales: MoM equals pandas", abs(values["Total Revenue MoM %"] - (cur - prev) / prev) < 1e-9)

# Bad inputs must fail loudly, never silently drop data.
def bad(name, content):
    p = os.path.join(tmp, "bad.csv")
    open(p, "wb").write(content)
    try:
        ingest.load(p)
        check(f"rejects {name}", False, "accepted")
    except ingest.CSVError:
        check(f"rejects {name}", True)

bad("empty file", b"")
bad("header only", b"a,b\n")
bad("binary", b"a,b\n\x00\x01,2\n")
bad("xlsx", b"PK\x03\x04junk")
bad("extra fields", b"a,b\n1,2\n1,2,3\n")
bad("unclosed quote", b'a,b\n1,"2\n3,4\n')

def edge(name, content, test):
    p = os.path.join(tmp, name + ".csv")
    open(p, "wb").write(content)
    try:
        plan, prof, issues, res, root, z = run_pipeline.run(p, os.path.join(tmp, name))
        cleaned = pd.read_csv(os.path.join(root, "data", "cleaned_data.csv"), dtype=str)
        check(f"edge: {name}", res["passed"] and test(cleaned, issues), res["errors"])
    except Exception as e:
        check(f"edge: {name}", False, repr(e))

edge("cp1252_semicolon", "Name;Amount\nJosé;10\nZoë;20\n".encode("cp1252"), lambda d, i: list(d.Name) == ["José", "Zoë"])
edge("duplicate_headers", b"Amount,amount,\n1,2,3\n4,5,6\n", lambda d, i: list(d.columns) == ["Amount", "amount (2)", "Column 3"])
edge("leading_zeros", b"zip,Sales\n00123,5\n00456,6\n", lambda d, i: d.zip[0] == "00123")
edge("invalid_dates", ("Date,Sales\n" + "".join(f"2025-01-{x:02d},1\n" for x in range(1, 21)) + "2025-02-30,1\n").encode(),
     lambda d, i: len(d) == 21 and pd.isna(d.Date.iloc[-1]))
edge("mixed_types", b"Value\n1\nabc\n2\nxyz\n3\n", lambda d, i: list(d.Value) == ["1", "abc", "2", "xyz", "3"] and i)
edge("quotes_unicode_html", 'O\'Brien "x",Sales\n"<img src=x onerror=alert(1)>",1\n"a\nb",2\n'.encode(), lambda d, i: len(d) == 2)
big = "Date,Region,Sales\n" + "".join(f"2025-{1 + x % 12:02d}-01,R{x % 5},{x % 97}\n" for x in range(150_000))
edge("large_150k", big.encode(), lambda d, i: len(d) == 150_000)

print(f"\n{passed} passed, {failed} failed. Screenshots: {tmp}. Power BI Desktop: NOT TESTED.")
sys.exit(1 if failed else 0)
