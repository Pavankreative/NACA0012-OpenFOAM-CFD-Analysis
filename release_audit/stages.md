# Stage record

This index groups work by objective. The run logs preserve retries and diagnostic failures.

1. Verified the original manifest and reconstructed steady loads. See audit/verified and audit/technical_audit_report.md.
2. Retained the verified load convention. Checked nose-up moment sign, inflow and wall treatment. See audit, logs/pilotAudit and results/forces.csv.
3. Built four related grids. The order and drift checks prevent an independence claim. See results/mesh.csv and results/gci_results.csv.
4. Recomputed four engineering points. Preserved the other original points in Phase I. See logs/main, logs/extensions and results/changes.csv.
5. Compared nominal and expanded geometries and a wall control. See logs/retryWide, logs/controls, logs/D10, logs/expanded and results/drag_attribution.csv. Earlier interrupted runs are superseded by checked endpoints.
6. Retained the failed SA case and the successful relaxed variant separately. Transition probe did not yield a validated setup. Two short PIMPLE runs test startup. See logs/relaxed, logs/transition_probe and logs/transient.
7. Compared interpolated tunnel targets by series. See reference_data, results/experimental_comparison.csv and results/uncertainty_analysis.csv.
8. Exercised the analysis and automation tests. See logs/tests and scripts/master.sh.
9. Reloaded visualization pipelines and checked data. See logs/visual and logs/moreVisual. Graphical inspection in ParaView remains open.
10. Repeated six calculations in a clean directory on this host. See logs/clean, logs/repCheck and results/reproduction.csv.
11. Regenerated the HTML and checked native data, sources and embedded images. See logs/final and release_audit/acceptance.md. SHA256_RELEASE.txt records the packaged files.
