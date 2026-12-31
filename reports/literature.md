[1] C. L. Ladson, NASA TM 4074 (1988). Effects of Independent Variation of Mach and Reynolds Numbers on the Low-Speed Aerodynamic Characteristics of the NACA 0012 Airfoil Section. Langley Low-Turbulence Pressure Tunnel. See Accuracy and Tests and Procedures. Transducer accuracy refers to a stated operating range, not the propagated accuracy of a wake-survey integral. The three TMR grit files are zones of one extract. 
https://ntrs.nasa.gov/citations/19880019495

[2] N. Gregory and C. L. O’Reilly, R&M 3726 (1970). Low-Speed Aerodynamic Characteristics of NACA 0012 Aerofoil Sections, including the Effects of Upper-Surface Roughness Simulation Hoar Frost. TMR's digitized file gives 2.88 million. The Ladson team's higher Mach data are not mixed into the score. The excluded file comes from C. L. Ladson, A. S. Hill and W. G. Johnson, Jr., NASA TM 100526 (1987).
https://tmbwg.github.io/turbmodels/naca0012_val.html
https://ntrs.nasa.gov/citations/19880009181

[3] Turbulence Modeling Resource, 2D NACA 0012 validation and numerical analysis. The extended, rescaled geometry removes a finite rear face. Numerical sensitivity to tail spacing and the circulation field motivates separate refinement and domain controls. Grids in this report remain much smaller than TMR reference grids. The TMR validation series is not itself an exact solution.
https://tmbwg.github.io/turbmodels/naca0012numerics_val.html
https://tmbwg.github.io/turbmodels/naca0012_val_sst.html
https://tmbwg.github.io/turbmodels/naca0012_val_sa.html

[4] F. R. Menter, Two-equation eddy-viscosity turbulence models for engineering applications, AIAA Journal 32 (1994). https://doi.org/10.2514/3.12149
P. R. Spalart and S. R. Allmaras, A one-equation turbulence model for aerodynamic flows (1992). https://doi.org/10.2514/6.1992-439
The implementations used are the OpenCFD v1912 library versions. Native solver output reports active coefficients. A strain limiter or a transported eddy viscosity cannot reconstruct actual tripping from incidence alone.

[5] Boundary-Layer Transition on the N.A.C.A. 0012 and 23012 Airfoils in the 8-Foot High-Speed Wind Tunnel. A useful transition reference with local friction at Re = 10 million. Incompatible with the present force series.
https://ntrs.nasa.gov/citations/20090014208

[6] I. B. Celik et al., Procedure for Estimation and Reporting of Uncertainty Due to Discretization in CFD Applications, Journal of Fluids Engineering 130 (2008). https://doi.org/10.1115/1.2960953
NASA Glenn, Examining Spatial (Grid) Convergence. https://www.grc.nasa.gov/www/wind/valid/tutorial/spatconv.html
Richardson extrapolation presumes an applicable dominant error term. This report screens that premise separately for each observable.

Original files, provenance, extracted conditions and SHA-256 digests are listed in reference_data/source_register.csv. The six original TMR flow tables and corrected geometry file were retained. The additional SA data and numerical-analysis pages were retrieved directly. The full NASA TM 4074 PDF was reviewed in relevant sections online after direct download failed. It is not bundled.
