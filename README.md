# Export Abaqus ODB Results with Python

Turn Abaqus nodal output into a force–displacement CSV and a publication figure. The example uses a steel-like elastic cantilever with a coupled loading reference point at the free end.

## Run the example

Open `odb_cantilever.cae` to inspect the model, or run the included input deck. In the folder containing the input and exporter, run:

```text
abaqus job=odb_cantilever input=odb_cantilever.inp interactive
python -m pip install matplotlib
python export_odb.py
```

Run the exporter with Python 3. It calls Abaqus Python for the read-only ODB access and uses Matplotlib in the calling environment. Abaqus must be on PATH, or use `--abaqus` to point to its launcher. The exporter writes `force_displacement.csv`, `force_displacement.png`, and `force_displacement.pdf` in the current folder. Run `python export_odb.py --help` for all options.

```text
python export_odb.py --odb odb_cantilever.odb --step Bend --region LOAD_RP --direction -1
```

The region is an assembly node set or `INSTANCE:SET` containing exactly one node. Each saved frame must have nodal `U` and `RF` field output with `U2` and `RF2` components. CSV columns preserve signed global-axis values. Downward travel and actuator force are plotted as positive using `-U2` and `-RF2`. The clamped-end support reaction has the opposite sign.

## Results

At 1.000 mm downward travel, the loading point reaction was −525.992 N and the support reaction summed to +525.992 N. The maximum vertical balance residual over 21 frames was 0.000031 N. Abaqus Viewer history samples at increments 5, 10 and 20 matched the CSV at the precision stored in the ODB. A Timoshenko beam estimate gave 520.937 N at the same travel, 0.97% below the Abaqus result relative to the estimate.

![Actuator force rises linearly with downward tip travel](figures/force_displacement.png)

*Figure 1. Actuator force versus downward tip travel at the coupled reference point of a displacement-controlled cantilever. Both axes are positive in the loading direction. Each value comes from the same saved Abaqus frame.*

![Displacement magnitude increases toward the cantilever tip](figures/displacement_contour.png)

*Figure 2. Final Abaqus displacement magnitude in mm with the deformed shape shown at true scale.*

## Methods paragraph

A 100 × 10 × 10 mm cantilever was modeled in Abaqus/Standard using 640 C3D8I elements with a nominal edge length of 2.5 mm. An isotropic linear elastic material was assigned with Young’s modulus of 210 GPa and Poisson’s ratio of 0.30. The left face was clamped and a reference point kinematically coupled to the right face was displaced 1 mm in the negative global Y direction. The reaction and displacement at the reference point were exported from every saved frame. Vertical force equilibrium was checked against the summed reaction at the clamped nodes. The example uses small-displacement, linear elastic bending on a single mesh.

[Model geometry](figures/abaqus_model.png) · [Mesh](figures/abaqus_mesh.png) · [Boundary conditions and coupled reference point](figures/abaqus_setup.png) · [Default Abaqus result](figures/abaqus_default_result.png)

[Vector PDF](figures/force_displacement.pdf) · [Force–displacement CSV](data/force_displacement.csv) · [Support balance](data/support_balance.csv) · [Viewer comparison](data/viewer_comparison.csv)

[Engineering Downloads](https://engineeringdownloads.com/)
