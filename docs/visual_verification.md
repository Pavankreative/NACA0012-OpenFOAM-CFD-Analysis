# Checking the NACA 0012 visuals

[Study](../README.md) · [Visualization atlas](../assets/README.md) · [Audit script](../python/visualization/check_visuals.py)

The study retains its **Class B** designation. These checks establish consistency with the archived calculations. They do not establish experimental accuracy or resolve uncertainty at high incidence. No flow cases were rerun.

## A4 geometry and pressure

The [8K still](../assets/animations/naca0012_hero_3d_8k_master.png) and [film](../assets/animations/naca0012_hero_3d.mp4) use the sharp trailing-edge geometry. Maximizing twice the half-thickness gives $t_{max}/c = 0.11897208$ at $x/c = 0.297174$. The mesh has a 1 m chord and a single 0.01 m spanwise layer. The previous 0.59 m display extrusion exaggerated the span by a factor of 59.

At 4° incidence and 30 m/s, the fluid colors encode $C_p = 2p_{kin}/U_\infty^2$ relative to the case pressure reference. The scale covers the exported range. The gray cap identifies the section. All streamlines lie on the midplane. Moving markers follow normalized velocity, so elapsed screen time cannot be used to measure transit time. Rotation changes only the viewing direction.

## B15 field limits

Earlier plots used percentile limits that obscured extreme values near the nose. The updated B15 views use cell values at 15° incidence and 51 m/s. The extrema below refer to the full exported field.

| Quantity | Minimum | Maximum | Display limits |
|---|---:|---:|---|
| [Speed](../assets/figures/velocity_magnitude.png) | 0.000476 m/s | 169.88 m/s | 0 to 175 m/s |
| [Relative pressure](../assets/figures/pressure_distribution.png) | −16,784.52 Pa | 1,594.90 Pa | −17,000 to 1,800 Pa |

The pressure scale assigns equal color space to negative and positive values, with zero in the center. The [streamlines](../assets/figures/streamlines.png) follow interpolated velocities. Seed spacing is a display choice. The historical [HTML report](../reports/NACA0012_Phase_II.html) preserves its original plots and limits.

## Verification record

- Reintegrating pressure and wall shear over the airfoil in all 22 cases reproduced the archived force and moment coefficients with a maximum absolute difference of 4.93 × 10⁻¹³ or less. This measures arithmetic agreement with the same inputs.
- Checked wake samples, convergence histories and experimental error calculations against the paired Phase II archive. Checked five volume and wall field pairs and the file references in all 23 ParaView states. Vorticity was differentiated from the original solver velocities before VTK rounding.
- Before replacing the three B15 views, fresh renders matched all 14 presentation plots, six scientific GIFs, 16 earlier plots and 23 embedded report images byte for byte. Reproduction alone did not detect the compressed color ranges.
- Decoded both 192-frame videos and checked the 96-frame preview and 7680 × 4320 still. Numerical values should be taken from the tables and fields because codecs and GIF palettes alter colors.

## Repeating the checks

Follow the [atlas setup](../assets/README.md) in a disposable checkout. After running `python study.py states`, run `python python/visualization/check_visuals.py` to check the repository data and extracted fields. For the full comparison, pass the unpacked Phase II study directory as the first argument. It must contain the native cases and original report PNGs. The repository alone omits those full solver inputs. The byte comparisons and video decoding above were separate release checks.
