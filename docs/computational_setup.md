# Flow and solver definitions

The [register](../openfoam/README.md) links each run to its settings. In each folder, constant/transportProperties sets the kinematic viscosity, constant/turbulenceProperties selects the closure, system/controlDict defines the solver and force axes, and system/fvSchemes and fvSolution define operators and tolerances. To inspect the mapped 0 directory use the preparation command in the [guide](reproduction_guide.md).

## Steady cases

A4 starts with uniform velocity (29.92692, 2.09269, 0) m/s and zero gauge pressure. The nominal turbulence inlet sets k = 0.00135 m²/s² at 30 m/s or 0.0039015 m²/s² at 51 m/s. The standard SST wall uses k = 10⁻¹² m²/s², omegaWallFunction and nutLowReWallFunction. Pressure has zero normal gradient on the foil and far patch. The far velocity switches to the specified freestream on inflow. The downstream velocity has zero normal gradient.

The consistent SIMPLE loop uses GAMG pressure tolerance 10⁻⁹ and symmetric Gauss–Seidel smoothing for momentum and turbulence at 10⁻¹⁰. Relative tolerances are 0.05. Pressure, velocity and SST transport relaxation factors are 0.3, 0.7 and 0.65. Momentum gradients are cell limited. The Laplacian and normal gradients use limited corrections of 0.5. These linear equation settings differ from the whole-run gates.

- **bc** substitutes a freestream velocity boundary. **scheme** uses first-order upwind for momentum.
- **SA** transports nuTilda with zero wall value. **SAr** adds 0.65 relaxation to that equation. Passive SST files do not change the selected closure.
- **B, D and K** use mapped starting fields at the corresponding angle. K10 restores kqRWallFunction. The [mapping code](../python/utilities/run.py) uses four neighbouring centers on each half-grid.
- **T10 and T5** inherit the Phase I B+16 fields and mesh including its kqR treatment. Backward PIMPLE uses two outer and two pressure correctors, zero nonorthogonal correctors and zero final relative tolerances. The final smooth solve uses 10⁻⁹. Both end at 0.004 s. The inherited uniform metadata belongs to the original start.

Inspect the [A4 discretization](../openfoam/baseline/A4/system/fvSchemes), [steady tolerances](../openfoam/baseline/A4/system/fvSolution) and [transient tolerances](../openfoam/transient/T5/system/fvSolution) directly.
