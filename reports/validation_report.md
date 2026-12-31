# Condition matching and errors

 The primary tunnel series is Ladson’s No. 80 grit sequence at Re = 6 million. TM 4074 describes strips on both sides at 5% chord, approximately 1% chord wide. The separate wraparound treatment is excluded. Interpolation is linear in incidence, within each series. Interpolated targets are derived values. The simulation uses a smooth fully turbulent sharp section. It omits the pre-trip laminar run, grit drag, finite span and compressible perturbations. The nominal Mach match is kinematic. Neither surface roughness nor transition is calibrated. The three grit choices bound a reference-selection sensitivity only. Pressure instrument accuracy cannot be used as a drag confidence interval.

Signed drag error against the interpolated 80-grit series, from the original to the revised nominal grid. At 0° the drag error changed from -6.46% to -6.27%. At 10° the drag error changed from +14.35% to +10.40%. At 15° the drag error changed from +38.04% to +30.23%. On the expanded grid the corresponding errors are -6.17%, +4.57%, +22.80% in ascending angle order. At 15° the expansion changed Cd by -0.0013597. Pressure contributed -0.0013352 (98.2% of the change). Expanding the domain also changes wake resolution and stretching. This sensitivity cannot isolate the effect of boundary distance or establish the source of the tunnel discrepancy.

Uncertainty remains separated by source. Last-100 peak-to-peak variation measures drift, not a sampling confidence interval. Grid and domain differences are sensitivity checks. Model spread also includes the difference in wall treatment. No input distributions were supplied. At fixed chord, d ln Re = d ln ρ + d ln U − d ln μ, and d ln q = d ln ρ + 2 d ln U. These are input sensitivities, not propagated aerodynamic uncertainty. A Monte Carlo interval without defensible distributions would create false precision.

case  passed  angle source                       kind quantity         value    target     error  relativePct  priorPct
  B0    True      0     80 experimental interpolation       Cl -3.433331e-07 -0.007240  0.007240          NaN       NaN
  B0    True      0     80 experimental interpolation       Cd  7.584676e-03  0.008092 -0.000507    -6.265588 -6.455475
 B10    True     10     80 experimental interpolation       Cl  1.058612e+00  1.058608  0.000004     0.000400 -0.215691
 B10    True     10     80 experimental interpolation       Cd  1.314900e-02  0.011910  0.001239    10.398914 14.350181
 B15    True     15     80 experimental interpolation       Cl  1.484966e+00  1.493800 -0.008834    -0.591348 -1.550744
 B15    True     15     80 experimental interpolation       Cd  2.384772e-02  0.018312  0.005535    30.226484 38.041778
