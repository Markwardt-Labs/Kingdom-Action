# The Founder's Vault: layout

Written by `Scripts/Support/Vault/layout_doc.py` out of the numbers the level is built from. Do not edit by hand; edit `layout_text.md` there.

All positions are absolute Godot coordinates in meters. The origin is the threshold of the great doors, -Z leads into the temple.
Instance every area at the origin. Hide and remove the state that is not played (`Before` or `After`), collision included: the
collision of a state lies under its node.

## How to use the files

- Areas: `Outside`, `Gatehall`, `Carvings`, `GreatStair`, `Causeway`, `Undercroft`, `RelicChamber`, `MasonsStair`, `MasonsGallery` (`.glb`). Top nodes `Always`, `Before`, `After`.
- Collision: static bodies named `<State>_<Group>` (groups `Floor`, `Walls`, `Columns`, `Parapets`, `Rubble`, `Route`, `Ground`, `Statues`, ...) on layer 1.
- Torch and brazier BODIES are part of the areas. `Torch_*` and `Brazier_*` mark the flame only: add fire, light and sound there. The models
  `Props/Torch.glb` and `Props/Brazier.glb` are for places you make up yourself (their origin: torch at the flame, brazier at the floor).
- `Props/Chandelier.glb` has empty nodes `Candle_1` to `Candle_12` where its flames belong. They move with it.
- Water, mist and leaves are part of the areas and move by themselves.
- What grows on the ground is not a mesh: `Kind_<plant>` holds a plant once, and every point of a `Sown_<number>_<plant>` is a place for one more of it. `Meadow` in the game draws them.
- Extra markers that the spec does not have: `Campfire`, `Log_1`, `Log_2` (places of the camp props) `Shaft_*` (openings of the broken vault and
  hoisting holes of the masons, for a spot light straight down with volumetric fog) and `Dawn_1` (behind the opening above the great doors, for the light of the morning that falls down the last run).
- Props that stand in the way (`DoorGreat`, `DoorWood`, `Portcullis`, `RockPile`, `NameStone_*`, `CrumbleSlab`, `Chandelier`, `Grate`, `Log`, `Brazier`, `Rubble_*`) carry a static body named `<Prop>Body`
  with an exact shape. When you move them with an AnimatableBody3D or RigidBody3D, take the shape from it and free it.
- Doors: hinge at x -3 and 3, z -0.6. `Door_Great_R` is turned by 180 degrees; the leaf is symmetric. To open into the gatehall, turn L by +90 and R by -90 degrees
  around Y on top of the marker rotation.
- Blades swing around the local Z of their marker.
- Darts fly along the local -Z of the marker. The mouths stand in the wall face, 1.2 m over the floor.
- Grates: local +Z looks into the chamber.
- `Props/DoorWood.glb` belongs into the opening of the chamber at 20 degrees: its foot at (40.98, -36, -309.17), turned by -20 degrees, so that its front looks into the chamber.
  The `Chunk_*` of `DoorWoodBroken` are the same door in 18 pieces. Boulders, broken pieces and the keg have no body.
- The masons' way (`MasonsStair`, `MasonsGallery`) lies under `Always` except for its markers. The opening at its end, with crag, sill and loading beam, belongs to `Outside` and is there in both states.
- The numbers of the torches 61 to 66 are used in the undercroft and in the masons' stair: tell them apart by their area.

## Light and environment

The areas carry no lights. These values are the ones the art was made with; they are a good start, not a law. Tonemapping is AgX (mode 4) everywhere,
with SSAO (radius 1.6, intensity 2.2), glow (intensity 0.7), contrast 1.05 and saturation 1.1. Volumetric fog density is small, so that flames get a halo only.

