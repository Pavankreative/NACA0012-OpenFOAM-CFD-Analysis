"""Create the case directory and dictionaries from flow and mesh parameters."""
from generate_mesh import mesh, header
from pathlib import Path
import math, json


def setup(
    name,
    angle=0,
    n=88,
    j=60,
    k=36,
    R=20,
    h=2e-5,
    U=30,
    Re=30 * 1.225 / 1.7894e-5,
    end=700,
):
    d = Path("cases") / name
    args = {key: v for key, v in locals().items() if key != "d"}
    for f in ["0", "constant", "system"]:
        (d / f).mkdir(parents=True, exist_ok=True)
    (d / "case.json").write_text(json.dumps(args, indent=2))
    if not (d / "grid.npz").exists():
        mesh(d, n, j, k, R, h)

    def write(f, text, cls="dictionary"):
        (d / f).write_text(header(Path(f).name, cls) + text + "\n")

    a = math.radians(angle)
    x = math.cos(a)
    y = math.sin(a)
    v = f"({U*x} {U*y} 0)"
    write(
        "system/controlDict",
        f"""application simpleFoam;
startFrom latestTime; startTime 0; stopAt endTime; endTime {end}; deltaT 1;
writeControl timeStep; writeInterval {end}; writePrecision 12; writeFormat ascii; runTimeModifiable false;
functions
{{
 loads {{ type forceCoeffs; libs ("libforces.so"); patches (foil);
 rho rhoInf; rhoInf 1.225; CofR (0.25 0 0.005); liftDir ({-y} {x} 0);
 dragDir ({x} {y} 0); pitchAxis (0 0 -1); magUInf {U}; lRef 1; Aref 0.01;
 writeControl timeStep; writeInterval 1; log false; }}
 shear {{ type wallShearStress; libs ("libfieldFunctionObjects.so"); writeControl writeTime; executeControl writeTime; }}
 yp {{ type yPlus; libs ("libfieldFunctionObjects.so"); writeControl writeTime; executeControl writeTime; }}
}}""",
    )
    write(
        "system/fvSchemes",
        """ddtSchemes {default steadyState;}
gradSchemes {default Gauss linear; grad(U) cellLimited Gauss linear 1;}
divSchemes {default none; div(phi,U) bounded Gauss linearUpwind grad(U);
div(phi,k) bounded Gauss upwind; div(phi,omega) bounded Gauss upwind;
div((nuEff*dev2(T(grad(U))))) Gauss linear;}
laplacianSchemes {default Gauss linear limited 0.5;}
interpolationSchemes {default linear;}
snGradSchemes {default limited 0.5;}
wallDist {method meshWave;}""",
    )
    write(
        "system/fvSolution",
        """solvers {
 p {solver GAMG; tolerance 1e-9; relTol 0.05; smoother GaussSeidel; nPostSweeps 2;}
 "(U|k|omega)" {solver smoothSolver; smoother symGaussSeidel; tolerance 1e-10; relTol 0.05;}
}
SIMPLE {nNonOrthogonalCorrectors 0; consistent yes;}
relaxationFactors {fields {p 0.3;} equations {U 0.7; k 0.65; omega 0.65;}}""",
    )
    write(
        "constant/transportProperties",
        f"transportModel Newtonian; nu [0 2 -1 0 0 0 0] {U/Re};",
    )
    write(
        "constant/turbulenceProperties",
        "simulationType RAS; RAS { RASModel kOmegaSST; turbulence on; printCoeffs on; }",
    )
    for field, dim, b, wall in [
        ("p", "2 -2", 0, "zeroGradient"),
        ("U", "1 -1", v, "noSlip"),
        ("k", "2 -2", 1.5 * (0.001 * U) ** 2, "kqRWallFunction"),
        ("omega", "0 -1", 5, "omegaWallFunction"),
        ("nut", "2 -1", 0, "nutLowReWallFunction"),
    ]:
        far = (
            "zeroGradient"
            if field == "p"
            else (
                "calculated"
                if field == "nut"
                else "inletOutlet; inletValue uniform " + str(b)
            )
        )
        out = (
            "fixedValue"
            if field == "p"
            else "calculated" if field == "nut" else "zeroGradient"
        )
        write(
            "0/" + field,
            f"""dimensions [0 {dim} 0 0 0 0];
internalField uniform {b};
boundaryField {{
 foil {{ type {wall}; value uniform {b}; }}
 far {{ type {far}; value uniform {b}; }}
 exit {{ type {out}; value uniform {b}; }}
 planes {{type empty;}}
}}""",
            "volVectorField" if field == "U" else "volScalarField",
        )
    return d
