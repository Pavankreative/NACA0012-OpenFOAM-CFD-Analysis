"""Check each restored pipeline using pvpython from the restored data folder."""
from pathlib import Path
from paraview.simple import GetSources, ResetSession, LoadState

states = sorted(Path.cwd().glob("*.pvsm"))
assert len(states) == 23
for path in states:
    ResetSession()
    LoadState(str(path))
    assert GetSources()
    for proxy in GetSources().values():
        proxy.UpdatePipeline()
        assert proxy.GetDataInformation().GetNumberOfPoints() > 0
    print(path.name, "loaded", flush=True)
