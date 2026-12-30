"""Type detection, non-destructive cleaning and profiling."""
import re
import numpy as np
import pandas as pd

MISSING = {"", "na", "n/a", "null", "none", "nan", "-", "--", "?", "#n/a"}
NUM = re.compile(r"^[+-]?(\d+(\.\d*)?|\.\d+)([eE][+-]?\d+)?$")
BOOLS = [{"yes", "no"}, {"true", "false"}, {"y", "n"}, {"0", "1"}]
ID_NAME = re.compile(r"(^|[ _\-])(id|code|key|no|number|zip|pin|postcode|phone|sku)$", re.I)

def words(name):
    s = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", name)
    return " ".join(re.split(r"[^A-Za-z0-9]+", s)).lower().strip()

def parse_number(v):
    s, pct, neg = v.strip(), False, False
    if s.startswith("(") and s.endswith(")"):
        s, neg = s[1:-1], True
    s = re.sub(r"^([+-]?)\s*(?:[$€£¥₹]|USD|INR|EUR|GBP|Rs\.?)\s*", r"\1", s)
    if s.endswith("%"):
        s, pct = s[:-1], True
    if "," in s:
        # western (1,234,567) or Indian (12,34,567) grouping only
        if not re.match(r"^[+-]?\d{1,3}((,\d{3})+|(,\d{2})*,\d{3})(\.\d+)?$", s):
            return None, False
        s = s.replace(",", "")
    s = s.strip()
    if not NUM.match(s):
        return None, False
    x = float(s) / (100 if pct else 1)
    return (-x if neg else x), pct

def parse_dates(vals, dayfirst):
    """Return (parsed series, dayfirst used, ambiguous flag) or None if not a date column."""
    head = vals.head(200)
    if not head.str.match(r"^(\d{4}[-/.]\d{1,2}[-/.]\d{1,2}|\d{1,2}[-/. ]([A-Za-z]{3,9}|\d{1,2})[-/. ]\d{2,4}|[A-Za-z]{3,9}\.? \d{1,2},? \d{4})([ T].*)?$").mean() >= 0.8:
        return None
    ambiguous = False
    parts = vals.str.extract(r"^(\d{1,2})[-/.](\d{1,2})[-/.]\d{2,4}").dropna().astype(int)
    if len(parts):
        if (parts[0] > 12).any():
            found = True
        elif (parts[1] > 12).any():
            found = False
        else:
            found, ambiguous = None, True
        if dayfirst is None:
            dayfirst = bool(found)
        else:
            ambiguous = False
    iso = vals.str.match(r"^\d{4}[-/.]")
    out = pd.to_datetime(vals.where(~iso), errors="coerce", format="mixed", dayfirst=bool(dayfirst))
    if iso.any():
        y = pd.to_datetime(vals[iso].str.slice(0, 10).str.replace(r"[/.]", "-", regex=True).str.rstrip(" T"),
                           errors="coerce", format="%Y-%m-%d")
        out.loc[y.index] = y
    out = out.where((out.dt.year >= 1900) & (out.dt.year <= 2200))
    return (out.dt.normalize(), bool(dayfirst), ambiguous) if out.notna().mean() >= 0.9 else None