| Look | Where | Ambient light (color, energy) | Exposure | Volumetric fog (density, albedo) | Fog |
| --- | --- | --- | --- | --- | --- |
| Night | Outside, Before | (0.50, 0.42, 0.72), 0.5 | 1.2 | 0.003, (0.75, 0.60, 0.80) | (0.24, 0.15, 0.28), energy 0.6, density 0.0008, aerial perspective 0.7 |
| Dawn | Outside, After | (0.72, 0.62, 0.80), 0.8 | 1.1 | 0.002, (1.00, 0.85, 0.75) | (0.80, 0.58, 0.55), energy 0.7, density 0.0005, aerial perspective 0.7 |
| Inside | Gatehall, Carvings, GreatStair | (0.60, 0.58, 0.68), 0.95 | 1.35 | 0.010, (0.60, 0.68, 0.90) | none |
| Cavern | Causeway | (0.48, 0.55, 0.80), 0.9 | 1.35 | 0.008, (0.55, 0.62, 0.90), length 110 | (0.12, 0.16, 0.34), energy 0.8, density 0.004, height -44, height density 0.10 |
| Under | Undercroft | (0.42, 0.60, 0.62), 1.15 | 1.35 | 0.014, (0.55, 0.75, 0.72) | none |
| Tunnels | MasonsStair, MasonsGallery | (0.62, 0.55, 0.60), 0.95 | 1.35 | 0.008, (0.85, 0.68, 0.55) | none |
| Relic | RelicChamber | (0.60, 0.53, 0.76), 0.9 | 1.35 | 0.010, (0.65, 0.60, 0.95) | none |

- Moon at night: color (0.62, 0.68, 1.0), energy 1.1, rotation (-43, -23, 0) degrees. Sun at dawn: (1.0, 0.72, 0.45), energy 1.9, rotation (-15, 50, 0).
- Flames: about (1.0, 0.55, 0.22). Torch: energy 4, range 13. Brazier: 7, range 18. The bowls in the hands of the four statues (`Brazier_41` to `Brazier_44`): 14, range 34,
  with a flame about 4 m high. Chandelier: 9, range 30. `Shaft_*`: spot light of energy 14 straight down in the color of the sky.
- A soft violet light belongs at the Heartquake as long as it is whole.
- **Let only the nearest 4 to 6 flames cast shadows.** Every shadow of an omni light draws the walls around it again, and that costs more than all the rest.
- A flame shader should set `fog_disabled`, or the far flames of the causeway sink into the fog.
- The baked occlusion is in the vertex colors and works on the ambient light in the shaders already.

## Sky and vista

- `Assets/Sky/storm_night.jpg` (Before) and `Assets/Sky/first_light.jpg` (After) are for a `PanoramaSkyMaterial` without any rotation. The fires of Highcrown and the first light
  stand in the direction (+X, +Z), over the city, as it is seen from the forecourt and the camp.
- `Assets/Vault/Vista.glb` holds the valley, the burning city, villages, woods and the ranges around it all, 2 km in every direction. It has no collision and no markers. Instance it at the origin and show
  it whenever one can look outside. The far plane of the camera has to be at least 3000 m there.
- From the inside it is seen only through the great doors and through the opening of the masons above them.

## Rooms

