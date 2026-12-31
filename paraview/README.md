# Saved flow views

From a new checkout run the following with ParaView 5.13.2.

```bash
python study.py states
cd work/paraview
pvpython ../../paraview/check_states.py
```

The five lossless packs expand next to the 23 state files. In ParaView select File → Load State and choose a restored state. Use the same folder if prompted for a data directory. Start with domain, boundary_layer, wall_Cp and separation_candidate. The last view is a diagnostic at 15°. A camera or color range still requires human inspection. The checker reopens every pipeline and requires nonzero points.

The [published images](../assets/figures/) are headless scientific plots. State files use relative names so the restored folder can be moved as one unit.
