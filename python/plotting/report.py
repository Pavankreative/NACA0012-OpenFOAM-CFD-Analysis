"""Assemble study tables, PNG figures and research notes into the archival HTML and Markdown reports."""
from metrics import *
from pathlib import Path
import base64, html, re, json


def load(key):
    return pd.read_csv("results/" + key + ".csv")


z = load("forces").set_index("case")
m = load("mesh").set_index("case")
err = load("experimental_comparison")
exp = err[(err.source == "80") & err.case.isin(["B0", "B10", "B15"])]
drag = exp[exp.quantity == "Cd"].sort_values("angle")
att = load("drag_attribution").set_index("case")
grid = load("gci_results")
rep = load("reproduction")
chg = load("changes").set_index("case")
F = load("crossings")


def table(q):
    return (
        "<div>"
        + q.to_html(
            index=False, float_format=lambda x: f"{x:.6g}", na_rep="—", border=0
        )
        + "</div>"
    )


def subset(names, keys):
    return table(z.loc[names, keys.split()].reset_index())


def fmt(x):
    return f"{x:+.2f}%"


def save(key, t):
    Path("reports/" + key + ".md").write_text(t + "\n")


discussion = " ".join(
    f"At {r.angle:g}° the drag error changed from {fmt(r.priorPct)} to {fmt(r.relativePct)}."
    for r in drag.itertuples()
)
expanded = err[
    (err.source == "80") & err.case.isin(["D0", "D10", "D15"]) & (err.quantity == "Cd")
].sort_values("angle")
discussion = (
    "Signed drag error against the interpolated 80-grit series, from the original to the revised nominal grid. "
    + discussion
)
discussion += (
    " On the expanded grid the corresponding errors are "
    + ", ".join(fmt(v) for v in expanded.relativePct)
    + " in ascending angle order."
)
dc = z.loc["D15", "Cd"] - z.loc["B15", "Cd"]
dp = z.loc["D15", "Cdp"] - z.loc["B15", "Cdp"]
discussion += f" At 15° the expansion changed Cd by {dc:+.7f}. Pressure contributed {dp:+.7f} ({100*dp/dc:.1f}% of the change). Expanding the domain also changes wake resolution and stretching. This sensitivity cannot isolate the effect of boundary distance or establish the source of the tunnel discrepancy."
phys = """ The primary tunnel series is Ladson’s No. 80 grit sequence at Re = 6 million. TM 4074 describes strips on both sides at 5% chord, approximately 1% chord wide. The separate wraparound treatment is excluded. Interpolation is linear in incidence, within each series. Interpolated targets are derived values. The simulation uses a smooth fully turbulent sharp section. It omits the pre-trip laminar run, grit drag, finite span and compressible perturbations. The nominal Mach match is kinematic. Neither surface roughness nor transition is calibrated. The three grit choices bound a reference-selection sensitivity only. Pressure instrument accuracy cannot be used as a drag confidence interval."""
uncert = """Uncertainty remains separated by source. Last-100 peak-to-peak variation measures drift, not a sampling confidence interval. Grid and domain differences are sensitivity checks. Model spread also includes the difference in wall treatment. No input distributions were supplied. At fixed chord, d ln Re = d ln ρ + d ln U − d ln μ, and d ln q = d ln ρ + 2 d ln U. These are input sensitivities, not propagated aerodynamic uncertainty. A Monte Carlo interval without defensible distributions would create false precision."""
explain = """The measured tunnel series gives total drag. It cannot identify separate pressure and friction errors. As a numerical diagnostic only, integrate the published CFL3D SSTm Cp file over the analytic profile by segment trapezoids. Its published total minus this pressure integral is a remainder containing shear, sampling and geometry errors. Repeating the integral with reference pressure interpolated to our face centers estimates projection sensitivity. In particular, small leading-edge errors can change the streamwise projection of a much larger normal force. Near-tail terms in forces.csv integrate only x/c > 0.9 and depend on the gauge convention. They must not be interpreted as independent drag measurements."""
gridtext = """All three grids use the same continuous coordinate maps at 4°, with surface / radial / wake subdivisions (72,63,36), (96,84,48), (128,112,64). The characteristic spacing 1/√N has ratio 4/3. Wall spacing scales inversely with n before the exponential map. The realized first interval differs slightly from the derivative target. Observed order is log(|Δcoarse/Δfine|)/log(4/3) only for same-sign changes. A fourth coarser grid (56,49,28) supplies a second local order via the unequal-ratio power law. The screen requires positive orders on both triples, agreement within 0.5, neither above 2.5 for this nominally second-order momentum method, changes greater than summed tail ranges, and four passing endpoints. These exploratory screening thresholds were selected during analysis. Conditional GCI uses safety factor 1.25. There is no per-iteration Cp record. Do not extrapolate an oscillatory sequence or infer independence from a small difference. The last-window comparison and individual reasons are in gci_results.csv."""
repro = """The repeat used a new working tree, empty HOME at solver launch, fresh virtual environment, reinstalled Python packages and separately unpacked solver binaries. Only scripts, geometry code and dependencies entered the cold-start calculation. No primary flow field initialized the repeats. A common host kernel, architecture and compiler build remain shared. This measures same-platform reproducibility of campaign A and the 4° sequence. It does not independently reproduce B, the control runs or the transient study. Each comparison checks force histories, native endpoints and run lengths. Identical numerical histories can reproduce an inadequate solution."""
save(
    "mesh_convergence_report",
    "# Mesh convergence\n\n" + gridtext + "\n\n" + grid.to_string(index=False),
)
save(
    "validation_report",
    "# Condition matching and errors\n\n"
    + phys
    + "\n\n"
    + discussion
    + "\n\n"
    + uncert
    + "\n\n"
    + exp.to_string(index=False),
)
save(
    "drag_error_investigation",
    "# Drag investigation\n\n"
    + discussion
    + "\n\n"
    + explain
    + "\n\n"
    + att.to_string()
    + "\n\nChanges relative to the prior mesh\n\n"
    + chg.loc[["B0", "B10", "B15"]].to_string(),
)
save(
    "reproducibility_report",
    "# Independent working directory\n\n" + repro + "\n\n" + rep.to_string(index=False),
)
body = [
    """<!doctype html><html lang="en"><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>NACA 0012 • Phase II</title>
<style>body{max-width:1120px;margin:auto;background:#fafbf9;color:#173344;font:17px/1.55 system-ui;padding:3vw}header{background:#10364a;color:white;padding:4%;border-top:7px solid #24a998}h1{font-size:clamp(26px,4vw,48px);line-height:1.13;letter-spacing:-.03em}h2{border-top:2px solid #168271;margin-top:2em;padding-top:.6em}p{max-width:94ch}div{overflow:auto}table{font-size:13px;width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}th,td{text-align:right;padding:6px;border-bottom:1px solid #cdd9d9}th{background:#17435b;color:white}tr:nth-child(even){background:#ebf3f0}figure{margin:1.4em 0;break-inside:avoid}img{width:100%;display:block}figcaption{font-size:14px;color:#48606a}pre{font:15px/1.6 system-ui;white-space:pre-wrap;overflow-wrap:anywhere}strong{color:#97451f}@media print{body{font-size:10pt}table{font-size:7pt}h2{break-after:avoid}img{max-height:75vh;object-fit:contain}}</style>
<header>COMPUTATIONAL AERODYNAMICS &nbsp; • &nbsp; PHASE II &nbsp; / &nbsp; 31 DEC 2026<h1>Numerical investigation and experimental validation of the NACA 0012 airfoil using OpenFOAM</h1>Grid convergence, drag prediction, turbulence modelling and reproducibility</header>"""
]


