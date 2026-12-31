"""Compare independent case folders with primary histories and write reproduction.csv."""
from audit import gate, split
from pathlib import Path
import json, hashlib, shutil, sys, pandas as pd, numpy as np


def compare(clean):
    rows = []
    for name in ["A0", "A4", "A10", "A15", "coarse", "fine"]:
        a = Path("cases") / name
        b = clean / a
        r, q = gate(a, json.load(open(a / "case.json")))
        c = json.load(open(b / "case.json"))
        r2, t = gate(b, c)
        counts = len(q) == len(t)
        idx = min(len(q), len(t))
        same = all(
            (a / f).read_bytes() == (b / f).read_bytes()
            for f in [
                "0/U",
                "0/k",
                "constant/transportProperties",
                "constant/polyMesh/points",
                "system/fvSchemes",
                "system/fvSolution",
            ]
        )
        diff = (
            q[["Cd", "Cl", "Cm"]].iloc[:idx].to_numpy()
            - t[["Cd", "Cl", "Cm"]].iloc[:idx].to_numpy()
        )
        row = dict(
            case=name,
            initialMatch=same,
            primary=len(q),
            clean=len(t),
            sameLength=counts,
            gate=r,
            cleanGate=r2,
            maxHistory=np.max(abs(diff)),
            dCd=diff[-1, 0],
            dCl=diff[-1, 1],
            dCm=diff[-1, 2],
            replicated=same and counts and np.max(abs(diff[-1])) < 1e-7,
            **split(b, c)
        )
        rows.append(row)
        out = Path("reproduction") / name
        out.mkdir(parents=True, exist_ok=True)
        for p in [b / "solve.log", b / "check.log", b / "case.json"]:
            shutil.copy(p, out)
        t.to_csv(out / "history.csv", index=False)
        (out / "hashes.txt").write_text(
            "\n".join(
                hashlib.sha256(p.read_bytes()).hexdigest() + " " + str(p.relative_to(b))
                for p in b.rglob("*")
                if p.is_file()
            )
        )
    pd.DataFrame(rows).to_csv("results/reproduction.csv", index=False)


if __name__ == "__main__":
    compare(Path(sys.argv[1]))
