# Visualization atlas

[Return to the study](../README.md) · [Rendering source](../python/visualization/) · [Original figures](figures/)

## 01　A4 pressure field and mesh geometry

[![Extruded section seen from the forward quarter](animations/naca0012_hero_3d_8k_master.png)](animations/naca0012_hero_3d.mp4)

| Asset | Dimensions | Playback |
|---|---:|---|
| [Inline GIF](animations/naca0012_hero_3d.gif) | 800 × 450 | 96 frames in 8 s |
| [H.264 MP4](animations/naca0012_hero_3d.mp4) | 3840 × 2160 | 192 frames at 24 fps |
| [VP9 WebM](animations/naca0012_hero_3d.webm) | 1920 × 1080 | 192 frames at 24 fps |
| [Native PNG master](animations/naca0012_hero_3d_8k_master.png) | 7680 × 4320 | Still image |

The renderer projects the A4 mesh with a 1 m chord and a 0.01 m span. The dark dot marks the quarter-chord. The camera moves from an oblique view to a section view and back. Frames are rendered at 5120 × 2880 before downsampling. The still is rendered directly at 8K.

The color scale shows steady midplane pressure coefficient from −1.5 to +1.1. Paths follow the in-plane velocity field. Marker motion indicates direction only. The model has empty front and back boundaries and resolves no wingtip flow.

### B15 at 15° incidence

[Speed](figures/velocity_magnitude.png) · [Pressure](figures/pressure_distribution.png) · [Streamlines](figures/streamlines.png) · [Verification and limits](../docs/visual_verification.md)

The scales cover all exported cells, including the suction peak near the leading edge. The pressure scale uses different intervals above and below zero. The archived report retains the original display limits.

## 02　Steady-flow animations

Each preview is a looping 960 × 540 GIF. The scientific PNGs are 3840 × 2160. Select an image in the main README for the corresponding still.

| Quantity | Animation | Full-size still and source |
|---|---|---|
| Speed | [Reveal](animations/velocity.gif) | [A4 speed in m/s](showcase/velocity.png) |
| Pressure | [Reveal](animations/pressure.gif) | [A4 outlet-relative gauge pressure in Pa](showcase/pressure.png) |
| Streamlines | [Direction](animations/streamlines.gif) | [A4 integrated paths](showcase/streamlines.png) |
| Wake | [Reveal](animations/wake.gif) | [B15 wind-axis velocity in m/s](showcase/wake.png) |
| Surface pressure | [Chordwise reveal](animations/cp_B15.gif) | [B15 pressure coefficient](showcase/cp_B15.png) |
| Incidence | [Three independent cases](animations/angle_of_attack_comparison.gif) | [B0](showcase/cp_B0.png) · [B10](showcase/cp_B10.png) · [B15](showcase/cp_B15.png) |

The [ParaView data packs](../paraview/README.md) supply the original cell polygons, U, speed, Pa and streamwise arrays. Speed is checked against the vector norm. Static pressure uses 1.225 times the kinematic pressure. Each polygon carries its stored value. The moving mask exposes the same cells with a fixed color scale. The mask is outside the scale. The wake uses a different component and Reynolds number from the speed view.

For A4, linear interpolation between cell centers provides a planar velocity direction. A fourth-order Runge–Kutta integrator follows 42 upstream seeds with a 0.004 m arc-length step. The code rejects nonfinite paths and those entering the section. Illuminated segments indicate direction only. No travel time, oscillation period or transient evolution can be read from these animations.

The pressure coefficient plots use the upper and lower samples in each case's surface.csv. The inverted ordinate is identical across all three angles. Each view is held for 1.9 s before a direct cut. No intermediate incidence is calculated.

## 03　Engineering plates

| Grids and verification | Loads and experiments |
|---|---|
| [Outer boundaries and C-grid](showcase/domain.png) | [Lift, drag and pitching moment](showcase/response.png) |
| [Leading and trailing edges](showcase/detail.png) | [Tunnel agreement](showcase/experiment.png) |
| [Residuals and four-grid sequence](showcase/verification.png) | [Pressure and viscous force changes](showcase/decomposition.png) |
| [Closure sensitivity](showcase/closures.png) | [Original evidence](../results/forces.csv) |

The grid plates use the archived case parameters and coordinate map. The remaining plates use the original history, mesh, surface, force and experimental comparison tables. The experimental plot uses only the selected 80-grit series.

## 04　Regeneration

Use a disposable checkout. These commands regenerate presentation exports and replace files of the same names. Start with the [Python environment](../docs/reproduction_guide.md). The rendering environment also used VTK 9.3.1, Pillow 13.0.0, FFmpeg 7.1.6 with libx264 and libvpx, and g++ with C++17 and OpenMP. Space Grotesk Bold is optional. The heading falls back to a local bold face. The viewer needs no rendering packages.

```bash
python -m pip install vtk==9.3.1 Pillow==13.0.0
export MPLBACKEND=Agg OPENBLAS_NUM_THREADS=1
python study.py states
python python/visualization/check_visuals.py
python python/visualization/high_incidence.py
python python/visualization/create_cfd_animation.py
python python/visualization/export_readme_figures.py
python python/visualization/render_airfoil_3d.py
bash python/visualization/encode.sh
```

The workspace holds the extracted VTK pairs, integrated paths, compiled rasterizer and high-bitrate intermediate. Use a fresh work directory if the source fields change. The optional argument `test` on the 3D script produces three small preview frames. Font availability and codec versions may affect encoded bytes. No solver execution is needed for these exports.