def clean(df, dayfirst=None):
    out, cols, log, issues = {}, [], [], []
    for name in df.columns:
        raw = df[name].astype(str)
        s = raw.str.strip().str.replace(r"\s+", " ", regex=True)
        trimmed = int((s != raw).sum())
        if trimmed:
            log.append(f"`{name}`: normalised whitespace in {trimmed} values.")
        miss = s.str.lower().isin(MISSING)
        tokens = sorted(set(s[miss]) - {""})
        if tokens:
            log.append(f"`{name}`: treated {tokens} as missing ({int((miss & (s != '')).sum())} cells).")
        s = s.mask(miss)
        v = s.dropna()
        c = {"name": name, "type": "text", "percent": False}
        col = s
        uniq_low = set(v.str.lower().unique()[:5]) if v.nunique() <= 2 else set()
        if len(v) == 0:
            issues.append(f"`{name}` is entirely empty.")
        elif uniq_low and any(uniq_low == b for b in BOOLS):
            c["type"] = "bool"
        else:
            dates = parse_dates(v, dayfirst)
            if dates:
                parsed, df_used, amb = dates
                c["type"] = "date"
                col = parsed.reindex(s.index)
                bad = v[parsed.isna()]
                if len(bad):
                    log.append(f"`{name}`: {len(bad)} unparseable dates left blank in the cleaned copy: "
                               f"{list(bad.unique()[:5])}. Originals are in original.csv.")
                log.append(f"`{name}`: dates written as ISO yyyy-mm-dd ({'day' if df_used else 'month'}-first); time of day removed.")
                if amb:
                    issues.append(f"`{name}`: day/month order is ambiguous; assumed month-first (use --dayfirst).")
            else:
                pairs = [parse_number(x) for x in v]
                ok = np.mean([p[0] is not None for p in pairs])
                leading_zero = v.str.match(r"^0\d+$").any()
                if ok >= 0.95 and not leading_zero:
                    nums = pd.Series([p[0] for p in pairs], index=v.index, dtype=float)
                    c["percent"] = any(p[1] for p in pairs)
                    bad = v[nums.isna()]
                    if len(bad):
                        log.append(f"`{name}`: {len(bad)} non-numeric values left blank in the cleaned copy: {list(bad.unique()[:5])}.")
                    changed = int(v[nums.notna()].str.contains(r"[,$€£¥₹%()]|Rs|USD|INR|EUR|GBP").sum())
                    if changed:
                        log.append(f"`{name}`: removed currency/grouping/percent formatting from {changed} values"
                                   + (" (percentages stored as fractions)." if c["percent"] else "."))
                    good = nums.dropna()
                    c["type"] = "int" if (good == good.round()).all() and good.abs().max() < 2**53 else "float"
                    col = nums.reindex(s.index)
                    if c["type"] == "int":
                        col = col.astype("Int64")
                elif ok > 0.5:
                    issues.append(f"`{name}` mixes numbers ({ok:.0%}) and text; kept as text.")
        out[name] = col
        cols.append(c)
    data = pd.DataFrame(out)
    return data, cols, log, issues

def profile(data, cols):
    n = len(data)
    for c in cols:
        s = data[c["name"]]
        v = s.dropna()
        c.update(missing=int(s.isna().sum()), unique=int(v.nunique()))
        w = words(c["name"])
        seq = c["type"] == "int" and len(v) > 20 and v.is_unique and (v.diff().dropna() == 1).all()
        if c["type"] == "date":
            role = "date"
            if len(v):
                c.update(min=str(v.min().date()), max=str(v.max().date()))
        elif c["type"] == "bool":
            role = "flag"
        elif ID_NAME.search(w) or seq or w in ("id", "index"):
            role = "identifier"
        elif c["type"] in ("int", "float"):
            if w in ("year", "month", "quarter", "day", "week") or w.endswith(" year"):
                role = "category"
            else:
                role = "measure"
            if len(v):
                q1, q3 = v.quantile([.25, .75])
                iqr = q3 - q1
                c.update(min=float(v.min()), max=float(v.max()), mean=float(v.mean()), median=float(v.median()),
                         negative=int((v < 0).sum()),
                         outliers=int(((v < q1 - 1.5 * iqr) | (v > q3 + 1.5 * iqr)).sum()) if iqr else 0)
        else:
            avg_len = v.str.len().mean() if len(v) else 0
            role = "identifier" if len(v) > 20 and c["unique"] >= .95 * len(v) else \
                   "text" if avg_len > 60 or c["unique"] > max(200, .5 * n) else "category"
        if len(v) == 0:
            role = "empty"
        c["role"] = role
    return {"rows": n, "columns": len(cols), "duplicate_rows": int(data.duplicated().sum()), "cols": cols}
