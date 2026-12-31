# Why the drag response matters

At 15° the nominal and expanded cases predict nearly the same lift, 1.48497 and 1.48439. Their drag differs by 0.001360. The pressure contribution drops by 0.001335 and the viscous contribution by 0.0000245. Most of the computed change therefore comes from pressure projection. Only total experimental drag is available for this comparison. The decomposition cannot identify the experimental error in each term.

At 10° the nominal prediction falls from 0.013149 to 0.012455 on expansion. Restoring kqR alone in K10 raises the nominal result by approximately 0.0000173. These two sensitivities motivate a controlled wake study before attributing the discrepancy to turbulence modelling.

![Wall-condition and domain comparisons](../assets/figures/domain_sensitivity.png)

At 4° the relaxed SA run produces about 8.5% more drag than SST. The wall formulation also differs. Treat that difference as a configuration sensitivity. The rejected SA endpoint is retained in [forces.csv](../results/forces.csv).

![SST and SA plus wall and scheme controls](../assets/figures/turbulence_model_comparison.png)

The startup step count doubles from 400 to 800 and the maximum Courant number falls from 1.929 to 0.964. The short records show the response to initialization. Neither gives a time-converged separation location.

![Startup forces and Courant number](../assets/figures/transient_startup.png)

See the [drag investigation](../reports/drag_error_investigation.md) and [uncertainty table](../results/uncertainty_analysis.csv).
