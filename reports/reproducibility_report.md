# Independent working directory

The repeat used a new working tree, empty HOME at solver launch, fresh virtual environment, reinstalled Python packages and separately unpacked solver binaries. Only scripts, geometry code and dependencies entered the cold-start calculation. No primary flow field initialized the repeats. A common host kernel, architecture and compiler build remain shared. This measures same-platform reproducibility of campaign A and the 4° sequence. It does not independently reproduce B, the control runs or the transient study. Each comparison checks force histories, native endpoints and run lengths. Identical numerical histories can reproduce an inadequate solution.

  case  initialMatch  primary  clean  sameLength  gate  cleanGate  maxHistory  dCd  dCl  dCm  replicated      Cdp       Clp      Cmp    Cdpaft      Cdv           Clv           Cmv   Cdvaft
    A0          True      950    950        True  True       True         0.0  0.0  0.0  0.0        True 0.001667 -0.000010 0.000001 -0.002928 0.007584 -4.289375e-09 -8.243688e-09 0.000325
    A4          True     1200   1200        True  True       True         0.0  0.0  0.0  0.0        True 0.002749  0.424893 0.003818 -0.002872 0.007450 -2.640789e-05  1.180947e-04 0.000322
   A10          True     1800   1800        True  True       True         0.0  0.0  0.0  0.0        True 0.009333  1.025678 0.012124 -0.002285 0.006708  1.506446e-04  2.913874e-04 0.000307
   A15          True     4200   4200        True  True       True         0.0  0.0  0.0  0.0        True 0.025688  1.384561 0.025560  0.001634 0.005554  5.992486e-04  3.866931e-04 0.000322
coarse          True     1000   1000        True  True       True         0.0  0.0  0.0  0.0        True 0.002849  0.423010 0.004238 -0.002983 0.007304 -2.751484e-05  1.124486e-04 0.000340
  fine          True     1800   1800        True  True       True         0.0  0.0  0.0  0.0        True 0.002681  0.425671 0.003639 -0.002861 0.007564 -2.642751e-05  1.214035e-04 0.000326