| Room | Range | Floor Y | Ceiling Y | Notes |
| --- | --- | --- | --- | --- |
| Forecourt | x -14..14, z 0..24 | 0 | sky | low walls 1 m high at the +X side and beside the steps |
| Broad steps | x -6..6, z 24..28.4 | 0 to -1.6 | sky | ramp in the collision |
| Pilgrims' camp | center (-18, 62), radius 12 | -8 | sky | campfire in the middle, ruined shrine wall at (-26, 56) |
| Gatehall | x -8..8, z -1.2..-22 | 0 | 10 | columns at x -4.5 and 4.5, z -5.5, -11, -16.5 |
| Stair to the hall | x -2.5..2.5, z -22..-34 | 0 to -6 | 6.4 over the floor |  |
| Hall of Carvings | x -9..9, z -34..-80 | -6 | 7 | pillars at x -5.5 and 5.5, z -39.25, -46.75, -54.25, -61.75, -69.25, -76.75 |
| Arch | x -2..2, z -80..-82 | -6 | -0.6 |  |
| Great stair L0 | x -15..15, z -82..-87 | -6 | 8 | south side |
| Flight 1 | x -15..-10.5, z -87..-106 | -6 to -12 | 8 | west wall |
| L1 | x -15..-9, z -106..-112 | -12 | 8 |  |
| Flight 2 | x -9..3, z -107.5..-112 | -12 to -18 | 8 | north wall |
| L2, the balcony | x 3..15, z -100..-112 | -18 | 8 | a fight happens here |
| Flight 3 | x 10.5..15, z -100..-88 | -18 to -24 | 8 | east wall |
| L3 | x 9..15, z -82..-88 | -24 | -7.2 |  |
| Flight 4 | x 9..-9, z -82..-86.5 | -24 to -30 | -7.2 | south wall |
| Floor of the shaft | x -15..15, z -82..-112 | -30 | 8 | exit arch x -2.5..2.5 at z -112..-114 |
| Causeway | x -32..32, z -114..-190 | -30 (bridge) | about 0 | bridge x -3..3, platform x -9..9, z -142..-160, floor of the cave at -75; After: nothing between z -150 and -178 |
| Stair to the undercroft | x -2..2, z -190..-198 | -30 to -34 | 5.6 over the floor |  |
| U1 | x -6..6, z -198..-208 | -34 | -25 |  |
| C1 | x -2.5..2.5, z -208..-224 | -34 | -27.5 |  |
| U2, the cistern | x -13..13, z -224..-246 | -34 | -25 | Before: two shores hold the ceiling before C2; After: a heap closes the mouth of C2 |
| C2 | x 13..27, z -232.5..-237.5 | -34 | -27.5 | runs along X |
| U3, the ossuary | x 27..41, z -228..-242 | -34 | -25 |  |
| C3 | x 31.5..36.5, z -242..-262 | -34 | -27.5 |  |
| Stair to the chamber | x 31.5..36.5, z -262..-268 | -34 to -36 | -27.5 |  |
| Entrance | x 32..36, z -268..-270 | -36 | -30.8 |  |
| Relic chamber | center (34, -290), radius 20 | -36 | -10 (dome) | dais radius 5 at -35, altar 2.2 x 1.4 m, top at -34 |
| Passages | 4 wide, 6 deep at W, NW, NE, E | -36 | -31 | centers of their floor: W (11.0, -290.0); NW (17.7, -306.3); NE (50.3, -306.3); E (57.0, -290.0) |
| Masons: first tunnel | from the wooden door (41.4, -310.3) to (63, -323) | -36 to -35 | 4.7 over the floor |  |
| Masons: workshop | x 63..79, z -329..-313 | -35 | -26.4 | unfinished statue at the east side, three dark side tunnels |
| Masons: shaft | x 69.5..82.5, z -309.5..-296.5 | -35 | -4.5 | stages of timber up to the ledge at -11 |
| Masons: upper passage | x 64..75, z -298..-265 | -11 | 4.6 over the floor |  |
| Masons: sledge way | x 63..72, z -265..-229.5 | -11 to -2 | 4.9 over the floor |  |
| Masons: chasm | x 57..75, z -229.5..-205.7 | -33 (bottom) | 8 | crumbling slabs and a needle of rock |
| Masons: guarded corridor | x 63.5..68.5, z -202..-176 | 0.2 | 6.3 | two blades, one pair of darts |
| Masons: rough stairs | x 63.5..70.5, z -172..-153 | 0.2 to 6 | 5.1 over the floor | ramp |
| Masons: cavern | x 56.5..79.5, z -154.5..-120.5 | 6 | 19.5 | pit with its bottom at -18 up to z -137.5, trestle bridge at x 66.1..69.9, three dark side tunnels |
| Masons: quarry | x 56.5..71.5, z -116.5..-96.5 | 6, 9, 12, 15 | 21 | three benches to climb |
| Masons: hall of pillars | x 24.5..47.5, z -86..-70 | 15.5 | 21.7 |  |
| Masons: last way and run | from (27, -74) to (0, -13) | 15.5 to 17, then 29 | 4.7 to 5 over the floor | two rows of blocks to leap over, then 34 m straight up at 19 degrees |
| Masons: loft and opening | x -3.5..3.5, z -13..1.6 | 29 | 34 | the sill stands out over the facade to z 1.6 |

## The course on the way out, in order

Every platform is flat. `check.py` proves gaps (at most 4.8 m), heights (at most 2.0 to jump, 3.2 to grab) and landings.

1. Through the wooden door and the first tunnel into the workshop (fight).
2. Up the shaft; "grab" means that the edge is caught with the hands:

