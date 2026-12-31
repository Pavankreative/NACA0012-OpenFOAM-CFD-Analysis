"""Extract residual and continuity histories from solver logs."""
import re, pandas as pd


def residuals(d):
    rows = []
    for b in re.split(r"^Time = ", (d / "solve.log").read_text(), flags=re.M)[1:]:
        row = {"step": int(b.split()[0])}
        for var, start, end in re.findall(
            r"Solving for (\w+), Initial residual = (.*?), Final residual = (.*?),", b
        ):
            row[var] = float(start)
            row[var + "_final"] = float(end)
        m = re.search("sum local = (.*?), global = (.*?),", b)
        if m:
            row["local"], row["global"] = map(float, m.groups())
            rows.append(row)
    return pd.DataFrame(rows).drop_duplicates("step", keep="last")
