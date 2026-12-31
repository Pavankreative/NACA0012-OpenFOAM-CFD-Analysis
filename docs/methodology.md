# From field values to coefficients

The section stays fixed and the inlet vector rotates. For incidence α the drag direction is (cos α, sin α) and the lift direction is (−sin α, cos α). Each foil boundary face contributes its owner's kinematic pressure times the outward fluid area vector, less the reported wall traction times face area. Density cancels against the dynamic pressure normalization. A separate cross product about quarter chord gives the moment.

The [native integration](../python/validation/audit.py) follows mesh labels and owner indices. The [surface extractor](../python/postprocessing/extract_surface_pressure.py) works from the ordered section. Compare their force components with forceCoeffs before interpreting a polar. A consistent force sum can still come from a biased pressure field.

The profiles use local tangents and outward normals. An interpolated change in signed shear brackets a possible reversal. Sampling near the sharp tail and a steady closure limit its interpretation. The [crossings](../results/crossings.csv) and [layer metrics](../results/layers.csv) retain the case identifier for comparison with the underlying surface profiles.