| # | Platform | X | Top Y | Z | Size X | Size Z |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Great block | 79.9 | -33.2 | -306.9 | 3.4 | 3.4 |
| 2 | First stage (grab) | 80.6 | -30.2 | -302.1 | 3.2 | 3.2 |
| 3 | Corner stage | 80.4 | -28.7 | -298.3 | 3.2 | 2.8 |
| 4 | South stage | 74.7 | -27.5 | -298.1 | 3 | 2.6 |
| 5 | South west stage (grab) | 71.1 | -24.5 | -298.4 | 2.8 | 3 |
| 6 | West stage | 71.1 | -23 | -302.8 | 2.8 | 3 |
| 7 | Hanging stage | 77.6 | -22.4 | -303.3 | 3.2 | 3.2 |
| 8 | North stage (grab) | 77.2 | -19.4 | -307.9 | 3.4 | 2.6 |
| 9 | North west stage | 72.1 | -17.9 | -307.9 | 3.2 | 2.6 |
| 10 | High west stage (grab) | 71.1 | -14.9 | -303.6 | 2.8 | 3 |
| 11 | Hoist stage | 76.2 | -14 | -302 | 3 | 3 |
| 12 | Upper ledge (grab) | 73.3 | -11 | -297.7 | 6.6 | 2.6 |

3. The upper passage and the sledge way.
4. The chasm, over crumbling slabs:

| # | Platform | X | Top Y | Z | Size X | Size Z |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Chasm, north edge | 66 | -2 | -230.5 | 4 | 2 |
| 2 | Crumble_81 | 66 | -2 | -225.4 | 3 | 3 |
| 3 | Crumble_82 | 67.3 | -2 | -221.5 | 3 | 3 |
| 4 | Rock needle | 66.5 | -1 | -215.7 | 3.4 | 3.4 |
| 5 | Crumble_83 | 65.2 | -1 | -210.2 | 3 | 3 |
| 6 | Chasm, south edge | 66 | 0.2 | -204.7 | 4 | 2 |

5. The guarded corridor: blades at z -196 and -189.5, darts at z -182.5.
6. The rough stairs, the trestle bridge and the cavern (fight).
7. The benches of the quarry:

| # | Platform | X | Top Y | Z | Size X | Size Z |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Quarry floor | 64 | 6 | -113.5 | 14.8 | 5 |
| 2 | Bench 1 (grab) | 64 | 9 | -108.5 | 14.8 | 5 |
| 3 | Bench 2 (grab) | 64 | 12 | -103.5 | 14.8 | 5 |
| 4 | Bench 3 (grab) | 64 | 15 | -98.8 | 14.8 | 4.4 |

8. The hall of pillars, the last way with two rows of blocks, 1.1 m high, and the last run.
9. The leap from the sill (0, 29, 1.6) down to the forecourt.

## Markers

### Outside

| Marker | State | X | Y | Z | Yaw |
| --- | --- | --- | --- | --- | --- |
| `Log_1` | Always | -15.87 | -8.00 | 63.49 | -125.0 |
| `Log_2` | Always | -20.25 | -8.00 | 63.30 | 120.0 |
| `Campfire` | Always | -18.00 | -8.00 | 62.00 | 0.0 |
| `Torch_1` | Always | -4.60 | 3.60 | 0.95 | 0.0 |
| `Torch_2` | Always | 4.60 | 3.60 | 0.95 | 0.0 |
| `Brazier_1` | Always | -7.50 | 1.45 | 3.40 | 0.0 |
| `Brazier_2` | Always | 7.50 | 1.45 | 3.40 | 0.0 |
| `Brazier_3` | Always | -5.40 | 1.45 | 22.40 | 0.0 |
| `Brazier_4` | Always | 5.40 | 1.45 | 22.40 | 0.0 |
| `Fall_1` | After | -8.00 | 18.00 | 1.50 | 0.0 |
| `Fall_2` | After | 6.00 | 20.00 | 1.50 | 0.0 |

### Gatehall

| Marker | State | X | Y | Z | Yaw |
| --- | --- | --- | --- | --- | --- |
| `Torch_11` | Always | -7.45 | 3.20 | -8.25 | 0.0 |
| `Torch_12` | Always | 7.45 | 3.20 | -8.25 | 0.0 |
| `Torch_13` | Always | -7.45 | 3.20 | -13.75 | 0.0 |
| `Torch_14` | Always | 7.45 | 3.20 | -13.75 | 0.0 |
| `Torch_15` | Always | -2.05 | -0.20 | -28.00 | 0.0 |
| `Torch_16` | Always | 2.05 | -0.20 | -28.00 | 0.0 |
| `Brazier_11` | Always | -6.40 | 1.45 | -20.30 | 0.0 |
| `Brazier_12` | Always | 6.40 | 1.45 | -20.30 | 0.0 |

### Carvings

