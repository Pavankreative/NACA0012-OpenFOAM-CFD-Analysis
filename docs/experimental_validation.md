# Matching the tunnel data

The primary series is the first zone of the [TMR Ladson extract](../data/experimental/original/CLCD_Ladson_expdata.dat). The source is C. L. Ladson, *Effects of Independent Variation of Mach and Reynolds Numbers on the Low-Speed Aerodynamic Characteristics of the NACA 0012 Airfoil Section*, [NASA TM 4074](https://ntrs.nasa.gov/citations/19880019495), 1988. The Langley Low-Turbulence Pressure Tunnel measurements were tripped with No. 80 grit at 5% chord on both surfaces. CFD uses smooth fully turbulent walls.

Interpolate linearly between bracketing incidences at fixed Reynolds number and grit. The resulting targets are derived values. Keep the 120- and 180-grit alternatives separate. Their spread measures reference selection sensitivity. A pressure transducer specification cannot supply an integrated drag confidence interval.

| Incidence | Interpolated drag | Nominal B | Expanded D |
|---:|---:|---:|---:|
| 0° | 0.008092 | 0.007585 | 0.007592 |
| 10° | 0.011910 | 0.013149 | 0.012455 |
| 15° | 0.018313 | 0.023848 | 0.022488 |

The Gregory and O’Reilly pressure comparison uses the earlier G0 and G10 runs at Re = 2.88 million. CFL3D provides numerical comparison data only. See [source register](../data/experimental/source_register.csv), [pointwise data](../results/pointwise.csv) and [errors](../results/validation_metrics.csv).
