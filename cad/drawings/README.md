# 2D drawings (rev B, Nov 25 2026)

`C-UAS-Turret_drawings_revB.pdf` = all 25 sheets in one file (A3 landscape).

| Sheet | Part | Make? |
|---|---|---|
| A00 | Assembly + parts list | - |
| P01 | Floor plate | print |
| P02 | Cover | print |
| P03 | Hatch lid | print |
| P04 | Deck | print |
| P05 | U-bracket | print |
| P06 | Head | print |
| P07 | Head back plate | print |
| P08 | Laser sleeve | print |
| P09 | Motor cover (optional) | print |
| P10 | Nucleo spacer (x2) | print |
| P11 | Tilt pin | print |
| R01 | S42C motor (reference model for NX) | bought |

Each part has two sheets: **a-standard** (plain views + iso) and **b-dimensioned** (dimensions + feature table).
Coordinates = NX: X right, Y back, Z up. Origin marked with a crosshair on every sheet.
Drawings are generated from `cad/concept/build.py` by `cad/concept/drawings.py` (build123d), so they match the 3D model.
Bought-part sizes: see `docs/parts/`.

## Rebuild + check the model
```
pip install build123d trimesh rtree manifold3d
cd cad/concept
python3 build.py out          # writes out/models/*.stl (one per part), out/manifest.json, a STEP file
python3 checks.py out         # one solid per printed part, overlaps, cable sweep
python3 drawings.py           # regenerates the drawing sheets into drawings_out/
```
Printed parts = entries with "kind": "print" in out/manifest.json. Their STLs are what gets sliced.
