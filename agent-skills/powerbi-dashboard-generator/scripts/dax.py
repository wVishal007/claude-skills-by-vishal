"""DAX expressions generated from the KPI specs."""
def q(table):
    return "'" + table.replace("'", "''") + "'"

def expression(m, plan):
    T = q("Data")
    c = lambda name: f"{T}[{name}]"
    k = m["kind"]
    if k in ("sum", "average", "min", "max"):
        return f"{dict(sum='SUM', average='AVERAGE', min='MIN', max='MAX')[k]}({c(m['col'])})"
    if k == "count":
        return f"COUNTROWS({T})"
    if k == "distinct":
        return f"DISTINCTCOUNTNOBLANK({c(m['col'])})"
    if k == "flag":
        v = m["value"].replace('"', '""')
        return (f"DIVIDE(\n    CALCULATE(COUNTROWS({T}), KEEPFILTERS({c(m['col'])} = \"{v}\")) + 0,\n"
                f"    COUNTA({c(m['col'])})\n)")
    if k == "ratio":
        return f"DIVIDE(SUM({c(m['a'])}), SUM({c(m['b'])}))"
    if k == "margin":
        return f"DIVIDE(SUM({c(m['a'])}) - SUM({c(m['b'])}), SUM({c(m['a'])}))"
    b = f"[{m['base']}]"
    if k == "share":
        return f"DIVIDE({b}, CALCULATE({b}, ALLSELECTED()))"
    if k == "running":
        return f"CALCULATE({b}, DATESBETWEEN('Date'[Date], BLANK(), MAX('Date'[Date])))"
    last = f"VAR LastD = CALCULATE(MAX({c(plan['date'])}))\n"
    if k == "mom":
        body = (f"VAR Cur = CALCULATE({b}, DATESBETWEEN('Date'[Date], EOMONTH(LastD, -1) + 1, EOMONTH(LastD, 0)))\n"
                f"VAR Prev = CALCULATE({b}, DATESBETWEEN('Date'[Date], EOMONTH(LastD, -2) + 1, EOMONTH(LastD, -1)))\n")
    else:
        body = (f"VAR Cur = CALCULATE({b}, DATESBETWEEN('Date'[Date], DATE(YEAR(LastD), 1, 1), LastD))\n"
                f"VAR Prev = CALCULATE({b}, DATESBETWEEN('Date'[Date], DATE(YEAR(LastD) - 1, 1, 1), EDATE(LastD, -12)))\n")
    return last + body + "RETURN\n    IF(NOT ISBLANK(Prev), DIVIDE(Cur - Prev, ABS(Prev)))"
