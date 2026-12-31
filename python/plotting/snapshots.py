"""Export named native case fields to VTK and headless figures."""
from process import *
from visual import export
from concurrent.futures import ThreadPoolExecutor


def one(name):
    d = Path("cases") / name
    if not (Path("results") / name / "surface.csv").exists():
        evaluate(d)
    export(name)
    print(name, flush=True)


if __name__ == "__main__":
    for name in sys.argv[1:]:
        one(name)
