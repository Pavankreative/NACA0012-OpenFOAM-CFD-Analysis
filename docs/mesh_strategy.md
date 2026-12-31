# Mesh design and comparison

A modified cosine distribution places nodes near the leading edge and the sharp tail. Exponential radial and downstream mappings control spacing. The [coordinate map](../python/preprocessing/generate_domain.py) supplies one half of the grid. The [mesh writer](../python/preprocessing/generate_mesh.py) mirrors the geometry and shares topological nodes. Each grid has 2j(n + k) cells.

| ID | Surface n | Radial j | Wake k | Cells |
|---|---:|---:|---:|---:|
| extra | 56 | 49 | 28 | 8,232 |
| coarse | 72 | 63 | 36 | 13,608 |
| A4 | 96 | 84 | 48 | 24,192 |
| fine | 128 | 112 | 64 | 43,008 |

The last three spacing ratios based on inverse square root of cell count give two steps of 4/3. The additional coarse level checks the stability of the observed order. Wall distance parameters describe the mapping derivative. Use actual cell dimensions and y+ to judge the realized resolution.

B10 and D10 retain 144 surface and 126 radial subdivisions. The wake changes from 72 to 80 and the outer scale from 20 to 40 chords. The resulting stretching changes too. A controlled follow-up should hold the inner grid and downstream spacing fixed when moving the outer boundary.

![Aspect ratio, nonorthogonality, skew and minimum height](../assets/figures/mesh_sensitivity.png)

See the [mesh table](../results/mesh.csv) and [convergence assessment](../reports/mesh_convergence_report.md).
