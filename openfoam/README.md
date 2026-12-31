# Case register

Each ID links to the native dictionaries. The three counts are surface, radial and wake subdivisions per half-grid. R is the nominal outer scale in chords. Use the corresponding ID with the [preparation command](../docs/reproduction_guide.md). Exact solver tolerances, boundary types and field values belong to each case. A warm start uses the matching lossless initial field pack.

| Case | α (°) | Re | Solver | Closure | n / j / k | R | Start | End iteration or s |
|---|---:|---:|---|---|---|---:|---|---:|
| [A0](baseline/A0) | 0 | 2053761 | simpleFoam | SST | 96 / 84 / 48 | 20 | Uniform | 950 |
| [A10](baseline/A10) | 10 | 2053761 | simpleFoam | SST | 96 / 84 / 48 | 20 | Uniform | 1800 |
| [A15](baseline/A15) | 15 | 2053761 | simpleFoam | SST | 96 / 84 / 48 | 20 | Uniform | 4200 |
| [A4](baseline/A4) | 4 | 2053761 | simpleFoam | SST | 96 / 84 / 48 | 20 | Uniform | 1200 |
| [pilot](baseline/pilot) | 4 | 2053761 | simpleFoam | SST | 72 / 63 / 36 | 20 | Uniform | 30 |
| [bc](controls/bc) | 4 | 2053761 | simpleFoam | SST | 96 / 84 / 48 | 20 | Uniform | 1200 |
| [scheme](controls/scheme) | 4 | 2053761 | simpleFoam | SST | 96 / 84 / 48 | 20 | Uniform | 1200 |
| [D0](domain_study/D0) | 0 | 6000000 | simpleFoam | SST | 144 / 126 / 80 | 40 | V0 | 1200 |
| [D10](domain_study/D10) | 10 | 6000000 | simpleFoam | SST | 144 / 126 / 80 | 40 | V10 | 1200 |
| [D15](domain_study/D15) | 15 | 6000000 | simpleFoam | SST | 144 / 126 / 80 | 40 | M15 | 1200 |
| [wide](domain_study/wide) | 4 | 2053761 | simpleFoam | SST | 96 / 84 / 54 | 40 | Uniform | 1300 |
| [coarse](mesh_study/coarse) | 4 | 2053761 | simpleFoam | SST | 72 / 63 / 36 | 20 | Uniform | 1000 |
| [extra](mesh_study/extra) | 4 | 2053761 | simpleFoam | SST | 56 / 49 / 28 | 20 | Uniform | 950 |
| [fine](mesh_study/fine) | 4 | 2053761 | simpleFoam | SST | 128 / 112 / 64 | 20 | Uniform | 1800 |
| [wall](mesh_study/wall) | 4 | 2053761 | simpleFoam | SST | 96 / 84 / 48 | 20 | Uniform | 1200 |
| [T10](transient/T10) | 16 | 2053761 | pimpleFoam | SST | 88 / 60 / 36 | 20 | B+16 at 4000 | 0.004 |
| [T5](transient/T5) | 16 | 2053761 | pimpleFoam | SST | 88 / 60 / 36 | 20 | B+16 at 4000 | 0.004 |
| [SA](turbulence_models/SA) | 4 | 2053761 | simpleFoam | SA | 96 / 84 / 48 | 20 | Uniform | 2500 |
| [SAr](turbulence_models/SAr) | 4 | 2053761 | simpleFoam | SA | 96 / 84 / 48 | 20 | Uniform | 1700 |
| [B0](validation/B0) | 0 | 6000000 | simpleFoam | SST | 144 / 126 / 72 | 20 | V0 | 1500 |
| [B10](validation/B10) | 10 | 6000000 | simpleFoam | SST | 144 / 126 / 72 | 20 | V10 | 1900 |
| [B15](validation/B15) | 15 | 6000000 | simpleFoam | SST | 144 / 126 / 72 | 20 | M15 | 2400 |
| [K10](validation/K10) | 10 | 6000000 | simpleFoam | SST | 144 / 126 / 72 | 20 | V10 | 1200 |

See [solver settings](../docs/computational_setup.md) and [all outcomes](../results/forces.csv). Pilot is a test fixture. SA failed its steady checks. T5 and T10 are startup records. The full histories preserve continuation segments. A single uninterrupted run to the terminal iteration can differ from the original restart sequence.
