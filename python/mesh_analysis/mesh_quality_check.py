"""Run checkMesh and reject a failed mesh report."""
import subprocess, os


def check(d):
    with (d / "check.log").open("w") as f:
        subprocess.run(
            ["checkMesh"], cwd=d, env=foamenv(), stdout=f, stderr=-2, check=True
        )
    if "Mesh OK." not in (d / "check.log").read_text():
        raise ValueError(str(d))


def foamenv():
    e = os.environ.copy()
    if "FOAMLIB" in e:
        e["LD_LIBRARY_PATH"] = (
            e["FOAMLIB"] + "/x86_64-linux-gnu:" + e["LD_LIBRARY_PATH"]
        )
    return e
