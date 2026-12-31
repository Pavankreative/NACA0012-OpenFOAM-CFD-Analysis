"""Parse forceCoeffs time records into coefficient histories."""
import numpy as np, pandas as pd


def forces(d):
    frames = []
    for file in sorted(
        d.glob("postProcessing/loads/*/coefficient.dat"),
        key=lambda f: int(f.parent.name),
    ):
        t = file.read_text()
        assert "CmPitch" in t and "pitchAxis" in t
        frames.append(
            pd.DataFrame(
                np.loadtxt(file, usecols=(0, 1, 3, 5), ndmin=2),
                columns=["step", "Cd", "Cl", "Cm"],
            )
        )
    return pd.concat(frames).drop_duplicates("step", keep="last")
