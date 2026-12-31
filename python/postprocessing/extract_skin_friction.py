"""Project wall stress onto tangents and bracket signed shear reversals."""
from extract_turbulence_data import read
import numpy as np


def friction(f, t, U):
    stress = -read(f / "wallShearStress", "foil")[:, :2]
    return stress, (stress * t).sum(axis=1) * 2 / U**2, read(f / "yPlus", "foil")


def crossings(s):
    x = s.x.to_numpy()
    v = s.Cf.to_numpy()
    events = []
    for i in np.where(v[:-1] * v[1:] < 0)[0]:
        events.append(
            dict(
                side=s.side.iloc[0],
                x=x[i] - v[i] * (x[i + 1] - x[i]) / (v[i + 1] - v[i]),
                left=x[i],
                right=x[i + 1],
                event="positive to negative" if v[i] > 0 else "negative to positive",
                persistent=bool(
                    i >= 2
                    and i + 3 < len(v)
                    and np.all(v[i - 2 : i + 1] * v[i] > 0)
                    and np.all(v[i + 1 : i + 4] * v[i] < 0)
                ),
            )
        )
    return events
