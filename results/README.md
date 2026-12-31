# Reading the aerodynamic database

Start with [forces.csv](forces.csv). One row identifies a study calculation. Filter steady rows by passed before using a coefficient. The pilot is excluded. The two transient records have a separate [startup summary](startup_summary.csv). The [mesh table](mesh.csv) and [original-to-revised differences](changes.csv) use the same case keys.

- Cl, Cd and Cm are dimensionless. LD is lift divided by drag. Suffixes p and v denote pressure and viscous contributions. The aft terms cover x/c above 0.9 and depend on pressure gauge.
- Surface files contain side, x/c, y/c, pressure coefficient, signed skin friction, shear in Pa and y+. Profiles contain wall-normal samples. Wake velocities are normalized by freestream speed. Missing SST quantities in SA data are intentional.
- Each case includes metadata and checksums for the historical run. The [A4 history](A4/history.csv) illustrates residual, continuity and load monitoring. Check [reproduction.csv](reproduction.csv) for the six independent comparisons.
- [Validation errors](experimental_comparison.csv) retain signed differences by source. A missing relative error near zero avoids a misleading ratio. [Pressure diagnostics](drag_attribution.csv) use integrated numerical reference pressure. The remainder also includes sampling effects.
