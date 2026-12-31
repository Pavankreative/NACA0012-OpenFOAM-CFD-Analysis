# Reproduction guide

The [HTML report](../reports/NACA0012_Phase_II.html) opens offline. Use GitHub's raw download. The [case register](../openfoam/README.md) and [results guide](../results/README.md) explain the IDs. Always start in the repository root. Use a new checkout or move the previous work directory to a unique name before test, plots or prepare. Those operations stop if work exists. Restore logs and states into a fresh area to avoid replacing earlier extracted files.

## Python analysis

Follow the [environment instructions](../README.md) for Python 3.12.16. The launcher builds an isolated working layout. The tests reconstruct the pilot mesh and read the supplied 30-iteration fixture. The plots command rebuilds coordinate arrays, recomputes reference errors, screens the grid and redraws the comparisons. It needs neither native final fields nor a running solver. The published field images were made separately from native outputs.

The standalone domain plot uses the coordinate mapping. Run it at the root with the activated Python environment. The PNG is written in the current directory.

```bash
MPLBACKEND=Agg python python/plotting/overview.py
```

## One solver case

Use an activated OpenFOAM v1912 installation. The study used Linux x86-64, double precision, 32-bit labels and the 200626 patch. For the same isolated package layout, place the Debian packages one directory above the checkout as listed in [packages.sha256](../logs/packages.sha256). The required versions are openfoam and libopenfoam 1912.200626-1+b1 and libstdc++6 12.2.0-14+deb12u1. Binaries are external. In a fresh directory structure use the following Bash setup, or keep your own activated v1912 environment.

```bash
sha256sum -c logs/packages.sha256
for pkg in ../openfoam.1.deb ../libopenfoam.1.deb ../std.deb; do
    dpkg-deb -x "$pkg" ../foam1
done
export FOAMLIB="$PWD/../foam1/usr/lib"
export PATH="$PWD/../foam1/usr/bin:$PATH"
export LD_LIBRARY_PATH="$FOAMLIB/x86_64-linux-gnu:$FOAMLIB"
export WM_PROJECT_DIR="$PWD/../foam1/usr/share/openfoam" WM_PROJECT_VERSION=v1912
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 UCX_VFS_ENABLE=n
```

Run the following commands from a checkout without work. Inspect check.log for Mesh OK before continuing. Preparation restores the initial fields and builds the grid. The solver runs only after its explicit invocation.

```bash
python study.py prepare A4
cd work/cases/A4
checkMesh >check.log
grep 'Mesh OK' check.log
simpleFoam >solve.log
cd ../..
PYTHONPATH=$PWD:$PWD/scripts python -c "from process import evaluate;from pathlib import Path;evaluate(Path('cases/A4'))"
cmp results/A4/history.csv ../results/A4/history.csv
cmp results/A4/surface.csv ../results/A4/surface.csv
```

Both comparisons returned equality in the publication check. Byte equality may change with compiler, platform or floating-point environment. Compare the last 100 iterations and the coefficients if it does. See [numerical verification](numerical_verification.md).

For another ID, substitute it consistently in the path and preparation command. T5 and T10 use pimpleFoam and the transient postprocessor, outside the steady example. Each prepared B, D or K case includes the original mapped initial fields. T5 shares the identical T10 start. A single solve to the terminal iteration need not match interrupted and restarted calculations.

## Historical campaign and storage

Run `python study.py logs` to inspect archived steady, startup and repeated histories under work/records. See the [state guide](../paraview/README.md) for VTK data. The historical master script expects both original archives, upstream grids, scripts in one directory, additional Debian packages and raw native time folders. This checkout does not supply the entire historical environment. Use the launcher for the supported operations. Never run the archival process or packaging scripts against the publication root. Native time folders are regenerated locally by solving. The [original audit](../audit/technical_audit_report.md) and [inventory](../audit/inventory.csv) preserve the input lineage.