| Marker | State | X | Y | Z | Yaw |
| --- | --- | --- | --- | --- | --- |
| `Torch_21` | Always | -8.45 | -2.60 | -46.75 | 0.0 |
| `Torch_22` | Always | 8.45 | -2.60 | -54.25 | 0.0 |
| `Torch_23` | Always | -8.45 | -2.60 | -61.75 | 0.0 |
| `Torch_24` | Always | 8.45 | -2.60 | -69.25 | 0.0 |
| `Torch_25` | Always | -4.20 | -2.60 | -34.55 | 0.0 |
| `Torch_26` | Always | 4.20 | -2.60 | -34.55 | 0.0 |
| `Torch_27` | Always | -3.80 | -2.60 | -79.45 | 0.0 |
| `Torch_28` | Always | 3.80 | -2.60 | -79.45 | 0.0 |
| `Brazier_21` | Always | 8.10 | -4.55 | -43.00 | 0.0 |
| `Brazier_22` | Always | -8.10 | -4.55 | -50.50 | 0.0 |
| `Brazier_23` | Always | 8.10 | -4.55 | -58.00 | 0.0 |
| `Brazier_24` | Always | -8.10 | -4.55 | -65.50 | 0.0 |
| `Brazier_25` | Always | 8.10 | -4.55 | -73.00 | 0.0 |

### GreatStair

| Marker | State | X | Y | Z | Yaw |
| --- | --- | --- | --- | --- | --- |
| `Chandelier` | Always | 0.00 | -16.00 | -97.00 | 0.0 |
| `Torch_31` | Always | -6.00 | -2.70 | -82.55 | 0.0 |
| `Torch_32` | Always | 6.00 | -2.70 | -82.55 | 0.0 |
| `Torch_33` | Always | -14.45 | -6.20 | -96.50 | 0.0 |
| `Torch_34` | Always | -14.45 | -8.70 | -109.00 | 0.0 |
| `Torch_35` | Always | -3.00 | -11.60 | -111.45 | 0.0 |
| `Torch_36` | Always | 9.00 | -14.70 | -111.45 | 0.0 |
| `Torch_37` | Always | 14.45 | -14.70 | -106.00 | 0.0 |
| `Torch_38` | Always | 14.45 | -17.70 | -94.00 | 0.0 |
| `Torch_39` | Always | 14.45 | -20.70 | -85.00 | 0.0 |
| `Torch_40` | Always | 0.00 | -23.60 | -82.55 | 0.0 |
| `Torch_41` | Always | -4.40 | -26.70 | -111.45 | 0.0 |
| `Torch_42` | Always | 4.40 | -26.70 | -111.45 | 0.0 |
| `Brazier_31` | Always | -12.60 | -28.55 | -109.40 | 0.0 |
| `Brazier_32` | Always | 12.60 | -28.55 | -109.40 | 0.0 |
| `Brazier_33` | Always | -12.60 | -28.55 | -90.00 | 0.0 |
| `Drip_31` | Always | -10.00 | 7.50 | -100.00 | 0.0 |
| `Drip_32` | Always | 8.00 | 7.50 | -90.00 | 0.0 |

### Causeway

| Marker | State | X | Y | Z | Yaw |
| --- | --- | --- | --- | --- | --- |
| `Fall_41` | After | -4.00 | -2.00 | -145.00 | 0.0 |
| `Fall_42` | After | 5.00 | -2.00 | -156.00 | 0.0 |
| `Fall_43` | After | 0.00 | -2.00 | -172.00 | 0.0 |
| `Fall_44` | After | 9.00 | -2.00 | -126.00 | 0.0 |
| `Fall_45` | After | -6.00 | -2.00 | -183.00 | 0.0 |
| `Fall_46` | After | 14.00 | -2.00 | -140.00 | 0.0 |
| `Brazier_41` | Always | 11.00 | -26.90 | -132.00 | 0.0 |
| `Brazier_42` | Always | -11.00 | -26.90 | -132.00 | 0.0 |
| `Brazier_43` | Always | 11.00 | -26.90 | -170.00 | 0.0 |
| `Brazier_44` | Always | -11.00 | -26.90 | -170.00 | 0.0 |
| `Brazier_45` | Always | -7.40 | -28.55 | -143.60 | 0.0 |
| `Brazier_46` | Before | -7.40 | -28.55 | -158.40 | 0.0 |
| `Brazier_47` | Before | 7.40 | -28.55 | -158.40 | 0.0 |
| `Torch_41` | Always | -5.10 | -26.70 | -115.10 | 0.0 |
| `Torch_42` | Always | 5.10 | -26.70 | -115.10 | 0.0 |
| `Torch_43` | Always | -5.10 | -26.70 | -188.90 | 0.0 |
| `Torch_44` | Always | 5.10 | -26.70 | -188.90 | 0.0 |
| `Drip_41` | Always | -14.00 | -2.00 | -140.00 | 0.0 |
| `Drip_42` | Always | 12.00 | -2.00 | -160.00 | 0.0 |
| `Drip_43` | Always | -8.00 | -2.00 | -182.00 | 0.0 |

