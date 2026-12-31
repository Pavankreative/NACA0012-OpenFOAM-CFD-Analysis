"""Save and reopen ParaView pipelines from VTK sources using pvpython."""
from paraview.simple import *
import os, sys

os.chdir("paraview")


def state(label, key, scale=0.55, case="A4"):
    ResetSession()
    wall = label in ("wall_yPlus", "wall_Cp", "wall_Cf")
    src = LegacyVTKReader(FileNames=[case + ("wall" if wall else "") + ".vtk"])
    src.UpdatePipeline()
    v = CreateView("RenderView")
    v.ViewSize = [1380, 800]
    v.CameraParallelProjection = 1
    rep = Show(src, v)
    if key:
        ColorBy(rep, ("POINTS" if wall else "CELLS", key))
        rep.RescaleTransferFunctionToDataRange(True, False)
        rep.SetScalarBarVisibility(v, True)
    if wall:
        rep.LineWidth = 5
    if label in ("domain", "near_wall", "coarse_mesh", "fine_mesh", "wall_mesh"):
        rep.Representation = "Surface With Edges"
    if label in ("vectors", "streamlines"):
        pt = CellDatatoPointData(Input=src)
        if label == "vectors":
            obj = Glyph(Input=pt, GlyphType="Arrow")
            obj.OrientationArray = ["POINTS", "U"]
            obj.ScaleArray = ["POINTS", "U"]
            obj.ScaleFactor = 0.0007
            obj.MaximumNumberOfSamplePoints = 6000
        else:
            obj = StreamTracer(Input=pt, SeedType="Line")
            obj.Vectors = ["POINTS", "U"]
            obj.MaximumStreamlineLength = 3
            obj.SeedType.Point1 = [-0.15, -0.45, 0]
            obj.SeedType.Point2 = [-0.15, 0.35, 0]
            obj.SeedType.Resolution = 50
            obj.SurfaceStreamlines = 1
        obj.UpdatePipeline()
        print(label, obj.GetDataInformation().GetNumberOfPoints(), flush=True)
        assert obj.GetDataInformation().GetNumberOfPoints() > 0
        rr = Show(obj, v)
        ColorBy(rr, None)
        rr.DiffuseColor = [1, 1, 1]
    x, y = (
        (0.8, 0.04)
        if label == "boundary_layer"
        else (
            (0, 0)
            if label in ("near_wall", "fine_mesh", "coarse_mesh", "wall_mesh")
            else (0.55, 0)
        )
    )
    v.CameraFocalPoint = [x, y, 0]
    v.CameraPosition = [x, y, 100]
    v.CameraViewUp = [0, 1, 0]
    v.CameraParallelScale = scale
    SaveState(label + ".pvsm")
    ResetSession()
    LoadState(label + ".pvsm")
    for proxy in GetSources().values():
        proxy.UpdatePipeline()
        assert proxy.GetDataInformation().GetNumberOfPoints() > 0
    print(label, "reloaded", flush=True)


if "extra" in sys.argv:
    state("transient_wake", "streamwise", 0.5, "T5")
    state("coarse_mesh", None, 0.04, "coarse")
    state("fine_mesh", None, 0.04, "fine")
    state("wall_mesh", None, 0.01, "fine")
elif "sep" in sys.argv:
    state("separation_candidate", "streamwise", 0.38, "B15")
else:
    for label, key, r in [
        ("domain", None, 30),
        ("near_wall", None, 0.045),
        ("boundary_layer", "speed", 0.06),
        ("wall_yPlus", "yPlus", 0.37),
        ("wall_Cp", "Cp", 0.37),
        ("wall_Cf", "Cf", 0.37),
        ("vectors", "speed", 0.45),
        ("streamlines", "speed", 0.5),
    ]:
        state(label, key, r)
    for key in [
        "Pa",
        "Cp",
        "speed",
        "vorticity",
        "k",
        "nut",
        "omega",
        "nutRatio",
        "streamwise",
        "normal",
    ]:
        state(key, key)
