# Drag investigation

Signed drag error against the interpolated 80-grit series, from the original to the revised nominal grid. At 0° the drag error changed from -6.46% to -6.27%. At 10° the drag error changed from +14.35% to +10.40%. At 15° the drag error changed from +38.04% to +30.23%. On the expanded grid the corresponding errors are -6.17%, +4.57%, +22.80% in ascending angle order. At 15° the expansion changed Cd by -0.0013597. Pressure contributed -0.0013352 (98.2% of the change). Expanding the domain also changes wake resolution and stretching. This sensitivity cannot isolate the effect of boundary distance or establish the source of the tunnel discrepancy.

The measured tunnel series gives total drag. It cannot identify separate pressure and friction errors. As a numerical diagnostic only, integrate the published CFL3D SSTm Cp file over the analytic profile by segment trapezoids. Its published total minus this pressure integral is a remainder containing shear, sampling and geometry errors. Repeating the integral with reference pressure interpolated to our face centers estimates projection sensitivity. In particular, small leading-edge errors can change the streamwise projection of a much larger normal force. Near-tail terms in forces.csv integrate only x/c > 0.9 and depend on the gauge convention. They must not be interpreted as independent drag measurements.

      passed       Cdp       Cdv  CFL3D_Cdp_integral  CFL3D_remainder  CFL3D_Cdp_on_faces  sampling_shift  pressure_gap  remainder_gap  total_gap
case                                                                                                                                             
B0      True  0.001238  0.006347            0.001345         0.006748            0.001209       -0.000137     -0.000108      -0.000401  -0.000509
B10     True  0.007302  0.005847            0.006196         0.006166            0.006430        0.000234      0.001106      -0.000319   0.000787
B15     True  0.018703  0.005144            0.016912         0.005274            0.017546        0.000634      0.001791      -0.000130   0.001661
D0      True  0.001250  0.006343            0.001345         0.006748            0.001209       -0.000137     -0.000096      -0.000405  -0.000501
D10     True  0.006618  0.005837            0.006196         0.006166            0.006430        0.000234      0.000422      -0.000329   0.000092
D15     True  0.017368  0.005120            0.016912         0.005274            0.017546        0.000634      0.000456      -0.000154   0.000302
K10     True  0.007320  0.005846            0.006196         0.006166            0.006430        0.000234      0.001124      -0.000320   0.000804

Changes relative to the prior mesh

     parent  passed        Cd        Cl            Cm       Cdp       Cdv      yMax
case                                                                               
B0       V0    True  0.000015  0.000005 -8.090974e-07 -0.000012  0.000028 -0.711316
B10     V10    True -0.000471  0.002288 -1.301945e-04 -0.000497  0.000027 -4.807995
B15     M15    True -0.001431  0.014331 -9.092524e-04 -0.001501  0.000070 -6.533466
