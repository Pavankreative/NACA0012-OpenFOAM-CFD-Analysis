# Publication verification

All 1,367 archive entries matched their extracted counterparts. The archived Phase II report is byte-identical. The inventory links each moved file to its original digest. Module docstrings describe the retained operations. Study inputs, reference extracts and result CSVs keep the original values. The empty historical repCheck log is retained for provenance.

The preparation workflow restored 23 sets of 0, constant and system files including the pilot. Every original file in those sets matched byte for byte. All 13 tests passed with the restored pilot fixture. The plots workflow reproduced the experimental comparison and pressure attribution CSV files exactly. ParaView 5.13.2 reloaded 23 states with nonempty data after unpacking. No GUI inspection is claimed.

A separate publication check ran checkMesh and 1,200 simpleFoam iterations on A4 using OpenFOAM v1912. Both the surface data and the full history matched the archived files. This is one same-host check of the checkout workflow, separate from the six historical repeats. The remaining case solutions were preserved from Phase II.

| A4 artifact | SHA-256 |
|---|---|
| history.csv | f5f4be77881c4a44528d67e2448286a0d05452d02610019466c7d86e2b4fdf57 |
| surface.csv | 47bea1bedcd846dcd8abf3a5f32c91934c5470c437b40ec86cac64714323d04b |

The [limitations](../docs/limitations.md) remain in force. The publication status is Class B.