### Undercroft

| Marker | State | X | Y | Z | Yaw |
| --- | --- | --- | --- | --- | --- |
| `Torch_51` | Always | -1.55 | -28.70 | -194.00 | 0.0 |
| `Torch_52` | Always | -5.45 | -30.80 | -203.00 | 0.0 |
| `Torch_53` | Always | 5.45 | -30.80 | -203.00 | 0.0 |
| `Torch_54` | Always | -2.05 | -30.80 | -212.00 | 0.0 |
| `Torch_55` | Always | 2.05 | -30.80 | -219.50 | 0.0 |
| `Torch_56` | Always | -12.45 | -30.80 | -235.00 | 0.0 |
| `Torch_57` | Always | -6.10 | -30.80 | -245.45 | 0.0 |
| `Torch_58` | Always | 6.10 | -30.80 | -245.45 | 0.0 |
| `Torch_59` | Always | 12.45 | -30.80 | -229.00 | 0.0 |
| `Torch_60` | Always | -6.10 | -30.80 | -224.55 | 0.0 |
| `Torch_61` | Always | 20.00 | -30.80 | -237.05 | 0.0 |
| `Torch_62` | Always | 27.55 | -30.80 | -231.00 | 0.0 |
| `Torch_63` | Always | 40.45 | -30.80 | -236.22 | 0.0 |
| `Torch_64` | Always | 32.05 | -30.80 | -250.50 | 0.0 |
| `Torch_65` | Always | 35.95 | -30.80 | -255.50 | 0.0 |
| `Torch_66` | Always | 32.05 | -31.40 | -264.00 | 0.0 |
| `Torch_67` | Always | 17.00 | -30.80 | -232.95 | 0.0 |
| `Brazier_51` | Always | 29.20 | -32.55 | -240.00 | 0.0 |
| `Brazier_52` | Always | 38.80 | -32.55 | -230.20 | 0.0 |
| `Drip_51` | Always | -6.00 | -25.40 | -233.00 | 0.0 |
| `Drip_52` | Always | 4.00 | -25.40 | -238.00 | 0.0 |
| `Drip_53` | Always | 10.00 | -25.40 | -231.00 | 0.0 |
| `Drip_54` | Always | -10.50 | -25.40 | -243.00 | 0.0 |
| `Drip_55` | Always | 1.20 | -27.90 | -214.00 | 0.0 |

### RelicChamber

| Marker | State | X | Y | Z | Yaw |
| --- | --- | --- | --- | --- | --- |
| `Grate_1` | Always | 13.55 | -36.00 | -290.00 | -270.0 |
| `Grate_2` | Always | 19.54 | -36.00 | -304.46 | -315.0 |
| `Grate_3` | Always | 48.46 | -36.00 | -304.46 | -45.0 |
| `Grate_4` | Always | 54.45 | -36.00 | -290.00 | -90.0 |
| `Heartquake` | Always | 34.00 | -33.38 | -290.00 | 0.0 |
| `MasonsDoor` | Always | 41.11 | -36.00 | -309.55 | -20.0 |
| `Torch_71` | Always | 43.87 | -32.40 | -306.76 | 0.0 |
| `Torch_72` | Always | 51.97 | -32.40 | -297.44 | 0.0 |
| `Torch_73` | Always | 51.97 | -32.40 | -282.56 | 0.0 |
| `Torch_74` | Always | 41.44 | -32.40 | -272.03 | 0.0 |
| `Torch_75` | Always | 26.56 | -32.40 | -272.03 | 0.0 |
| `Torch_76` | Always | 16.03 | -32.40 | -282.56 | 0.0 |
| `Torch_77` | Always | 16.03 | -32.40 | -297.44 | 0.0 |
| `Torch_78` | Always | 26.56 | -32.40 | -307.97 | 0.0 |
| `Brazier_71` | Always | 46.45 | -34.55 | -277.55 | 0.0 |
| `Brazier_72` | Always | 21.55 | -34.55 | -277.55 | 0.0 |
| `Brazier_73` | Always | 36.40 | -34.55 | -302.37 | 0.0 |
| `Brazier_74` | Always | 31.60 | -34.55 | -302.37 | 0.0 |
| `Fall_71` | After | 38.00 | -11.60 | -281.00 | 0.0 |
| `Fall_72` | After | 25.00 | -13.00 | -288.00 | 0.0 |
| `Fall_73` | After | 43.00 | -13.00 | -295.00 | 0.0 |
| `Fall_74` | After | 31.00 | -11.00 | -298.00 | 0.0 |

