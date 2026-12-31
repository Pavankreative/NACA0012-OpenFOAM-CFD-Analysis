# NACA 0012 Airfoil — Computational Fluid Dynamics Analysis Using OpenFOAM

01　/　**Pavan Kumar Karsinapu**　 /　 Independent computational aerodynamics research　 /　 **Class B**

[![A4 pressure coefficient and streamlines around the sharp trailing-edge section](assets/animations/naca0012_hero_3d.gif)](assets/animations/naca0012_hero_3d.mp4)

*A4 at 4° incidence. The camera rotates around the 0.01 m computational slice. Moving markers trace steady, two-dimensional streamlines.*

[4K film](assets/animations/naca0012_hero_3d.mp4)　·　[WebM](assets/animations/naca0012_hero_3d.webm)　·　[8K still](assets/animations/naca0012_hero_3d_8k_master.png)

[Methodology](docs/methodology.md)　 /　 [Results](results/forces.csv)　 /　 [Python](python/README.md)　 /　 [Cases](openfoam/README.md)　 /　 [Full report](reports/NACA0012_Phase_II.html)

## 02　The drag question

At 15° incidence, two calculations gave almost identical lift coefficients, **1.48497** and **1.48439**. Their drag coefficients differed by **0.00136**. Which part of the force changed, and can the difference be traced to the grid?

This independent investigation uses OpenFOAM to solve flow around a symmetric section. Python generates the mesh, reconstructs surface forces and checks the computed loads against tunnel measurements. ParaView preserves the field views. The comparison identifies a pressure-force change and leaves its physical cause open.

## 03　Research snapshot

| Parameter | Study conditions |
|---|---|
| Section | NACA 0012 · sharp trailing edge · 1 m chord |
| Engineering cases | Re ≈ 2.054 million · 30 m/s |
| Experimental comparison | Re = 6 million · 51 m/s |
| Steady closures | k–ω SST and Spalart–Allmaras |
| Solvers | OpenFOAM v1912 · simpleFoam and pimpleFoam |
| Analysis and inspection | Python 3.12.16 · ParaView 5.13.2 |

## 04　From geometry to computed flow

The opening film shows the A4 mesh at its calculated proportions. Color represents the pressure coefficient in the fluid. The dot marks the quarter-chord. The sharp-edged profile reaches 11.897% thickness at 29.72% chord. See the [visual verification](docs/visual_verification.md) for the geometry, force checks and full-range B15 plots.

### Steady CFD fields

[![A4 steady velocity vectors integrated into streamline paths at four degrees](assets/animations/streamlines.gif)](assets/showcase/streamlines.png)

*A4 · 4° · Re 2.054 million. Highlights show direction along steady streamlines. Their speed has no physical time scale.*

| Velocity magnitude · m/s | Gauge pressure · Pa |
|:---:|:---:|
| [![A4 velocity magnitude with cell values shown on a fixed scale](assets/animations/velocity.gif)](assets/showcase/velocity.png) | [![A4 static pressure relative to exit gauge pressure](assets/animations/pressure.gif)](assets/showcase/pressure.png) |

*Both views use the same A4 cells and section coordinates. The moving edge reveals a fixed solution. Select either panel for the full 4K field.*

[![B15 wind-axis velocity in the downstream wake at 15 degrees](assets/animations/wake.gif)](assets/showcase/wake.png)

*B15 · 15° · Re 6 million. The velocity deficit follows the inclined wake downstream. This view uses the nominal domain.*

[Surface pressure reveal](assets/animations/cp_B15.gif) · [All scientific plates](assets/showcase/) · [Data and rendering methods](assets/README.md)

## 05　Computational domain and mesh

[![Nominal and expanded domain boundaries, alongside the B10 near-field grid](assets/showcase/domain.png)](docs/mesh_strategy.md)

The outer scale increased from 20 to 40 chords. Surface and radial subdivisions stayed at 144 and 126. The wake count increased from 72 to 80, changing the stretching as well. The comparison cannot isolate a farfield effect.

![A4 leading-edge and trailing-edge grid lines at equal scales](assets/showcase/detail.png)

*A4 · 24,192 cells. The close-ups show every grid line. The [four-grid sequence](assets/figures/computational_mesh.png) compares 8,232 through 43,008 cells at 4°.*

## 06　Aerodynamic response

![Lift, drag and quarter-chord moment on four steady SST calculations](assets/showcase/response.png)

At 4° the revised grid gave lift, drag and moment coefficients of 0.42487, 0.010198 and 0.003936. The relaxed Spalart–Allmaras run gave 0.011066 drag. The comparison also changes wall treatment. The original SA run failed the steady acceptance checks.

[Closure comparison](assets/showcase/closures.png) · [Surface profiles](results/A4/surface.csv) · [Force histories](results/A4/history.csv)

[![Common-scale upper and lower pressure coefficient curves at zero, ten and fifteen degrees](assets/animations/angle_of_attack_comparison.gif)](assets/showcase/cp_B15.png)

