"""TMDL semantic model + Power Query M."""
import os, uuid, json
from dax import expression, q

TMDL_TYPE = {"int": "int64", "float": "double", "date": "dateTime"}
M_TYPE = {"int": "Int64.Type", "float": "type number", "date": "type date"}

def ms(s):
    return '"' + s.replace("#(", "#(#)(").replace('"', '""') + '"'

def indent(text, n):
    return "\n".join("\t" * n + line if line else "" for line in text.split("\n"))

def table_of(plan, col):
    return next((d["table"] for d in plan["dims"] if col in d["attrs"]), "Data")

def column(name, type_, extra=(), fmt=None):
    lines = [f"\tcolumn {q(name)}", f"\t\tdataType: {TMDL_TYPE.get(type_, 'string')}"]
    lines += [f"\t\t{e}" for e in extra]
    if fmt or type_ == "date":
        lines.append(f"\t\tformatString: {fmt or 'yyyy-mm-dd'}")
    lines += ["\t\tsummarizeBy: none", f"\t\tsourceColumn: {name}", ""]
    return "\n".join(lines)

def partition(name, m_code):
    return f"\tpartition {q(name)} = m\n\t\tmode: import\n\t\tsource =\n{indent(m_code, 4)}\n"

def queries(plan, cols, data_folder):
    sep = "\\" if "\\" in data_folder or ":" in data_folder else "/"
    types = ",\n        ".join(f"{{{ms(c['name'])}, {M_TYPE.get(c['type'], 'type text')}}}" for c in cols)
    source = f"""let
    Raw = Csv.Document(File.Contents(DataFolder & {ms(sep + 'cleaned_data.csv')}), [Delimiter = ",", Columns = {len(cols)}, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Raw, [PromoteAllScalars = true]),
    Nulls = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(Nulls, {{
        {types}
    }}, "en-US")
in
    Typed"""
    steps, prev = ["    Source = SourceData"], "Source"
    for i, (band, b) in enumerate(plan["bins"].items()):
        v = f"Record.Field(_, {ms(b['col'])})"
        steps.append(f"    Band{i} = Table.AddColumn({prev}, {ms(band)}, each if {v} = null then null "
                     f"else Number.RoundDown({v} / {b['step']!r}) * {b['step']!r}, type number)")
        prev = f"Band{i}"
    attrs = [a for d in plan["dims"] for a in d["attrs"]]
    if attrs:
        steps.append(f"    Slim = Table.RemoveColumns({prev}, {{{', '.join(map(ms, attrs))}}})")
        prev = "Slim"
    out = {"SourceData": source, "Data": "let\n" + ",\n".join(steps) + f"\nin\n    {prev}"}
    for d in plan["dims"]:
        keep = ", ".join(map(ms, [d["key"]] + d["attrs"]))
        out[d["table"]] = (f"let\n    Source = Table.SelectColumns(SourceData, {{{keep}}}),\n"
                           f"    Unique = Table.Distinct(Source, {{{ms(d['key'])}}})\nin\n    Unique")
    if plan["date"]:
        out["Date"] = f"""let
    Values = List.RemoveNulls(Table.Column(SourceData, {ms(plan['date'])})),
    First = #date(Date.Year(List.Min(Values)), 1, 1),
    Last = #date(Date.Year(List.Max(Values)), 12, 31),
    Days = List.Dates(First, Duration.Days(Last - First) + 1, #duration(1, 0, 0, 0)),
    Base = Table.TransformColumnTypes(Table.FromList(Days, Splitter.SplitByNothing(), {{"Date"}}), {{{{"Date", type date}}}}),
    Year = Table.AddColumn(Base, "Year", each Date.Year([Date]), Int64.Type),
    MonthStart = Table.AddColumn(Year, "Month Start", each Date.StartOfMonth([Date]), type date)
in
    MonthStart"""
    return out

def build(plan, cols, root, data_folder):
    qs = queries(plan, cols, data_folder)
    base = os.path.join(root, "dashboard.SemanticModel")
    d = os.path.join(base, "definition")
    os.makedirs(os.path.join(d, "tables"), exist_ok=True)
    def write(rel, text):
        with open(os.path.join(d, rel), "w", encoding="utf-8") as f:
            f.write(text.rstrip() + "\n")
    with open(os.path.join(base, "definition.pbism"), "w") as f:
        json.dump({"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json",
                   "version": "4.2", "settings": {}}, f, indent=2)
    write("database.tmdl", "database\n\tcompatibilityLevel: 1600\n")
    tables = ["Data"] + [x["table"] for x in plan["dims"]] + (["Date"] if plan["date"] else [])
    write("model.tmdl", "model Model\n\tculture: en-US\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n"
          "\tsourceQueryCulture: en-US\n\n\tannotation __PBI_TimeIntelligenceEnabled = 0\n\n"
          + "\n".join(f"ref table {q(t)}" for t in tables))
    write("expressions.tmdl",
          f'expression DataFolder = {ms(data_folder)} meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]\n\n'
          f"expression SourceData =\n{indent(qs['SourceData'], 2)}\n")
    attrs = {a for x in plan["dims"] for a in x["attrs"]}
    text = [f"table Data\n"]
    for m in plan["measures"]:
        expr = expression(m, plan)
        head = f"\tmeasure {q(m['name'])} ="
        head += "\n" + indent(expr, 3) if "\n" in expr else " " + expr
        text.append(f"{head}\n\t\tformatString: {m['fmt']}\n")
    for c in cols:
        if c["name"] not in attrs:
            text.append(column(c["name"], c["type"]))
    for band in plan["bins"]:
        text.append(column(band, "float"))
    text.append(partition("Data", qs["Data"]))
    write("tables/Data.tmdl", "\n".join(text))
    types = {c["name"]: c["type"] for c in cols}
    for x in plan["dims"]:
        parts = [f"table {q(x['table'])}\n"] + [column(x["key"], types[x["key"]], ["isKey"])]
        parts += [column(a, types[a]) for a in x["attrs"]] + [partition(x["table"], qs[x["table"]])]
        write(f"tables/{x['table'].replace('/', '_').replace(chr(92), '_')}.tmdl", "\n".join(parts))
    if plan["date"]:
        write("tables/Date.tmdl", "\n".join([
            "table Date\n\tdataCategory: Time\n", column("Date", "date", ["isKey"]),
            column("Year", "int"), column("Month Start", "date", fmt="mmm yyyy"), partition("Date", qs["Date"])]))
    rels = [("Data", x["key"], x["table"], x["key"]) for x in plan["dims"]]
    if plan["date"]:
        rels.append(("Data", plan["date"], "Date", "Date"))
    if rels:
        write("relationships.tmdl", "\n".join(
            f"relationship {uuid.uuid5(uuid.NAMESPACE_URL, str(r))}\n\tfromColumn: {q(r[0])}.{q(r[1])}\n\ttoColumn: {q(r[2])}.{q(r[3])}\n"
            for r in rels))
    return qs, rels
