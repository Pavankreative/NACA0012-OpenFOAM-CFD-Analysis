Decision framework • See results/forces.csv for separate per-case status.
Geometry — VERIFIED. Closed analytical profile and reference comparison.
Physical setup — VERIFIED WITH LIMITATIONS. Nominal Mach only and smooth wall.
Mesh quality — VERIFIED. Accepted meshes pass default checks. Rejected attempts retained separately.
Near-wall resolution — VERIFIED WITH LIMITATIONS. Review y+ tails by case, especially at six million.
Solver execution — VERIFIED. Native fields, dictionaries and logs.
Force calculation — VERIFIED. Independent face-area integration, force histories and unit tests.
Convergence — VERIFIED WITH LIMITATIONS. Only passing endpoints support steady comparisons.
Grid convergence — PARTIALLY VERIFIED. Four grids at one incidence. Drag has no confirmed asymptotic region.
Drag accuracy — PARTIALLY VERIFIED. Quantified biases remain at high incidence.
Pressure validation — VERIFIED WITH LIMITATIONS. The experimental comparison reuses the original Reynolds-matched pressure cases. Other comparisons are numerical.
Separation — PARTIALLY VERIFIED. Sign changes with sampling brackets, no independent high-incidence refinement study.
Turbulence modelling — VERIFIED WITH LIMITATIONS. Two RANS closures but no measured transition inputs.
Transient analysis — NOT VERIFIED for physical averages or spectra. Both startup calculations executed.
Uncertainty — PARTIALLY VERIFIED. Separated sensitivity measures, no combined confidence interval.
Automation — VERIFIED WITH LIMITATIONS. Tested case creation and data checks. The entire campaign was not independently rerun.
ParaView — VERIFIED WITH LIMITATIONS. Pipeline reload plus separate headless field renders. No ParaView screenshot inspection.
Reproducibility — VERIFIED WITH LIMITATIONS. Six fresh calculations on the same host.
Reporting — VERIFIED. Quantitative tables generated from CSV, original sources retained.

B. Research-grade numerical investigation with documented limitations.

Release for technical review of the steady results. Hold predictive validation and publication.
The original force normalization survived independent reconstruction. The larger errors were
sensitive to surface resolution, the external domain and wake treatment. The high-angle
bias remains material. A further independently refined farfield and wake, trip-matched
measurements and long stationary histories would be needed for stronger claims.