def h(t):
    body.append("<h2>" + t + "</h2>")


def p(t):
    body.append("<p>" + t + "</p>")


def fig(k, t):
    data = base64.b64encode(Path("reports/" + k + ".png").read_bytes()).decode()
    body.append(
        '<figure><img alt="'
        + html.escape(t)
        + '" src="data:image/png;base64,'
        + data
        + '"><figcaption>'
        + t
        + "</figcaption></figure>"
    )


h("01   Abstract and engineering decision")
p(
    "<strong>Class B. Research-grade numerical investigation with documented limitations.</strong> The steady data support technical review. Mesh independence and statistically stationary transient loads remain unresolved."
)
p(discussion)
p(
    f"""Of {sum(z.regime=='steady')} steady study cases, {z.passed.sum()} met the preregistered numerical checks. The transient runs cover only 0.12 chord transit times each. <strong>Hold publication as a validated predictive model.</strong> The most consequential remaining error is at high incidence. There is no demonstrated stall angle. The comparisons below retain unresolved endpoints for diagnosis only. Values in rows marked False do not represent accepted steady coefficients."""
)
h("02   Objectives and forensic findings")
p(
    "The study asks whether load bookkeeping, wall resolution, outer boundaries or model choice explain the Phase I drag error. A second question is whether a fresh installation repeats the engineering results. The historical baseline consists of twelve angles. This upgrade reruns four representative angles and carries the other points forward under their original label."
)
p(
    "The original 25 native steady cases reproduce their integrated loads within 6.45 × 10⁻¹³. C10 and V15 failed convergence. Their alternate starts were retained separately. All original manifest hashes were checked. The first upgrade pilot failed aspect ratio and wake orthogonality. The revised map distributes the outer wake laterally. Two enlarged-domain meshes also required more wake intervals. Failed checks and the transition capability probe remain under logs. See audit/technical_audit_report.md."
)
h("03   Evidence and physical conditions")
p(phys)
p(
    "TMR emphasizes wake and trailing-edge resolution in the numerical analysis case. Its published CFL3D SSTm and SA calculations on a 897 × 257 grid use a vortex correction at lift. These are numerical references only. Gregory & O’Reilly’s digitized upper pressures are compared at Re = 2.88 million using the original G runs. The Mach 0.3 Ladson pressure series is excluded. The NACA 8-foot tunnel transition study measured local friction at Re = 10 million, so those data are unsuitable for direct comparison here. None of these sources validates the complete boundary layer at our engineering conditions."
)
p(
    "The TMR sharp profile uses ξ = 1.008930411365 x/c and y/c = ±0.6(0.2969√ξ − 0.126ξ − 0.3516ξ² + 0.2843ξ³ − 0.1015ξ⁴)/1.008930411365. The maximum thickness is 0.11897208 c at x/c = 0.297173. A 12,299-point corrected-coordinate check gives a maximum mismatch of 1.27 × 10⁻¹¹ c. The same section is used throughout to isolate numerical effects. The exact tunnel trailing-edge machining remains a mismatch risk."
)
p(
    "A uses c = 1 m, ρ = 1.225 kg/m³, μ = 1.7894 × 10⁻⁵ Pa s, U = 30 m/s, q = 551.25 Pa and Re = 2,053,761. B sets U = 51 m/s and ν = 8.5 × 10⁻⁶ m²/s, giving q = 1593.1125 Pa at the same density. At assumed sound speed 340 m/s the nominal Mach numbers are 0.0882 and 0.15. B starts from side-specific inverse-distance interpolation of four nearby owner-center proxies from V0, V10 and M15. The continuity projection then corrects the interpolated flow. Controls use the same parent where applicable."
)
h("04   Equations, closures and boundaries")
p(
    "The equations are ∇·U = 0 and ∂U/∂t + ∇·(UU) = −∇p* + ∇·[(ν+νt)(∇U+∇Uᵀ)]. The kinematic pressure includes the isotropic turbulence term. SST transports k and ω. In schematic material form Dk/Dt = Pk − β*ωk + diffusion and Dω/Dt = production − βω² + diffusion + blended cross diffusion. The eddy viscosity is limited by strain. Blending reduces sensitivity to free-stream ω while retaining near-wall k–ω behavior. This does not model a trip."
)
p(
    "SST prescribes k = 1.5(0.001U)² and ω = 5 s⁻¹ at inflow, a near-zero k wall value of 10⁻¹² m²/s², omegaWallFunction and nutLowReWallFunction. K10 restores kqRWallFunction. The Spalart–Allmaras control transports modified viscosity with shear production, diffusion and wall-distance destruction, νt = ν̃ fᵥ₁. It sets ν̃∞ = 3ν and ν̃wall = 0. No k or ω is solved in SA. The executable selected kOmegaSSTLM but required ReThetat. The available trip location does not determine its transported onset or intermittency inputs. No transition prediction is claimed."
)
p(
    "Each mirrored C-grid has empty span 0.01 m, no slip at the section and zero normal pressure gradient there. Outer inflow follows (cos α, sin α), with zero-gradient velocity at outflow and exit gauge p* = 0. The bc control uses the freestream switch instead of inletOutlet and can be algebraically equivalent. Bounded linear upwind momentum uses cell-limited gradients. Turbulence uses bounded upwind. The scheme control switches momentum to first-order upwind. Steady equations use consistent SIMPLE, GAMG pressure, limited Laplacian correction, relaxation p/U/k/ω of 0.3/0.7/0.65/0.65. SA uses the default equation relaxation. SAr explicitly relaxes the transported variable to 0.65. Use SAr for model comparisons and retain both histories."
)
h("05   Mesh family and wall resolution")
p(gridtext)
p(
    "x/c = 0.95 sin²(πu/2) + 0.05 u² for uniform u. Trailing-edge clustering increases relative to Phase I. Exponential radial and wake maps use common endpoint derivatives. Wake rays fan downstream. Nominal R = 20 or 40 sets the nose distance and the centerline outlet at 1+R. Lateral limits flare to approximately ±1.32R at the downstream corners. The wider cases also alter wake distribution and radial stretching, so they bound a combined domain and remeshing effect."
)
p(
    "For target y+ = 1 the flat-plate estimate Cf = 0.0592 Re⁻¹ᐟ⁵ gives a full first height 2ν/(U√(Cf/2)) of 24.2 μm in A and 9.23 μm in B. The A medium derivative scale is 0.78 of that value. The B scale is 1.48 to limit aspect ratio. The wall factor 0.22 + 0.78 sin πu concentrates spacing at both ends and relaxes away from the wall. The wall control increases nominal spacing by 50%. Measured y+ takes precedence over the design."
)
fig("grids", "Leading and trailing edges. Zoomed views preserve physical proportions.")
fig("quality", "Mesh quality from checkMesh and mapped first-layer spacing in metres.")
body.append(
    table(
        m.loc[
            ["extra", "coarse", "A4", "fine", "wide", "B10", "D10"],
            [
                "cells",
                "AR",
                "skew",
                "angleMax",
                "minV",
                "maxV",
                "LE",
                "TE",
                "wake",
                "layers20mm",
            ],
        ].reset_index()
    )
)
p(
    "LE, TE and wake denote first, last and first downstream segment lengths in m. layers20mm counts upstream-ray intervals inside 20 mm. The full radial block is graded, without a discrete inflation interface. Mesh.csv also lists the actual depth. The maximum aspect ratio is high even on accepted grids."
)
body.append(
    subset(
        ["coarse", "A4", "fine", "A10", "A15", "B0", "B10", "B15", "wall"],
        "yMean y95 yMax below1",
    )
)
p(
    "below1 is the fraction of wall faces with y+ ≤ 1, without area weighting. A global average can conceal a local exceedance. The fine-grid and matched-flow results remain subject to the wall-model limitations."
)
h("06   Verification and force decomposition")
p(
    "The last 100 steps must have initial residuals below 10⁻⁴ for both velocity components, pressure and all solved turbulence variables, global continuity below 10⁻⁷ in magnitude and ranges below 0.001, 0.0001 and 0.0003 in lift, drag and pitch. Final net absolute flux divided by inflow must be below 10⁻⁶. Step continuity is checked independently. SIMPLE iteration is not physical time."
)
p(
    "Independent surface integration sums p* S − wallShearStress |S| over native owner faces with area vector S outward from fluid. Normalize by ½U² × 0.01 m², project on (cos α, sin α) and (−sin α, cos α) and compute nose-up moment about quarter chord using −z. The force object now requests the same sign. Cp = 2p*/U² and Cf = −2τkin·t/U² with t toward increasing x on each side. Density cancels for coefficients. Dimensional wall shear equals q Cf."
)
p(
    f"Maximum load discrepancy across new saved endpoints is {z.error.max():.3g}. Agreement verifies integration, independently of physical accuracy."
)
body.append(
    subset(
        z[z.regime == "steady"].index, "passed Cl Cd Cm LD Cdp Cdv rangeCl rangeCd flux"
    )
)
fig(
    "history",
    "History examples. Load plots omit the first 100 iterations for readability. CSV files retain them.",
)
body.append(table(grid))
p(
    "A blank GCI indicates insufficient support. A declining local Cp difference cannot establish a global error bound. No persistent common aft crossing appears on the 4° sequence."
)
h("07   Aerodynamic response, wake and separation")
fig(
    "polar",
    "Engineering Reynolds number. Lines trace the twelve prior runs. Diamonds show four fresh solutions. Cdp and Cdv denote pressure and viscous contributions.",
)
fig(
    "wall",
    "Surface distributions at the four repeated angles. Negative friction at the forward pressure side includes stagnation-point migration.",
)
p(
    "A candidate separation requires a positive-to-negative tangential shear crossing, with three consecutive faces of consistent sign on either side. The bracket gives sampling resolution, not an error distribution. Short near-tail sign changes are retained in the database but are insufficient to establish reattachment."
)
body.append(table(F[(F.x > 0.1) & F.persistent]))
fig(
    "wake",
    "Streamwise velocity normalized by inlet speed at four wake stations. Fixed transverse coordinates mix wake displacement and deficit.",
)
fig(
    "profiles",
    "Upper-side velocity and turbulence at 4°. Tangential and normal speeds are in m/s, k in m²/s², ω in s⁻¹ and νt in m²/s.",
)
p(
    "At each station an analytic surface normal samples interpolated cell-center fields to 0.06 c. Ue is the largest tangential speed on this segment. δ99 is the first point above 99% Ue. Integrating 1−u/Ue and (u/Ue)(1−u/Ue) from no slip through δ99 gives truncated displacement and momentum thickness. H = δ*/θ. Missing, reversed, late-crossing or strongly varying outer profiles are rejected. In adverse gradients these are edge proxies, not unique layer boundaries."
)
body.append(table(load("layers").query('case=="A4"')))
h("08   Validation and drag attribution")
fig(
    "experiment",
    "Direct test observations are symbols. Simulation comparisons use the 80-grit series at Reynolds number six million.",
)
body.append(table(exp))
body.append(table(err[(err.source == "80") & err.case.isin(["D0", "D10", "D15"])]))
body.append(
    table(
        load("validation_metrics").query(
            'case=="B passing only" or case=="D passing only" or case.str.startswith("I_")',
            engine="python",
        )
    )
)
fig(
    "gregory",
    "Reprocessed Phase I pressure comparison at Re = 2.88 million. Endpoints outside the CFD sample range are excluded.",
)
p(
    "The pointwise comparison uses linear interpolation at the digitized abscissae and equal weights. Reported experimental pressure scores refer to G0 and G10 only. CFD pressure errors against CFL3D are separate code-to-code statistics. Near-zero lift relative errors are undefined for practical use and omitted."
)
fig(
    "tunnel",
    "New validation cases. Compare the leading-edge suction, adverse recovery and shear reversal. No direct measured wall shear is implied.",
)
p(explain)
body.append(table(att.reset_index()))
p(
    "For each row, the pressure gap and the remainder gap sum to the total gap against published CFD. The difference between full-curve and face-center quadrature indicates the scale of sampling bias. Negative aft pressure contributions can reflect pressure recovery. Neither diagnostic substitutes for measured component loads."
)
body.append(
    table(chg.loc[["B0", "B10", "B15", "A0", "A4", "A10", "A15"]].reset_index())
)
p(
    "Each difference above is Phase II minus the named Phase I parent. The revised family changes the wall prescription, cell placement, resolution and wake spreading together. Only paired controls can isolate a single change."
)
h("09   Sensitivities and uncertainty")
fig(
    "controls",
    "4° controls at engineering conditions. Teal indicates a passed iteration gate. Orange endpoints are unresolved.",
)
fig(
    "models",
    "Surface response to closure, spacing and first-order convection. The SA case solves one modified viscosity equation.",
)
fig(
    "domain",
    "At 10° and Re = 6 million, K10 restores the earlier wall k condition and D10 increases the domain with added wake intervals.",
)
for one, two, what in [
    ("A4", "wide", "Doubling the outer scale at 4°"),
    ("B10", "D10", "Doubling it at the 10° validation point"),
    ("B10", "K10", "Restoring the k wall function"),
    ("A4", "wall", "Increasing the near-wall spacing"),
    ("A4", "scheme", "Using first-order momentum convection"),
    ("A4", "SAr", "Switching to Spalart–Allmaras"),
    ("A4", "bc", "Changing the far velocity condition"),
]:
    q = z.loc[two]
    r = z.loc[one]
    p(
        f"{what} changes Cd by {100*(q.Cd/r.Cd-1):+.2f}% and Cl by {q.Cl-r.Cl:+.5f}. The pressure and viscous drag increments are {q.Cdp-r.Cdp:+.6f} and {q.Cdv-r.Cdv:+.6f}."
        + (
            ""
            if q.passed and r.passed
            else " Diagnostic only. At least one endpoint failed convergence."
        )
    )
