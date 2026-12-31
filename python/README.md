# Analysis modules

Use [study.py](../study.py) from the repository root. It copies the functional groups into a disposable scripts directory so that the validated sibling imports and relative paths remain intact. The original shell workflow and package checks target the paired archives. See the [execution guide](../docs/reproduction_guide.md) for prerequisites.

| Source | Inputs and operation |
|---|---|
| [mesh_quality_check.py](mesh_analysis/mesh_quality_check.py) | Run checkMesh and reject a failed mesh report. |
| [draw.py](plotting/draw.py) | Plot coefficients, surface profiles, grid detail, validation and histories from results and Phase I tables. |
| [render.sh](plotting/render.sh) | Run the original field export and ParaView state generation sequence. |
| [report.py](plotting/report.py) | Assemble study tables, PNG figures and research notes into the archival HTML and Markdown reports. |
| [snapshots.py](plotting/snapshots.py) | Export named native case fields to VTK and headless figures. |
| [states.py](plotting/states.py) | Save and reopen ParaView pipelines from VTK sources using pvpython. |
| [visual.py](plotting/visual.py) | Export field arrays and wall curves to legacy VTK and Matplotlib plots. |
| [extract_aerodynamic_coefficients.py](postprocessing/extract_aerodynamic_coefficients.py) | Derive case coefficients and profiles from a steady endpoint using the earlier per-case extractor. |
| [extract_boundary_layer.py](postprocessing/extract_boundary_layer.py) | Interpolate velocity along normals and integrate boundary-layer profiles. |
| [extract_skin_friction.py](postprocessing/extract_skin_friction.py) | Project wall stress onto tangents and bracket signed shear reversals. |
| [extract_surface_pressure.py](postprocessing/extract_surface_pressure.py) | Assemble surface coordinates, pressure coefficients and force components. |
| [extract_turbulence_data.py](postprocessing/extract_turbulence_data.py) | Parse OpenFOAM scalar and vector fields and derive normalized quantities. |
| [monitor_forces.py](postprocessing/monitor_forces.py) | Parse forceCoeffs time records into coefficient histories. |
| [monitor_residuals.py](postprocessing/monitor_residuals.py) | Extract residual and continuity histories from solver logs. |
| [process.py](postprocessing/process.py) | Combine native fields, solver records and mesh metrics into forces.csv and per-case results. |
| [unsteady.py](postprocessing/unsteady.py) | Extract startup histories, wake samples and Courant maxima from transient runs. |
| [generate_domain.py](preprocessing/generate_domain.py) | Map surface, wall-normal and downstream coordinates to the upper C-grid. |
| [generate_mesh.py](preprocessing/generate_mesh.py) | Convert mapped coordinates to a mirrored polyMesh and grid.npz. |
| [generate_openfoam_cases.py](preprocessing/generate_openfoam_cases.py) | Create the case directory and dictionaries from flow and mesh parameters. |
| [clean.sh](utilities/clean.sh) | Create an isolated Debian runtime from the three external packages and repeat six engineering runs. |
| [continue_runs.py](utilities/continue_runs.py) | Read the last steady window and extend selected cases from saved time directories. |
| [control.py](utilities/control.py) | Build expanded and wall-control cases from B inputs with mapped Phase I fields. |
| [master.sh](utilities/master.sh) | Coordinate the archival analysis or complete solve from a paired study environment. |
| [package.py](utilities/package.py) | Hash and compress an archival study working tree. |
| [resume_clean.sh](utilities/resume_clean.sh) | Continue isolated calculations against the same stopping rules. |
| [run.py](utilities/run.py) | Generate engineering cases, map warm starts where needed and execute simpleFoam. |
| [transient.py](utilities/transient.py) | Initialize two PIMPLE starts from Phase I B+16 and record transient fields. |
| [audit.py](validation/audit.py) | Reconstruct pressure and shear from native mesh owners and fields, then compare coefficients and convergence gates. |
| [compare_clean.py](validation/compare_clean.py) | Compare independent case folders with primary histories and write reproduction.csv. |
| [drag.py](validation/drag.py) | Integrate reference pressure and write the pressure projection diagnostic to drag_attribution.csv. |
| [grid_screen.py](validation/grid_screen.py) | Check orders on adjacent grid triples and write GCI eligibility and reasons. |
| [metrics.py](validation/metrics.py) | Match conditions, interpolate reference series and write errors, uncertainty and grid tables. |
| [refs.py](validation/refs.py) | Register the original reference files with publication and condition metadata. |
| [release_check.py](validation/release_check.py) | Check the full archival case outputs, source hashes, state paths and embedded report figures. |
| [validation_metrics.py](validation/validation_metrics.py) | Parse experimental zones and calculate the earlier comparison measures. |

[overview.py](plotting/overview.py) is a publication utility. It reads the B10 and D10 mapping parameters and writes the domain figure directly from the grid equations. Run it from the repository root.
