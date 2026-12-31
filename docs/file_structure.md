# File layout and provenance

```text
.
├── assets/figures        selected field images and quantitative comparisons
├── audit                 original audit, source checksums and inventory
├── data
│   ├── experimental      original reference extracts and source register
│   └── phase1            earlier coefficients and Gregory comparison surfaces
├── geometry              analytic definition, validation and coordinates
├── openfoam              baseline, controls, mesh_study, domain_study,
│                         turbulence_models, validation, transient, initial
├── python                preprocessing, mesh_analysis, postprocessing,
│                         validation, plotting, utilities
├── results               summary CSV files and records by case ID
├── paraview              state files, compressed VTK pairs and pipeline check
├── logs                  original solver and reproduction records
├── reports               self-contained HTML and supporting analyses
├── release_audit         historical assessment and publication checks
├── tests                 engineering tests and pilot fields
└── docs                  methodology, verification and usage
```

The original ZIP remains the authoritative archival record. Its 1,367 entries matched the extracted source. The [inventory](../audit/inventory.csv) records source bytes, SHA-256, purpose and disposition. An exclamation mark separates a compressed container from its internal path. Local entries remain in the original archive. The [Phase II manifest](../audit/Phase_II.sha256) applies to that original layout. [SHA256SUMS](../SHA256SUMS) applies to all tracked publication files except itself.

Case IDs and the flat results hierarchy preserve the keys used by the analysis modules. Python files were grouped by purpose and supplied with module descriptions. The launcher reconstructs the earlier directory layout in work. The research functions and numeric tables are unchanged. Earlier report and stage references describe the archival layout. The new README, guides, citation, launcher, domain plot, publication checks and integrity manifest document this distribution. The initial Git README remains in history.

Lossless per-case packs preserve large mapped initial fields. VTK pairs are stored once per view source. Raw force history and solver logs are compressed by regime. Machine paths, process IDs and host identifiers were removed from archived run logs. Their source checksums refer to the unredacted originals. Mesh coordinates are rebuilt from the stored parameters except for the inherited transient grid. Full native final volumes, intermediate times, redundant figures, external HTML pages, the external benchmark grid and installation files stay outside Git. No LFS client is required.
