"""Convert mapped coordinates to a mirrored polyMesh and grid.npz."""
from generate_domain import domain
import numpy as np


def header(name, cls="dictionary"):
    return f"FoamFile\n{{ version 2.0; format ascii; class {cls}; object {name}; }}\n"


def mesh(path, n, j, k, R, h):
    X, Y, r = domain(n, j, k, R, h)
    np.savez(path / "grid", X=X, Y=Y)
    print("growth", r, flush=True)
    root = path / "constant/polyMesh"
    root.mkdir(parents=True, exist_ok=True)
    nodes = {}
    exterior = {}
    internal = []
    cell = 0
    for sign in [1, -1]:
        ids = np.array(
            [
                [
                    nodes.setdefault((a, sign * b), 2 * len(nodes))
                    for a, b in zip(xs, ys)
                ]
                for xs, ys in zip(X, Y)
            ]
        )
        for row in range(j):
            for i in range(n + k):
                a, b = ids[row, i : i + 2]
                d, c = ids[row + 1, i : i + 2]
                v = [int(z) for z in [a, b, c, d][::sign]]
                for l, m in zip(v, v[1:] + v[:1]):
                    key = (m, l)
                    if key in exterior:
                        f, o, _ = exterior.pop(key)
                        internal.append((o, cell, f))
                    else:
                        tag = (
                            "foil"
                            if row == 0 and i < n and {l, m} == {a, b}
                            else (
                                "exit" if {l, m} == {b, c} and i == n + k - 1 else "far"
                            )
                        )
                        exterior[l, m] = ([l, m, m + 1, l + 1], cell, tag)
                exterior[cell, "a"] = (v[::-1], cell, "planes")
                exterior[cell, "b"] = ([z + 1 for z in v], cell, "planes")
                cell += 1
    internal.sort()
    owners, nb, faces = map(list, zip(*internal))
    patches = []
    for name, typ in zip(
        ["foil", "far", "exit", "planes"], ["wall", "patch", "patch", "empty"]
    ):
        start = len(faces)
        for f, o, t in exterior.values():
            if t == name:
                faces.append(f)
                owners.append(o)
        patches.append(
            f"{name}\n{{ type {typ}; nFaces {len(faces)-start}; startFace {start}; }}"
        )

    def save(name, cls, items):
        (root / name).write_text(
            header(name, cls)
            + str(len(items))
            + "\n(\n"
            + "\n".join(map(str, items))
            + "\n)\n"
        )

    save(
        "points",
        "vectorField",
        [f"({x:.15g} {y:.15g} {z})" for x, y in nodes for z in (0, 0.01)],
    )
    save("faces", "faceList", ["4(" + " ".join(map(str, f)) + ")" for f in faces])
    save("owner", "labelList", owners)
    save("neighbour", "labelList", nb)
    save("boundary", "polyBoundaryMesh", patches)
