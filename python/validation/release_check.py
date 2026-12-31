"""Check the full archival case outputs, source hashes, state paths and embedded report figures."""
from pathlib import Path
import json, hashlib, re, base64, pandas as pd
from xml.etree import ElementTree as ET
from run import jobs

expected = (set(jobs()) - {"pilot"}) | {"K10", "D10", "D0", "D15", "T10", "T5"}
z = pd.read_csv("results/forces.csv")
assert set(z.case) == expected and z.case.is_unique and z.error.max() < 1e-7
for name in expected:
    d = Path("cases") / name
    r = Path("results") / name
    m = json.load(open(r / "manifest.json"))
    assert m["name"] == name and "Mesh OK." in (d / "check.log").read_text()
    for k, v in m["hashes"].items():
        assert hashlib.sha256((d / k).read_bytes()).hexdigest() == v, (name, k)
    q = pd.read_csv(r / "surface.csv")
    assert (
        len(q) == 2 * m["n"]
        and not q.isnull().any().any()
        and (q.groupby("side").x.diff().dropna() > 0).all()
    )
states = list(Path("paraview").glob("*.pvsm"))
assert len(states) >= 15
for path in states:
    values = [
        s.get("value")
        for s in ET.parse(path).iter("Element")
        if s.get("value", "").endswith(".vtk")
    ]
    assert values and all((path.parent / v).is_file() for v in values)
images = re.findall(
    'src="data:image/png;base64,([^"]+)"', Path("NACA0012_Phase_II.html").read_text()
)
assert len(images) >= 15
for img in images:
    data = base64.b64decode(img, validate=True)
    assert data.startswith(b"\x89PNG") and b"IEND" in data[-20:]
for row in pd.read_csv("reference_data/source_register.csv").itertuples():
    assert (
        hashlib.sha256(
            (Path("reference_data/original") / row.file).read_bytes()
        ).hexdigest()
        == row.sha256
    )
print(
    len(expected),
    "native study cases, hashes and surface ordering checked.",
    len(states),
    "XML state references.",
    len(images),
    "embedded figures.",
)
print(
    "Convergence exceptions", z.query("regime=='steady' and not passed").case.tolist()
)