p(uncert)
h("10   Native field evidence")
for k, cap in [
    ("A4_Pa", "Gauge pressure (Pa)."),
    ("A4_Cp", "Pressure coefficient on the engineering grid."),
    ("A4_vectors", "Velocity vectors superimposed on speed (m/s)."),
    ("A4_streamlines", "Streamlines from the final velocity field."),
    ("A4_vorticity", "Spanwise vorticity (1/s). Display clips to ±180."),
    ("A4_k", "Turbulent kinetic energy (m²/s²)."),
    ("A4_nut", "Eddy viscosity (m²/s)."),
    (
        "B15_streamlines",
        "Validation 15° case. Separation is assessed separately from signed shear.",
    ),
    ("T5_streamwise", "Streamwise speed at 0.004 seconds, a transient snapshot."),
]:
    fig(k, cap)
p(
    "The planar renderings use the Agg-compatible Matplotlib workflow with cell-center interpolation, an analytic body mask and percentile display limits. Only raw fields enter the quantitative results. State files were rebuilt and tested for nonempty reader and filter outputs. The loaded ParaView views were not visually inspected through an X display."
)
h("11   Transient startup at 16°")
p(
    "To isolate startup from the previous drifting initial condition, both calculations start at the original B+16 iteration 4000. This is the original grid and original k wall treatment. Two outer and two pressure corrections use implicit backward differencing. The 10 and 5 μs steps halve the earlier increments to reduce peak Courant number. The common 4 ms end time is twice the original duration. No physical fluctuation or mean is estimated from this short record."
)
fig(
    "startup",
    "Raw coefficient histories and maximum Courant number. A finite-window standard deviation quantifies startup variation only.",
)
body.append(table(load("startup_summary")))
body.append(table(load("transient_wake")))
p(
    "At fixed time increments of 1 ms the table records the first persistent upper reversal aft of 10% chord and the minimum normalized streamwise velocity at x/c = 1.2. There is insufficient duration to separate transients from coherent oscillations. No shedding frequency, time-averaged separation point, stall angle or resolved turbulence spectrum is supported."
)
duration = float(
    re.findall("ExecutionTime = ([0-9.]+)", Path("cases/T5/solve.log").read_text())[-1]
)
p(
    f"At 5 μs a 20-transit screening calculation needs about 133,334 steps per angle. The observed CPU cost of {duration:.1f} seconds per 800 steps implies about {duration/800*133334/3600:.1f} CPU hours per case at comparable cost. A finer step, more cycles and spanwise resolution would require further resources."
)
h("12   Independent repetition and release")
p(repro)
body.append(
    table(
        rep[
            [
                "case",
                "primary",
                "clean",
                "initialMatch",
                "maxHistory",
                "dCl",
                "dCd",
                "dCm",
                "replicated",
            ]
        ]
    )
)
p(
    "Reproduction and numerical acceptance are separate. See the paired histories and hashes in reproduction. The root README gives the commands. The independent input copies were created before later analysis edits. The comparison uses the saved histories and independently integrated final fields."
)
p(
    "The evidence supports a reproducible low-speed force comparison over the tested conditions, subject to the iteration flags. Higher-angle drag remains sensitive to discretization and closure. Priority follow-up work includes another refined grid at matched Reynolds number, a circulation-corrected outer boundary, documented transition inputs, and longer transient calculations with independent averaging windows. Do not use this package as a certified performance polar."
)
h("13   Sources and appendices")
body.append("<pre>" + html.escape(Path("reports/literature.md").read_text()) + "</pre>")
body.append(
    "<pre>" + html.escape(Path("release_audit/acceptance.md").read_text()) + "</pre>"
)
Path("NACA0012_Phase_II.html").write_text("".join(body) + "</html>")
