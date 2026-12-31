"""Read the last steady window and extend selected cases from saved time directories."""
from audit import gate
from mesh_quality_check import foamenv
from pathlib import Path
import time, json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor


def advance(name):
    d = Path("cases") / name
    if not (d / "case.json").exists():
        return
    c = json.load(open(d / "case.json"))
    if not (d / str(c["end"]) / "yPlus").exists() or not (
        d / "solve.log"
    ).read_text().strip().endswith("End"):
        return
    while c["end"] < dict(A15=5400, A10=3000, fine=3000, B15=3600).get(name, 2200):
        ok, q = gate(d, c)
        if ok:
            break
        old = c["end"]
        c["end"] += 1200 if name in ["A15", "A10", "fine", "B15"] else 1000
        print(d, old, "->", c["end"], flush=True)
        (d / "case.json").write_text(json.dumps(c, indent=2))
        p = d / "system/controlDict"
        p.write_text(
            p.read_text()
            .replace("endTime " + str(old) + ";", f'endTime {c["end"]};')
            .replace("writeInterval " + str(old) + ";", f'writeInterval {c["end"]};')
        )
        with (d / "solve.log").open("a") as out:
            subprocess.run(
                ["simpleFoam"], cwd=d, env=foamenv(), stdout=out, stderr=-2, check=True
            )
        assert (d / str(c["end"]) / "yPlus").exists()


if __name__ == "__main__":
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(advance, sys.argv[1:]))
