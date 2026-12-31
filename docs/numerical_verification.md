# Numerical verification

The original [audit](../audit/technical_audit_report.md) records 1,634 integrity checks and independently reconstructs loads for 25 steady calculations. The largest absolute coefficient difference was 6.45 × 10⁻¹³. The C10 and V15 endpoints failed the original convergence checks. Neither supplies the primary 15° reference, which uses M15.

The [thresholds](../configuration.txt) apply jointly. Inspect every iteration for gaps, then check the last 100 for residual, continuity and force variation. Finally evaluate the signed open-boundary flux imbalance relative to inflow. In Phase II only SA failed among 20 steady cases. The two transient rows are excluded from this denominator.

![Force histories and residuals](../assets/figures/residual_convergence.png)

At 4°, successive drag increments on the three finest meshes are 0.00004572 and 0.00004617. They grow slightly, giving a negative fitted order. The coarsest point reverses direction. Lift and moment orders near three also fail the study's exploratory order screen. The [screen](../python/validation/grid_screen.py) tests adjacent triples, iteration ranges, order stability and positive order. Blank [GCI entries](../results/gci_results.csv) mean insufficient evidence.

The [repetition table](../results/reproduction.csv) addresses same-host repeatability. A checksum verifies bytes, an iteration gate measures solver stability, and a comparison with observations assesses physical fidelity. Each answers a separate question.
