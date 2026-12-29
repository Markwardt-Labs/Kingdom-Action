## Deviations from the spec

- The facade is 1.2 m thick and takes its thickness from the gatehall: the hall begins at z -1.2, the doors stand at z -0.6.
- The pillars of the hall stand 7.5 m apart.
- The dais: 5 m is the radius of its top; the three steps around it reach out to 6.8 m.
- `Always` has a few bodies more than the grey version had: `Pillars` (six old columns beside the forecourt at x -12.2 and 12.2, z 7, 12.5 and 18), the two piers of the portal
  (x 3 to 6.2 on both sides, z 0 to 0.45). None of them stands in a way.

## The masons' way

- The rock of both areas and of the crag around the opening is one field of distances (`masons_way.py`), cut up between `MasonsStair`, `MasonsGallery` and `Outside`, so nothing gapes at the seams. Numbers are in
  `masons_layout.py`; the collision is the same field without the roughness, with exact floors.
- Everything one leaps to has a box of its own with exact edges. Timber sets, ropes and small tools do not collide.

## Checks

- `python3 Scripts/Support/Vault/check.py` proves on the finished files that every way can be walked and every jump can be made, in both states.
- `blender -b -P Scripts/Support/Vault/holes.py` looks from eye height along all those ways in 1500 directions and lists every place where one could see out of the building.
- To change something: edit `area_*.py`, run `blender -b -P Scripts/Support/Vault/build.py -- gatehall` (names of areas), let Godot import, run `imports.py`, let Godot import again, and write this file anew with `blender -b -P Scripts/Support/Vault/layout_doc.py`.
