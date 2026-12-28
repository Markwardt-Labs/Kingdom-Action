## Deviations from the spec

- The facade is 1.2 m thick and takes its thickness from the gatehall: the hall begins at z -1.2, the doors stand at z -0.6.
- The way over the statue of the smith: the shoulder is at (16.6, -21, -129.6) instead of (15, -21, -127), the beam at (12.2, -23, -122.6). The forearm has two
  landings (bracer and elbow), because the shoulder would have been out of reach from one.
- The leaning column in the great stair stands at (-6, -14, -102) instead of (-7, -14, -103): from the old place the jump would have been 5.4 m.
- Flight 4 on the way out: the "three pieces" are a stump at the foot, a piece in the middle and the top at L3. The two blocks (2 m and 4 m high) lie between the stump and the piece.
- The pillars of the hall stand 7.5 m apart as asked, at the offsets that keep them clear of pits and blades.
- The dais: 5 m is the radius of its top; the three steps around it reach out to 6.8 m.
- `Always` has a few bodies more than the grey version had: `Pillars` (six old columns beside the forecourt at x -12.2 and 12.2, z 7, 12.5 and 18), the two piers of the portal
  (x 3 to 6.2 on both sides, z 0 to 0.45), and two boxes in `Route` of the causeway for the carved stones beside the landing on the south side. None of them stands in a way.

## Checks

- `python3 Scripts/Support/Vault/check.py` proves on the finished files that every way can be walked and every jump can be made, in both states.
- `blender -b -P Scripts/Support/Vault/holes.py` looks from eye height along all those ways in 1500 directions and lists every place where one could see out of the building.
- To change something: edit `area_*.py`, run `blender -b -P Scripts/Support/Vault/build.py -- gatehall` (names of areas), let Godot import, run `imports.py`, let Godot import again, and write this file anew with `blender -b -P Scripts/Support/Vault/layout_doc.py`.
