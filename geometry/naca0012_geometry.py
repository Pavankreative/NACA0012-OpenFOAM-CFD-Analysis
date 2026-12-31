import numpy as np


def y(x):
    z = np.asarray(x) * 1.008930411365
    return (
        0.6
        * (
            0.2969 * np.sqrt(z)
            - 0.126 * z
            - 0.3516 * z**2
            + 0.2843 * z**3
            - 0.1015 * z**4
        )
        / 1.008930411365
    )


def points(n=501, c=1):
    x = (1 - np.cos(np.linspace(0, np.pi, n))) / 2
    return c * np.array([x, y(x), -y(x)]).T


if __name__ == "__main__":
    import matplotlib.pyplot as plt

    a = points()
    np.savetxt(
        "geometry/naca0012_coordinates.csv",
        a,
        delimiter=",",
        header="x,upper,lower",
        comments="",
    )
    plt.figure(figsize=(10, 2.6))
    plt.plot(a[:, 0], a[:, 1:])
    plt.axis("equal")
    plt.xlabel("x / c")
    plt.ylabel("y / c")
    plt.tight_layout()
    plt.savefig("geometry/naca0012_geometry.png", dpi=180)
