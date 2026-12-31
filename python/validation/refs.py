"""Register the original reference files with publication and condition metadata."""
import pandas as pd, numpy as np, hashlib
from validation_metrics import zones, base

tmr = "https://tmbwg.github.io/turbmodels/"
entries = []


def item(
    file,
    pub,
    ref,
    kind,
    Re,
    M,
    angles,
    facility,
    transition,
    uncert="No coefficient uncertainty in extract",
    geom="NACA 0012 model chord",
):
    link = (
        tmr
        + (
            "NACA0012_grids/"
            if file.startswith("n0012points")
            else "NACA0012_validation/"
        )
        + file
    )
    entries.append(
        dict(
            file=file,
            sha256=hashlib.sha256((base / file).read_bytes()).hexdigest(),
            publication=pub,
            reference=ref,
            data=link,
            kind=kind,
            Re=Re,
            M=M,
            angles=angles,
            facility=facility,
            transition=transition,
            uncertainty=uncert,
            geometry=geom,
        )
    )


f = "CLCD_Ladson_expdata.dat"
for grit, a in zip([80, 120, 180], zones(f)):
    item(
        f,
        "Ladson 1988 NASA TM 4074 • Effects of independent variation of Mach and Reynolds numbers on the low-speed aerodynamic characteristics of the NACA 0012 airfoil section",
        "https://ntrs.nasa.gov/citations/19880019495",
        "experiment",
        6e6,
        0.15,
        f"{min(a[:,0])} to {max(a[:,0])}",
        "Langley Low-Turbulence Pressure Tunnel",
        f"No. {grit}, both sides at 0.05c",
        "0.25% of transducer reading in specified range, not coefficient uncertainty",
    )
item(
    "CP_Gregory_expdata.dat",
    "Gregory & O’Reilly • R&M 3726, 1970 • Low-speed aerodynamic characteristics of NACA 0012 aerofoil sections",
    tmr + "naca0012_val.html",
    "digitized upper Cp",
    2.88e6,
    "low speed, exact unknown",
    "0,10,15",
    "unconfirmed in extract",
    "tripped per TMR",
    "photocopy digitization, unquantified",
)
item(
    "CP_Ladson.dat",
    "Ladson Hill Johnson NASA TM 100526 • pressure distributions",
    "https://ntrs.nasa.gov/citations/19880009181",
    "experiment excluded",
    "3,6,9 million",
    0.30,
    "0.0083 to 15.0299",
    "Langley 0.3 m cryogenic",
    "free at 6M, fixed at 3M and 9M",
)
for model in ["sa", "sst"]:
    for kind in (["clcd"] if model == "sa" else ["clcd", "cp", "cf"]):
        item(
            f"n0012{kind}_cfl3d_{model}.dat",
            "TMR 2D NACA 0012 validation " + model.upper(),
            tmr + f"naca0012_val_{model}.html",
            "numerical",
            6e6,
            0.15,
            "0,10,15",
            "CFL3D 897×257",
            "fully turbulent "
            + (
                "SA nuTilda/nu=3"
                if model == "sa"
                else "SSTm k/a²=9e-9 omega nu/a²=1e-6"
            ),
            "no bound, TE sensitivity",
            "TMR sharp extended chord, historic grid",
        )
item(
    "n0012points_superbig_clust_fix.dat",
    "TMR geometry",
    tmr + "naca0012numerics_val.html",
    "analytical",
    "NA",
    "NA",
    "NA",
    "NA",
    "NA",
    "roundoff",
    "corrected sharp extended",
)
pd.DataFrame(entries).to_csv("reference_data/source_register.csv", index=False)
