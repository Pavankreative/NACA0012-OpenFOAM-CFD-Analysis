# NACA 0012 Airfoil — Computational Fluid Dynamics Analysis Using OpenFOAM

**Research status: Class B — Research-grade numerical investigation with documented limitations.**

An independent engineering study led by [Pavan Kumar Karsinapu](https://github.com/Pavankreative). The central question is why a simulation can reproduce the lift of a symmetric airfoil reasonably well while overpredicting drag at high incidence. OpenFOAM supplies the flow solutions. Python builds the grids, checks convergence, reconstructs forces and compares the results with experiments. ParaView states preserve the field views.

At 10° and Re = 6 million, the signed drag discrepancy fell from **+14.35% to +4.57%** across the configurations studied. At 15° it remained **+22.80%**. The numerical change was concentrated in the pressure force. Its physical cause remains open.

[Full report](reports/NACA0012_Phase_II.html) · [Case register](openfoam/README.md) · [Force table](results/forces.csv) · [Reproduction guide](docs/reproduction_guide.md) · [Limitations](docs/limitations.md)

![Comparison of reference, original, revised and expanded-domain lift and drag](assets/figures/experimental_validation.png)

*The lines connect the three computed incidences. The markers show the Ladson 80-grit series. Interpolation is restricted to the experimental range.*

## Objectives and geometry

The study measures lift, drag and quarter-chord moment, checks iterative convergence and spatial refinement, compares SST with Spalart–Allmaras, and examines how domain size and wake resolution influence drag. Two startup tests explore the time-step response at 16°.

| Airfoil section | Nominal and expanded grids |
|---|---|
| ![Sharp trailing edge geometry](assets/figures/airfoil_geometry.png) | ![B10 and D10 outer boundaries with sampled B10 grid](assets/figures/computational_domain.png) |

The TMR sharp trailing-edge definition is symmetric about the chord. Each cell spans the 0.01 m extrusion once. Empty front and back patches impose a two-dimensional flow. The chord is 1 m and the reference area is 0.01 m². The quarter-chord moment uses the negative spanwise axis for nose-up pitch.

![Leading and trailing edge grids at four resolutions](assets/figures/computational_mesh.png)

*The four 4° grids cluster points around the nose, wall and trailing edge. The finest mesh has 43,008 cells. Grid independence remains unresolved.*

## Computational setup

| Operating condition | Engineering study | Tunnel comparison |
|---|---:|---:|
| Freestream speed | 30 m/s | 51 m/s |
| Kinematic viscosity | 1.46073469 × 10⁻⁵ m²/s | 8.5 × 10⁻⁶ m²/s |
| Reynolds number | 2,053,761 | 6,000,000 |
| Nominal Mach number using 340 m/s | 0.088 | 0.150 |

The calculations assume incompressible, Newtonian flow with a fully turbulent closure. Mach number describes a speed ratio only. The solver does not represent density changes or the tunnel trip strips. Reference density is 1.225 kg/m³.

The nominal velocity field uses no slip on the foil, inletOutlet at the far patch, zero normal gradient at the exit and a fixed zero exit pressure. Steady simpleFoam uses consistent SIMPLE, bounded linear upwind momentum convection and upwind turbulence transport. The pimpleFoam starts use backward time differencing. See [boundary conditions and solver settings](docs/computational_setup.md) for exceptions.

## Method and reference quantities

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

## Simulation matrix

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

## Flow fields and forces

| Speed at 15° | Pressure at 15° |
|---|---|
| ![B15 speed](assets/figures/velocity_magnitude.png) | ![B15 gauge pressure](assets/figures/pressure_distribution.png) |
| **Wake profiles** | **Engineering coefficients** |
| ![Normalized downstream profiles](assets/figures/wake_visualization.png) | ![Lift, drag, moment, efficiency and force components](assets/figures/aerodynamic_coefficients.png) |

*The B15 fields are from the nominal domain. The lower row compares downstream profiles and the original engineering sweep with four revised calculations. The images are Python plots of the solver data. [ParaView states](paraview/README.md) are available separately.*

At 4°, A4 gave lift 0.42487, drag 0.010198 and moment 0.003936 in coefficient form. SAr gave drag 0.011066. The first SA calculation failed the acceptance checks. Its endpoint remains available for diagnosis.

## Experimental comparison

Signed error is 100 times the difference between CFD and interpolated experimental drag, divided by experimental drag.

| AoA | Original error | Revised mesh | Expanded domain |
|---:|---:|---:|---:|
| 0° | −6.46% | −6.27% | −6.17% |
| 10° | +14.35% | +10.40% | +4.57% |
| 15° | +38.04% | +30.23% | +22.80% |

The absolute discrepancy fell by about **68% at 10°** and **40% at 15°** from the original to the expanded case. At 15°, pressure contributed approximately 98.2% of the computed drag change from B15 to D15. Viscous drag supplied the balance. Outer distance, wake count and stretching changed together, so the result cannot isolate a farfield effect.

C. L. Ladson’s [NASA TM 4074 (1988)](https://ntrs.nasa.gov/citations/19880019495) used 80-grit transition strips on both surfaces at x/c = 0.05 for the selected series. Smooth fully turbulent CFD omits the upstream laminar run and grit roughness. This mismatch limits the comparison.

[Experimental data](data/experimental/original/CLCD_Ladson_expdata.dat) · [Matched errors](results/experimental_comparison.csv) · [Validation method](docs/experimental_validation.md) · [Results and discussion](docs/results_and_discussion.md)

## Verification and limitations

| Evidence | Interpretation |
|---|---|
| 1,634 original manifest entries verified | File integrity |
| Maximum reconstructed coefficient discrepancy 6.45 × 10⁻¹³ | Independent force accounting |
| 13/13 Python tests passed | Tested implementation behaviour |
| 19/20 steady cases accepted | Complete histories and final 100 iterations met the specified numerical thresholds |
| Four grids and two closures investigated | Discretization and model sensitivity |
| Six same-host clean-environment repetitions | Matching histories under the tested conditions |
| 23 ParaView states reloaded | Programmatic pipeline and data checks |

Acceptance requires maximum initial residual below 10⁻⁴, absolute global continuity error below 10⁻⁷, endpoint net flux ratio below 10⁻⁶ and final-window peak-to-peak lift, drag and moment below 0.001, 0.0001 and 0.0003 respectively.

**Limits on use.** Mesh independence has not been demonstrated. No reliable GCI is reported. Near-wall resolution requires further study. Drag remains 22.8% high at 15°, and the trip mismatch and coupled grid changes remain unresolved. Both transient records span only 0.12 chord transits. They cannot establish stationary means, spectra or stall. Cross-platform reproduction and ParaView GUI inspection remain outstanding.

The evidence supports technical review, engineering portfolios, CFD methodology discussions, collaboration and further numerical investigation. Predictive validation remains open.

## Repository guide

| Directory | Contents |
|---|---|
| [geometry](geometry/) · [openfoam](openfoam/) | Coordinates, meshing inputs, case dictionaries and startup fields |
| [python](python/) · [tests](tests/) | Engineering modules and native pilot fixture |
| [data](data/) · [results](results/) | Reference inputs, legacy comparison points, histories and processed tables |
| [assets/figures](assets/figures/) · [paraview](paraview/) | Plots, saved states and compressed VTK data |
| [logs](logs/) · [audit](audit/) · [release_audit](release_audit/) | Run records, inventory, provenance and acceptance |
| [reports](reports/) · [docs](docs/) | Original report and research guides |

See the [directory tree and storage policy](docs/file_structure.md) for the distinction between this checkout and the original archives.

## Installation and reproduction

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

## Next investigations

1. Refine the near-wall and trailing-edge regions at matched validation conditions.
2. Vary farfield distance and wake resolution independently.
3. Represent transition and trip roughness using documented inputs.
4. Extend transient runs through startup and statistically stationary sampling.
5. Seek independent validation and cross-platform repetition.
6. Inspect the saved views interactively in ParaView.

## Author, citation and rights

Pavan Kumar Karsinapu · Independent researcher · [Pavankreative](https://github.com/Pavankreative)

Use [CITATION.cff](CITATION.cff) and identify the commit used. Cite the [original experimental and numerical sources](data/experimental/source_register.csv) separately. No explicit open-source license has been granted. Third-party material remains subject to its original terms.