*Separate B-series solutions on a common inverted pressure axis. The display switches directly between computed surface samples from [0°](assets/showcase/cp_B0.png), [10°](assets/showcase/cp_B10.png) and [15°](assets/showcase/cp_B15.png).*

## 07　Experimental comparison

![Ladson drag targets and signed errors for the three configurations](assets/showcase/experiment.png)

Signed error is 100 times the difference between CFD and interpolated experimental drag, divided by experimental drag.

| AoA | Original error | Revised mesh | Expanded domain |
|---:|---:|---:|---:|
| 0° | −6.46% | −6.27% | −6.17% |
| 10° | +14.35% | +10.40% | +4.57% |
| 15° | +38.04% | +30.23% | +22.80% |

The absolute discrepancy fell by about **68% at 10°** and **40% at 15°** from the original to the expanded case. At 15°, pressure contributed approximately 98.2% of the computed drag change from B15 to D15. Viscous drag supplied the balance. Outer distance, wake count and stretching changed together, so the result cannot isolate a farfield effect.

C. L. Ladson’s [NASA TM 4074 (1988)](https://ntrs.nasa.gov/citations/19880019495) used 80-grit transition strips on both surfaces at x/c = 0.05 for the selected series. Smooth fully turbulent CFD omits the upstream laminar run and grit roughness. This mismatch limits the comparison.

[Experimental data](data/experimental/original/CLCD_Ladson_expdata.dat) · [Matched errors](results/experimental_comparison.csv) · [Validation method](docs/experimental_validation.md) · [Results and discussion](docs/results_and_discussion.md)

![Computed pressure and viscous drag contributions for B15 and D15](assets/showcase/decomposition.png)

*One drag count equals 0.0001 in drag coefficient. The pressure and viscous components come from the numerical solution. The tunnel reference supplies total drag.*

## 08　Numerical verification

| Evidence | Interpretation |
|---|---|
| 1,634 original manifest entries verified | File integrity |
| Maximum reconstructed coefficient discrepancy 6.45 × 10⁻¹³ | Independent force accounting |
| 13/13 Python tests passed | Tested implementation behaviour |
| 19/20 steady cases accepted | Complete histories and final 100 iterations met the specified numerical thresholds |
| Four grids and two closures investigated | Discretization and model sensitivity |
| Two transient startup calculations | Step sizes of 10 and 5 μs at 16° |
| Six same-host clean-environment repetitions | Matching histories under the tested conditions |
| 23 ParaView states reloaded | Programmatic pipeline and data checks |

Acceptance requires maximum initial residual below 10⁻⁴, absolute global continuity error below 10⁻⁷, endpoint net flux ratio below 10⁻⁶ and final-window peak-to-peak lift, drag and moment below 0.001, 0.0001 and 0.0003 respectively.

![Steady A4 residuals and four-grid drag sequence](assets/showcase/verification.png)

*Residuals decrease while the last two drag increments fail to shrink. Iterative convergence alone cannot establish spatial convergence or experimental validity.*

[Acceptance tests](docs/numerical_verification.md) · [Repetition records](results/reproduction.csv) · [Grid assessment](reports/mesh_convergence_report.md)

## 09　Numerical method

| Operating condition | Engineering study | Tunnel comparison |
|---|---:|---:|
| Freestream speed | 30 m/s | 51 m/s |
| Kinematic viscosity | 1.46073469 × 10⁻⁵ m²/s | 8.5 × 10⁻⁶ m²/s |
| Reynolds number | 2,053,761 | 6,000,000 |
| Nominal Mach number using 340 m/s | 0.088 | 0.150 |

The calculations assume incompressible, Newtonian flow with a fully turbulent closure. Mach number describes a speed ratio only. The solver does not represent density changes or the tunnel trip strips. Reference density is 1.225 kg/m³.

The nominal velocity field uses no slip on the foil, inletOutlet at the far patch, zero normal gradient at the exit and a fixed zero exit pressure. Steady simpleFoam uses consistent SIMPLE, bounded linear upwind momentum convection and upwind turbulence transport. The pimpleFoam starts use backward time differencing. See [boundary conditions and solver settings](docs/computational_setup.md) for exceptions.

### Reference quantities

$$
Re=\frac{\rho U_\infty c}{\mu}=\frac{U_\infty c}{\nu},\qquad q_\infty=\frac{1}{2}\rho U_\infty^2
$$

$$
C_L=\frac{L}{q_\infty S},\qquad C_D=\frac{D}{q_\infty S},\qquad C_M=\frac{M}{q_\infty S c}
$$

Here S is chord times modelled span. Lift acts normal to the incoming flow and drag acts along it. The moment is taken about (0.25, 0, 0.005) m.

1. Evaluate the profile, construct the C-grid and wake, write polyMesh and check cell quality.
2. Assign velocity, viscosity, pressure reference, wall conditions and turbulence closure. Select a uniform or mapped starting field.
3. Run the solver and record residuals, continuity, flux balance, forces and wall quantities.
4. Integrate pressure and wall shear independently. Extract surface, boundary-layer and wake profiles with Python.
5. Inspect field data through ParaView pipelines. Compare matched measurements, screen grid convergence and interpret the remaining sensitivity.

[Methodology](docs/methodology.md) · [Mesh strategy](docs/mesh_strategy.md) · [Numerical checks](docs/numerical_verification.md)

<details>
<summary>Inspect the simulation matrix and controls</summary>

| IDs | Incidence | Purpose |
|---|---|---|
| A0, A4, A10, A15 | 0°, 4°, 10°, 15° | Engineering Reynolds number, steady SST |
| extra, coarse, A4, fine | 4° | Four related meshes, A4 counted once |
| wall, scheme, bc, wide | 4° | Wall spacing, momentum scheme, far velocity condition and domain controls |
| SA, SAr | 4° | Spalart–Allmaras with two relaxation settings |
| B0, B10, B15 | 0°, 10°, 15° | Re = 6 million, nominal outer scale 20 chords |
| D0, D10, D15 | 0°, 10°, 15° | Re = 6 million, expanded scale 40 chords and revised wake |
| K10 | 10° | Turbulence wall-condition control at Re = 6 million |
| T10, T5 | 16° | Engineering Reynolds number, transient SST startup at 10 and 5 μs |

The short pilot is a unit-test fixture outside the 22 study cases. The original signed-angle series is retained in [Phase I coefficients](data/phase1/results/coefficients.csv).

</details>

## 10　Limits on interpretation

- **Spatial accuracy** — Mesh independence remains open. The refinement sequence does not support a reliable GCI. Near-wall resolution needs further investigation.
- **High incidence** — D15 overpredicts drag by 22.8%. The outer domain and wake mesh changed together. Smooth walls omit the tunnel transition strips.
- **Unsteady flow** — Each 16° startup covers only 0.12 chord transits. The records cannot establish stationary averages, spectra or stall.
- **Reproduction** — The same-host checks do not establish cross-platform repeatability. ParaView pipelines were checked programmatically. GUI inspection remains outstanding.

[Limitations register](docs/limitations.md) · [Uncertainty analysis](results/uncertainty_analysis.csv)

## 11　Repository architecture

| Directory | Contents |
|---|---|
| [geometry](geometry/) · [openfoam](openfoam/) | Coordinates, meshing inputs, case dictionaries and startup fields |
| [python](python/) · [tests](tests/) | Engineering modules and native pilot fixture |
| [data](data/) · [results](results/) | Reference inputs, legacy comparison points, histories and processed tables |
| [Visual gallery](assets/README.md) · [paraview](paraview/) | Plots, saved states and compressed VTK data |
| [logs](logs/) · [audit](audit/) · [release_audit](release_audit/) | Run records, inventory, provenance and acceptance |
| [reports](reports/) · [docs](docs/) | Original report and research guides |

See the [directory tree and storage policy](docs/file_structure.md) for the distinction between this checkout and the original archives.

## 12　Reproduce the study

The analysis environment used Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, pandas 2.2.3 and Matplotlib 3.10.8. OpenFOAM v1912 is required for solving. ParaView 5.13.2 is optional for state inspection. No solver is needed to inspect the HTML, run the pilot tests or regenerate the comparison plots.

From a fresh checkout on Linux, run the following commands. The launcher protects prior work by requiring a fresh work directory.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
sha256sum -c SHA256SUMS
python study.py test
mv work work-tests
python study.py plots
```

The plots appear under `work/reports`. For a fresh solver run, choose a case from the [case register](openfoam/README.md) and follow the [tested A4 workflow](docs/reproduction_guide.md). The full archival campaign requires additional Phase I inputs. The [technical report](reports/NACA0012_Phase_II.html) is self-contained. Download the raw HTML and open it locally.

The [visualization workflow](assets/README.md) uses additional tools for rendering only. The original [scientific figures](assets/figures/) and technical report remain unchanged.

## 13　Research status and next steps

**Class B — Research-grade numerical investigation with documented limitations.**

The results support methodology review and further investigation. The remaining drag bias and unresolved grid sensitivity limit predictive use.

1. Refine the near-wall and trailing-edge regions at matched validation conditions.
2. Vary farfield distance and wake resolution independently.
3. Represent transition and trip roughness using documented inputs.
4. Extend transient runs through startup and statistically stationary sampling.
5. Seek independent validation and cross-platform repetition.
6. Inspect the saved views interactively in ParaView.

## 14　Author and citation

Pavan Kumar Karsinapu · Independent researcher · [Pavankreative](https://github.com/Pavankreative)

Use [CITATION.cff](CITATION.cff) and identify the commit used. Cite the [original experimental and numerical sources](data/experimental/source_register.csv) separately. No explicit open-source license has been granted. Third-party material remains subject to its original terms.
