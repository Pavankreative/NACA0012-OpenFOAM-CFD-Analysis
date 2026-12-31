"""Extract startup histories, wake samples and Courant maxima from transient runs."""
from process import *
from monitor_forces import forces


def analyze():
    summary = []
    snaps = []
    for name in ["T10", "T5"]:
        d = Path("cases") / name
        c = json.load(open(d / "case.json"))
        q = forces(d)
        text = (d / "solve.log").read_text()
        co = np.array(re.findall(r"Courant Number mean: (\S+) max: (\S+)", text), float)
        assert len(q) == round(0.004 / c["dt"])
        q["Co"] = co[-len(q) :, 1]
        for var in ["Ux", "Uy", "p", "omega", "k"]:
            seq = [
                re.findall(
                    "Solving for "
                    + var
                    + ", Initial residual = (.*?), Final residual = (.*?),",
                    t,
                )
                for t in re.split(r"^Time = ", text, flags=re.M)[1:]
            ]
            q[var] = [float(t[0][0]) if t else np.nan for t in seq]
            q[var + "_end"] = [float(t[-1][1]) if t else np.nan for t in seq]
        q.to_csv(f"results/{name}/startup.csv", index=False)
        summary.append(
            dict(
                case=name,
                dt=c["dt"],
                CoMax=q.Co.max(),
                steps=len(q),
                **{k + "End": q[k].iloc[-1] for k in ["Cd", "Cl", "Cm"]},
                **{k + "StartWindowSD": q[k].std() for k in ["Cd", "Cl", "Cm"]},
            )
        )
        for t in ["0.001", "0.002", "0.003", "0.004"]:
            g = np.load(d / "grid.npz")
            A = fields(d / t, c)
            s, _ = surface(g, d / t, c, A)
            rev = [
                r["x"]
                for r in crossings(s[s.side == "upper"])
                if r["event"] == "positive to negative"
                and r["persistent"]
                and r["x"] > 0.1
            ]
            v = wake(A, g, c).query("x==1.2")
            snaps.append(
                dict(
                    case=name,
                    time=t,
                    upperReversal=rev[0] if rev else np.nan,
                    minWakeSpeedRatio=v.u.min(),
                    atY=v.y.iloc[v.u.argmin()],
                )
            )
    pd.DataFrame(summary).to_csv("results/startup_summary.csv", index=False)
    pd.DataFrame(snaps).to_csv("results/transient_wake.csv", index=False)


if __name__ == "__main__":
    analyze()
