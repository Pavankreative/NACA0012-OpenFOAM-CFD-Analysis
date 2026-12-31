"""Parse OpenFOAM scalar and vector fields and derive normalized quantities."""
import numpy as np, re


def read(file, patch=None):
    t = file.read_text()
    if patch:
        t = t.split("boundaryField")[1].split(patch, 1)[1]
    m = re.search(r"nonuniform\s+List<(\w+)>\s+(\d+)\s*\(\s*\n(.*?)\n\)", t, re.S)
    a = np.fromstring(m[3].replace("(", "").replace(")", ""), sep=" ")
    if m[1] == "vector":
        a = a.reshape(-1, 3)
    assert len(a) == int(m[2])
    return a


def fields(f, c):
    a = {v: read(f / v) for v in ["U", "nut", "p"]}
    for v in ["k", "omega"]:
        a[v] = read(f / v) if (f / v).exists() else np.full(len(a["p"]), np.nan)
    a["nutRatio"] = a["nut"] * c["Re"] / c["U"]
    a["Cp"] = a["p"] * 2 / c["U"] ** 2
    a["Pa"] = 1.225 * a["p"]
    a["speed"] = np.linalg.norm(a["U"], axis=1)
    return a