### MasonsStair

| Marker | State | X | Y | Z | Yaw |
| --- | --- | --- | --- | --- | --- |
| `Torch_61` | After | 45.79 | -32.87 | -316.66 | 0.0 |
| `Torch_62` | After | 54.29 | -32.23 | -325.07 | 0.0 |
| `Torch_63` | After | 68.00 | -31.60 | -328.10 | 0.0 |
| `Torch_64` | After | 82.00 | -30.60 | -299.50 | 0.0 |
| `Torch_65` | After | 70.00 | -20.40 | -299.60 | 0.0 |
| `Torch_66` | After | 77.40 | -9.00 | -297.00 | 0.0 |
| `Torch_67` | After | 69.67 | -8.00 | -290.03 | 0.0 |
| `Torch_68` | After | 68.75 | -8.00 | -273.62 | 0.0 |
| `Brazier_61` | After | 77.40 | -33.70 | -326.90 | 0.0 |
| `Brazier_62` | After | 77.60 | -33.70 | -314.90 | 0.0 |
| `Brazier_63` | After | 71.40 | -33.70 | -299.20 | 0.0 |
| `Fall_61` | After | 43.60 | -31.70 | -315.60 | 0.0 |
| `Fall_62` | After | 50.00 | -31.20 | -322.60 | 0.0 |
| `Fall_63` | After | 60.50 | -30.80 | -323.60 | 0.0 |
| `Fall_64` | After | 68.00 | -27.20 | -318.00 | 0.0 |
| `Fall_65` | After | 74.00 | -27.20 | -323.50 | 0.0 |
| `Fall_66` | After | 75.00 | -7.20 | -304.50 | 0.0 |
| `Fall_67` | After | 73.00 | -7.20 | -300.00 | 0.0 |
| `Fall_68` | After | 79.00 | -7.20 | -306.00 | 0.0 |
| `Fall_69` | After | 71.40 | -7.00 | -290.50 | 0.0 |
| `Fall_70` | After | 67.60 | -7.00 | -279.00 | 0.0 |

### MasonsGallery

