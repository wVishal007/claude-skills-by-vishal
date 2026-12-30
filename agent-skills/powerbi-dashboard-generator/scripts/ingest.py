"""CSV loading with strict integrity checks. Rows are never silently dropped."""
import csv, io, re
import pandas as pd

class CSVError(Exception):
    pass

def sanitize(name, i, seen):
    n = re.sub(r'[\[\]\r\n\t]+', ' ', name).strip() or f"Column {i+1}"
    base, k = n, 2
    while n.casefold() in seen:          # Power BI names are case-insensitive
        n, k = f"{base} ({k})", k + 1
    seen.add(n.casefold())
    return n

def decode(raw, encoding=None):
    if encoding:
        return raw.decode(encoding), encoding
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return raw.decode("utf-16"), "utf-16"
    if b"\x00" in raw:
        raise CSVError("File contains NUL bytes: binary or corrupted, not a text CSV.")
    for enc in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            return raw.decode(enc), enc
        except UnicodeDecodeError:
            continue

def load(path, encoding=None, delimiter=None):
    raw = open(path, "rb").read()
    if not raw.strip():
        raise CSVError("The file is empty.")
    if raw[:2] == b"PK" or raw[:4] == b"%PDF" or raw[:4] == b"\xd0\xcf\x11\xe0":
        raise CSVError("This is a binary file (xlsx/xls/pdf/zip), not a CSV. Export it as CSV first.")
    text, enc = decode(raw, encoding)
    notes = []
    if enc in ("cp1252", "latin-1"):
        notes.append(f"Not valid UTF-8; decoded as {enc}. Check accented characters (override with --encoding).")
    if not delimiter:
        sample = text[:65536]
        try:
            delimiter = csv.Sniffer().sniff(sample, delimiters=",;\t|").delimiter
        except csv.Error:
            first = sample.splitlines()[0]
            delimiter = max(",;\t|", key=first.count)
    csv.field_size_limit(10_000_000)
    reader = csv.reader(io.StringIO(text, newline=""), delimiter=delimiter, strict=True)
    try:
        rows = list(reader)
    except csv.Error as e:
        raise CSVError(f"Malformed CSV near line {reader.line_num}: {e}")
    blank = sum(1 for r in rows if not any(c.strip() for c in r))
    rows = [r for r in rows if any(c.strip() for c in r)]
    if len(rows) < 2:
        raise CSVError("No data rows (a header and at least one record are required).")
    header, body = rows[0], rows[1:]
    width = len(header)
    long = [i + 2 for i, r in enumerate(body) if any(c.strip() for c in r[width:])]
    if long:
        raise CSVError(f"{len(long)} records have more fields than the header (record numbers {long[:5]}). "
                       "Fix quoting or delimiter; nothing was dropped.")
    short = sum(1 for r in body if len(r) < width)
    if short:
        notes.append(f"{short} short records padded with blanks.")
    if blank:
        notes.append(f"{blank} completely blank lines skipped (they hold no data).")
    seen = set()
    names = [sanitize(h, i, seen) for i, h in enumerate(header)]
    renamed = [f"'{a}' -> '{b}'" for a, b in zip(header, names) if a != b]
    if renamed:
        notes.append("Columns renamed (blank/duplicate/unsupported): " + "; ".join(renamed))
    df = pd.DataFrame([(r + [""] * width)[:width] for r in body], columns=names, dtype=object)
    return df, {"encoding": enc, "delimiter": delimiter, "notes": notes, "rows": len(df)}