| Marker | State | X | Y | Z | Yaw |
| --- | --- | --- | --- | --- | --- |
| `Crumble_81` | After | 66.00 | -2.00 | -225.40 | 0.0 |
| `Crumble_82` | After | 67.30 | -2.00 | -221.50 | 0.0 |
| `Crumble_83` | After | 65.20 | -1.00 | -210.20 | 0.0 |
| `Blade_81` | After | 66.00 | 5.90 | -196.00 | 0.0 |
| `Blade_82` | After | 66.00 | 5.90 | -189.50 | 0.0 |
| `Dart_81` | After | 63.50 | 1.40 | -182.50 | -90.0 |
| `Dart_82` | After | 68.50 | 1.40 | -182.50 | 90.0 |
| `Torch_81` | After | 64.62 | -7.72 | -263.74 | 0.0 |
| `Torch_82` | After | 69.83 | -5.24 | -255.56 | 0.0 |
| `Torch_83` | After | 65.52 | -1.37 | -242.51 | 0.0 |
| `Torch_84` | After | 68.34 | 1.00 | -233.34 | 0.0 |
| `Torch_85` | After | 65.41 | 6.16 | -165.42 | 0.0 |
| `Torch_86` | After | 69.63 | 9.00 | -154.36 | 0.0 |
| `Torch_87` | After | 54.19 | 18.00 | -95.11 | 0.0 |
| `Torch_88` | After | 47.85 | 18.45 | -84.50 | 0.0 |
| `Torch_89` | After | 20.80 | 18.87 | -71.20 | 0.0 |
| `Torch_90` | After | 12.29 | 19.53 | -58.04 | 0.0 |
| `Torch_91` | After | 3.49 | 19.90 | -53.41 | 0.0 |
| `Torch_92` | After | -1.83 | 21.06 | -44.00 | 0.0 |
| `Torch_93` | After | 1.83 | 24.87 | -33.20 | 0.0 |
| `Torch_94` | After | 63.95 | 3.10 | -199.40 | 0.0 |
| `Torch_95` | After | 68.05 | 3.10 | -193.00 | 0.0 |
| `Torch_96` | After | 63.95 | 3.10 | -186.00 | 0.0 |
| `Torch_97` | After | 68.05 | 3.10 | -178.80 | 0.0 |
| `Torch_98` | After | 62.90 | 3.40 | -203.65 | 0.0 |
| `Torch_99` | After | 69.00 | 3.40 | -174.40 | 0.0 |
| `Torch_100` | After | 58.70 | 0.60 | -226.00 | 0.0 |
| `Torch_101` | After | 73.40 | 0.80 | -216.00 | 0.0 |
| `Torch_102` | After | 58.60 | 1.60 | -207.80 | 0.0 |
| `Torch_103` | After | 58.00 | 10.00 | -141.50 | 0.0 |
| `Torch_104` | After | 57.40 | 9.60 | -115.00 | 0.0 |
| `Torch_105` | After | 70.60 | 9.60 | -112.80 | 0.0 |
| `Torch_106` | After | 57.60 | 18.60 | -103.40 | 0.0 |
| `Torch_107` | After | 36.00 | 19.20 | -85.10 | 0.0 |
| `Torch_108` | After | 46.50 | 19.00 | -76.40 | 0.0 |
| `Brazier_81` | After | 59.60 | 7.30 | -122.60 | 0.0 |
| `Brazier_82` | After | 76.60 | 7.30 | -134.60 | 0.0 |
| `Brazier_83` | After | 26.60 | 16.80 | -80.80 | 0.0 |
| `Brazier_84` | After | 43.00 | 16.80 | -72.40 | 0.0 |
| `Fall_81` | After | 67.60 | -2.60 | -255.00 | 0.0 |
| `Fall_82` | After | 66.40 | 1.60 | -238.00 | 0.0 |
| `Fall_83` | After | 66.00 | 6.60 | -218.00 | 0.0 |
| `Fall_84` | After | 67.40 | 7.80 | -166.00 | 0.0 |
| `Fall_85` | After | 68.00 | 16.00 | -146.00 | 0.0 |
| `Fall_86` | After | 66.00 | 16.40 | -129.00 | 0.0 |
| `Fall_87` | After | 64.00 | 18.00 | -104.00 | 0.0 |
| `Fall_88` | After | 52.00 | 19.20 | -91.00 | 0.0 |
| `Fall_89` | After | 36.00 | 21.00 | -78.00 | 0.0 |
| `Fall_90` | After | 15.00 | 20.40 | -63.50 | 0.0 |
| `Fall_91` | After | 0.00 | 25.60 | -36.00 | 0.0 |
| `Fall_92` | After | 0.00 | 31.40 | -20.00 | 0.0 |
| `Shaft_81` | After | 69.40 | 24.50 | -103.40 | 0.0 |
| `Shaft_82` | After | 35.60 | 25.90 | -77.20 | 0.0 |
| `Dawn_1` | After | 0.00 | 31.00 | -3.00 | 0.0 |

### Vista

| Marker | State | X | Y | Z | Yaw |
| --- | --- | --- | --- | --- | --- |

## Triangles

Visible ones, collision not counted. An area is cut into pieces of about 15 m, so only a part is drawn at a time.

| Area | Always | Before | After |
| --- | --- | --- | --- |
| `Outside` | 312,738 | 0 | 5,812 |
| `Gatehall` | 105,684 | 0 | 0 |
| `Carvings` | 300,788 | 0 | 0 |
| `GreatStair` | 176,397 | 0 | 0 |
| `Causeway` | 358,616 | 39,492 | 14,966 |
| `Undercroft` | 358,145 | 3,156 | 13,816 |
| `RelicChamber` | 189,564 | 616 | 12,306 |
| `MasonsStair` | 179,233 | 0 | 0 |
| `MasonsGallery` | 314,906 | 0 | 0 |
| `Vista` | 116,258 | 0 | 0 |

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
