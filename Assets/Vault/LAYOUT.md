# The Founder's Vault: layout

Written by `Scripts/Support/Vault/layout_doc.py` out of the numbers the level is built from. Do not edit by hand; edit `layout_text.md` there.

All positions are absolute Godot coordinates in meters. The origin is the threshold of the great doors, -Z leads into the temple.
Instance every area at the origin. Hide and remove the state that is not played (`Before` or `After`), collision included: the
collision of a state lies under its node.

## How to use the files

- Areas: `Outside`, `Gatehall`, `Carvings`, `GreatStair`, `Causeway`, `Undercroft`, `RelicChamber` (`.glb`). Top nodes `Always`, `Before`, `After`.
- Collision: static bodies named `<State>_<Group>` (groups `Floor`, `Walls`, `Columns`, `Parapets`, `Rubble`, `Route`, `Ground`, `Statues`, ...) on layer 1.
- Torch and brazier BODIES are part of the areas. `Torch_*` and `Brazier_*` mark the flame only: add fire, light and sound there. The models
  `Props/Torch.glb` and `Props/Brazier.glb` are for places you make up yourself (their origin: torch at the flame, brazier at the floor).
- `Props/Chandelier.glb` has empty nodes `Candle_1` to `Candle_12` where its flames belong. They move with it.
- Water, mist, grass and leaves are part of the areas and move by themselves. The spikes of the hall lie in the pits under `After`.
- Extra markers that the spec does not have: `Campfire`, `Log_1`, `Log_2` (places of the camp props) and `Shaft_*` (openings of the broken vault,
  for a spot light straight down with volumetric fog).
- Props that stand in the way (`DoorGreat`, `DoorBeam`, `CrumbleSlab`, `Chandelier`, `Grate`, `Log`, `Brazier`, `Rubble_*`) carry a static body named `<Prop>Body`
  with an exact shape. When you move them with an AnimatableBody3D or RigidBody3D, take the shape from it and free it.
- Doors: hinge at x -3 and 3, z -0.6. `Door_Great_R` is turned by 180 degrees; the leaf is symmetric. To open into the gatehall, turn L by +90 and R by -90 degrees
  around Y on top of the marker rotation.
- Blades swing around the local Z of their marker. The corridor C2 runs along X, so its two markers are turned by 90 degrees.
- Darts fly along the local -Z of the marker. The mouths stand in the wall face, 1.2 m over the floor.
- Grates: local +Z looks into the chamber.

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
| Relic | RelicChamber | (0.60, 0.53, 0.76), 0.9 | 1.35 | 0.010, (0.65, 0.60, 0.95) | none |

- Moon at night: color (0.62, 0.68, 1.0), energy 1.1, rotation (-43, -23, 0) degrees. Sun at dawn: (1.0, 0.72, 0.45), energy 1.9, rotation (-15, 50, 0).
- Flames: about (1.0, 0.55, 0.22). Torch: energy 4, range 13. Brazier: 7, range 18. The bowls in the hands of the four statues (`Brazier_41` to `Brazier_44`): 14, range 34,
  with a flame about 4 m high. Chandelier: 9, range 30. `Shaft_*`: spot light of energy 14 straight down in the color of the sky.
- A soft violet light belongs at the Wellstone as long as it is whole.
- **Let only the nearest 4 to 6 flames cast shadows.** Every shadow of an omni light draws the walls around it again, and that costs more than all the rest.
- A flame shader should set `fog_disabled`, or the far flames of the causeway sink into the fog.
- The baked occlusion is in the vertex colors and works on the ambient light in the shaders already.

## Sky and vista

- `Assets/Sky/storm_night.jpg` (Before) and `Assets/Sky/first_light.jpg` (After) are for a `PanoramaSkyMaterial` without any rotation. The fires of Highcrown and the first light
  stand in the direction (+X, +Z), over the city, as it is seen from the forecourt and the camp.
- `Assets/Vault/Vista.glb` holds the valley, the burning city, villages, woods and the ranges around it all, 2 km in every direction. It has no collision and no markers. Instance it at the origin and show
  it whenever one can look outside. The far plane of the camera has to be at least 3000 m there.
- Inside, nothing of it is seen, except through the openings of the vaults in `After` (`Shaft_*` in the hall, three holes in the dome), which look into the sky.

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
| Flight 2 | x -9..3, z -107.5..-112 | -12 to -18 | 8 | north wall, only Before |
| L2, the balcony | x 3..15, z -100..-112 | -18 | 8 | a fight happens here |
| Flight 3 | x 10.5..15, z -100..-88 | -18 to -24 | 8 | east wall |
| L3 | x 9..15, z -82..-88 | -24 | -7.2 |  |
| Flight 4 | x 9..-9, z -82..-86.5 | -24 to -30 | -7.2 | south wall |
| Floor of the shaft | x -15..15, z -82..-112 | -30 | 8 | exit arch x -2.5..2.5 at z -112..-114 |
| Causeway | x -32..32, z -114..-190 | -30 (bridge) | about 0 | bridge x -3..3, platform x -9..9, z -142..-160, catch floor at -75 |
| Stair to the undercroft | x -2..2, z -190..-198 | -30 to -34 | 5.6 over the floor |  |
| U1 | x -6..6, z -198..-208 | -34 | -25 |  |
| C1 | x -2.5..2.5, z -208..-224 | -34 | -27.5 | After: pit with a floor at -46 |
| U2, the cistern | x -13..13, z -224..-246 | -34 (Before) | -25 | After: water at -38, floor of the basin at -45 |
| C2 | x 13..27, z -232.5..-237.5 | -34 | -27.5 | runs along X |
| U3, the ossuary | x 27..41, z -228..-242 | -34 | -25 |  |
| C3 | x 31.5..36.5, z -242..-262 | -34 | -27.5 |  |
| Stair to the chamber | x 31.5..36.5, z -262..-268 | -34 to -36 | -27.5 |  |
| Entrance | x 32..36, z -268..-270 | -36 | -30.8 |  |
| Relic chamber | center (34, -290), radius 20 | -36 | -10 (dome) | dais radius 5 at -35, altar 2.2 x 1.4 m, top at -34 |
| Passages | 4 wide, 6 deep at W, NW, NE, E | -36 | -31 | centers of their floor: W (11.0, -290.0); NW (17.7, -306.3); NE (50.3, -306.3); E (57.0, -290.0) |

## The course on the way out, in order

Every platform is flat. `check.py` proves gaps (at most 4.8 m), heights (at most 2.0 to jump, 3.2 to grab) and landings.

1. Relic chamber to C3 (stair up from -36 to -34). Three pairs of darts at z -258, -253, -248.
2. Ossuary, then C2 with the blades at x 23 and x 17.
3. Cistern, from the east door to the south door:

| # | Platform | X | Top Y | Z | Size X | Size Z |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | East door ledge | 12.2 | -34 | -235 | 1.6 | 5 |
| 2 | Slab 1 | 6.3 | -33.6 | -235.6 | 3 | 3 |
| 3 | Pillar 2 | 0.4 | -32.6 | -239.4 | 2.8 | 2.8 |
| 4 | Slab 3 | -5.9 | -34 | -237.9 | 3 | 3 |
| 5 | Pillar 4 (grab) | -11 | -31 | -238.4 | 3 | 3 |
| 6 | Pillar 5 | -11.1 | -32 | -232.4 | 2.8 | 2.8 |
| 7 | Pillar 6 | -10.9 | -33 | -226.6 | 2.8 | 2.8 |
| 8 | Slab 7 | -5.2 | -33.6 | -226.9 | 2.6 | 2.6 |
| 9 | South door ledge | 0 | -34 | -224.9 | 5 | 1.8 |

4. C1, five crumbling slabs over the pit (from `Crumble_Corridor_5` to `Crumble_Corridor_1`).
5. U1, the stair up to the far gate, then the north bridge: whole pieces z -190..-185.5, z -181.5..-178.5, z -172.4..-170; open gaps z -185.5..-181.5, z -170..-166; slabs `Crumble_Bridge_1..4`.
6. Central platform (fight). Leave it at its south east corner, where the parapet is broken, over the statue of the smith:

| # | Platform | X | Top Y | Z | Size X | Size Z |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Broken pier | 12.5 | -29 | -138 | 2.6 | 2.6 |
| 2 | Bowl of the smith | 11 | -27.5 | -132 | 4 | 4 |
| 3 | Bracer (forearm) | 14.2 | -25.7 | -132.6 | 2.2 | 2.2 |
| 4 | Elbow | 16.6 | -24.1 | -133.05 | 2.2 | 2.1 |
| 5 | Shoulder (grab) | 16.6 | -21 | -129.6 | 3 | 3 |
| 6 | Fallen beam | 12.2 | -23 | -122.6 | 2.8 | 2.8 |
| 7 | Wall ledge | 7 | -25 | -117 | 3.2 | 3.2 |

   Then down to the stub of the bridge (x -3..3, y -30, z -118..-112).
7. Great stair, lower part, from the west end of the south wall: the stump of flight 4, two fallen blocks, a piece of the flight (x 3..5.5, y -26.00..-25.17), then L3 (from x 8.7):

| # | Platform | X | Top Y | Z | Size X | Size Z |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Fallen block A | -5.4 | -28 | -84.3 | 2.5 | 3.8 |
| 2 | Fallen block B | -1.75 | -26 | -84.3 | 2.5 | 3.8 |

8. Flight 3 to L2 (fight). From its south west corner (3, -18, -100) to the chandelier, to the leaning column, to L1 at its corner (-9, -12, -106):

| # | Platform | X | Top Y | Z | Size X | Size Z |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Chandelier (round, radius 2.5) | 0 | -16 | -97 | 5 | 5 |
| 2 | Leaning column | -6 | -14 | -102 | 2.6 | 2.6 |

9. Flight 1 as five crumbling slabs in steps of 1 m (`Crumble_Stair_1..5`), L0, the arch.
10. Hall of Carvings: pits at z -74..-70, z -60..-56, z -46..-42 (spikes up to y -10, floor at -11) and blades at z -66, -52, -40. Rubble closes the side aisles beside the blades.
11. Stair, gatehall (fight), the barred doors, the camp.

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
| `DoorBeam` | After | 0.00 | 2.20 | -1.75 | 0.0 |
| `Fall_11` | After | -3.00 | 9.60 | -7.00 | 0.0 |
| `Fall_12` | After | 2.40 | 9.60 | -13.00 | 0.0 |
| `Fall_13` | After | 6.40 | 9.60 | -8.00 | 0.0 |
| `Fall_14` | After | -6.20 | 9.60 | -17.50 | 0.0 |
| `Fall_15` | After | 0.00 | 1.80 | -29.00 | 0.0 |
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
| `Blade_3` | After | 0.00 | -0.30 | -66.00 | 0.0 |
| `Blade_4` | After | 0.00 | -0.30 | -52.00 | 0.0 |
| `Blade_5` | After | 0.00 | -0.30 | -40.00 | 0.0 |
| `Fall_21` | After | -3.40 | 5.60 | -76.00 | 0.0 |
| `Fall_22` | After | 2.60 | 6.00 | -63.00 | 0.0 |
| `Fall_23` | After | -2.00 | 6.20 | -55.00 | 0.0 |
| `Fall_24` | After | 6.50 | 5.00 | -48.00 | 0.0 |
| `Fall_25` | After | 0.50 | 6.20 | -37.50 | 0.0 |
| `Fall_26` | After | -6.80 | 5.00 | -68.00 | 0.0 |
| `Shaft_21` | After | 2.60 | 6.60 | -47.00 | 0.0 |
| `Shaft_22` | After | -2.80 | 6.60 | -62.00 | 0.0 |
| `Shaft_23` | After | 1.80 | 6.60 | -72.00 | 0.0 |
| `Torch_21` | Always | -8.45 | -2.60 | -46.75 | 0.0 |
| `Torch_22` | Always | 8.45 | -2.60 | -54.25 | 0.0 |
| `Torch_23` | Always | -8.45 | -2.60 | -61.75 | 0.0 |
| `Torch_24` | Always | 8.45 | -2.60 | -69.25 | 0.0 |
| `Torch_25` | Always | -4.20 | -2.60 | -34.55 | 0.0 |
| `Torch_26` | Always | 4.20 | -2.60 | -34.55 | 0.0 |
| `Torch_27` | Always | -3.40 | -2.60 | -79.45 | 0.0 |
| `Torch_28` | Always | 3.40 | -2.60 | -79.45 | 0.0 |
| `Brazier_21` | Always | 8.10 | -4.55 | -43.00 | 0.0 |
| `Brazier_22` | Always | -8.10 | -4.55 | -50.50 | 0.0 |
| `Brazier_23` | Always | 8.10 | -4.55 | -58.00 | 0.0 |
| `Brazier_24` | Always | -8.10 | -4.55 | -65.50 | 0.0 |
| `Brazier_25` | Always | 8.10 | -4.55 | -73.00 | 0.0 |

### GreatStair

| Marker | State | X | Y | Z | Yaw |
| --- | --- | --- | --- | --- | --- |
| `Crumble_Stair_1` | After | -12.50 | -11.00 | -103.85 | 0.0 |
| `Crumble_Stair_2` | After | -13.10 | -10.00 | -100.20 | 0.0 |
| `Crumble_Stair_3` | After | -12.40 | -9.00 | -96.50 | 0.0 |
| `Crumble_Stair_4` | After | -13.10 | -8.00 | -92.80 | 0.0 |
| `Crumble_Stair_5` | After | -12.50 | -7.00 | -89.15 | 0.0 |
| `Fall_31` | After | -5.00 | 7.00 | -92.00 | 0.0 |
| `Fall_32` | After | 6.00 | 7.00 | -104.00 | 0.0 |
| `Fall_33` | After | -11.00 | 7.00 | -99.00 | 0.0 |
| `Fall_34` | After | 1.00 | 7.00 | -89.00 | 0.0 |
| `Fall_35` | After | 12.00 | 7.00 | -94.00 | 0.0 |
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
| `Crumble_Bridge_1` | After | 0.60 | -30.00 | -177.00 | 0.0 |
| `Crumble_Bridge_2` | After | -0.60 | -30.00 | -173.90 | 0.0 |
| `Crumble_Bridge_3` | After | 0.50 | -30.00 | -164.50 | 0.0 |
| `Crumble_Bridge_4` | After | -0.50 | -30.00 | -161.50 | 0.0 |
| `Fall_41` | After | -4.00 | -2.00 | -150.00 | 0.0 |
| `Fall_42` | After | 5.00 | -2.00 | -156.00 | 0.0 |
| `Fall_43` | After | 0.00 | -2.00 | -172.00 | 0.0 |
| `Fall_44` | After | 9.00 | -2.00 | -126.00 | 0.0 |
| `Fall_45` | After | -6.00 | -2.00 | -183.00 | 0.0 |
| `Fall_46` | After | 14.00 | -2.00 | -140.00 | 0.0 |
| `Brazier_41` | Before | 11.00 | -26.90 | -132.00 | 0.0 |
| `Brazier_42` | Always | -11.00 | -26.90 | -132.00 | 0.0 |
| `Brazier_43` | Always | 11.00 | -26.90 | -170.00 | 0.0 |
| `Brazier_44` | Always | -11.00 | -26.90 | -170.00 | 0.0 |
| `Brazier_45` | Always | -7.40 | -28.55 | -143.60 | 0.0 |
| `Brazier_46` | Always | -7.40 | -28.55 | -158.40 | 0.0 |
| `Brazier_47` | Always | 7.40 | -28.55 | -158.40 | 0.0 |
| `Torch_41` | Always | -3.70 | -26.70 | -114.55 | 0.0 |
| `Torch_42` | Always | 3.70 | -26.70 | -114.55 | 0.0 |
| `Torch_43` | Always | -3.20 | -26.70 | -189.45 | 0.0 |
| `Torch_44` | Always | 3.20 | -26.70 | -189.45 | 0.0 |
| `Drip_41` | Always | -14.00 | -2.00 | -140.00 | 0.0 |
| `Drip_42` | Always | 12.00 | -2.00 | -160.00 | 0.0 |
| `Drip_43` | Always | -8.00 | -2.00 | -182.00 | 0.0 |

### Undercroft

| Marker | State | X | Y | Z | Yaw |
| --- | --- | --- | --- | --- | --- |
| `Crumble_Corridor_1` | After | -0.40 | -34.00 | -209.75 | 0.0 |
| `Crumble_Corridor_2` | After | 0.40 | -34.00 | -212.90 | 0.0 |
| `Crumble_Corridor_3` | After | -0.40 | -34.00 | -216.05 | 0.0 |
| `Crumble_Corridor_4` | After | 0.40 | -34.00 | -219.20 | 0.0 |
| `Crumble_Corridor_5` | After | -0.30 | -34.00 | -222.35 | 0.0 |
| `Blade_1` | After | 23.00 | -28.30 | -235.00 | 90.0 |
| `Blade_2` | After | 17.00 | -28.30 | -235.00 | 90.0 |
| `Dart_1` | After | 31.50 | -32.80 | -258.00 | -90.0 |
| `Dart_2` | After | 36.50 | -32.80 | -258.00 | 90.0 |
| `Dart_3` | After | 31.50 | -32.80 | -253.00 | -90.0 |
| `Dart_4` | After | 36.50 | -32.80 | -253.00 | 90.0 |
| `Dart_5` | After | 31.50 | -32.80 | -248.00 | -90.0 |
| `Dart_6` | After | 36.50 | -32.80 | -248.00 | 90.0 |
| `Fall_51` | After | -3.00 | -25.60 | -203.00 | 0.0 |
| `Fall_52` | After | 0.80 | -28.00 | -216.00 | 0.0 |
| `Fall_53` | After | -7.00 | -25.60 | -236.50 | 0.0 |
| `Fall_54` | After | 5.00 | -25.60 | -230.00 | 0.0 |
| `Fall_55` | After | 33.00 | -25.60 | -236.00 | 0.0 |
| `Fall_56` | After | 34.60 | -28.00 | -255.50 | 0.0 |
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
| `Torch_62` | Always | 27.55 | -30.80 | -230.20 | 0.0 |
| `Torch_63` | Always | 40.45 | -30.80 | -235.00 | 0.0 |
| `Torch_64` | Always | 32.05 | -30.80 | -250.50 | 0.0 |
| `Torch_65` | Always | 35.95 | -30.80 | -255.50 | 0.0 |
| `Torch_66` | Always | 32.05 | -31.40 | -264.00 | 0.0 |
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
| `Wellstone` | Always | 34.00 | -33.38 | -290.00 | 0.0 |
| `Torch_71` | Always | 41.44 | -32.40 | -307.97 | 0.0 |
| `Torch_72` | Always | 51.97 | -32.40 | -297.44 | 0.0 |
| `Torch_73` | Always | 51.97 | -32.40 | -282.56 | 0.0 |
| `Torch_74` | Always | 41.44 | -32.40 | -272.03 | 0.0 |
| `Torch_75` | Always | 26.56 | -32.40 | -272.03 | 0.0 |
| `Torch_76` | Always | 16.03 | -32.40 | -282.56 | 0.0 |
| `Torch_77` | Always | 16.03 | -32.40 | -297.44 | 0.0 |
| `Torch_78` | Always | 26.56 | -32.40 | -307.97 | 0.0 |
| `Brazier_71` | Always | 46.45 | -34.55 | -277.55 | 0.0 |
| `Brazier_72` | Always | 21.55 | -34.55 | -277.55 | 0.0 |
| `Brazier_73` | Always | 38.79 | -34.55 | -304.74 | 0.0 |
| `Brazier_74` | Always | 29.21 | -34.55 | -304.74 | 0.0 |
| `Fall_71` | After | 38.00 | -11.60 | -281.00 | 0.0 |
| `Fall_72` | After | 25.00 | -13.00 | -288.00 | 0.0 |
| `Fall_73` | After | 43.00 | -13.00 | -295.00 | 0.0 |
| `Fall_74` | After | 31.00 | -11.00 | -298.00 | 0.0 |

### Vista

| Marker | State | X | Y | Z | Yaw |
| --- | --- | --- | --- | --- | --- |

## Triangles

Visible ones, collision not counted. An area is cut into pieces of about 15 m, so only a part is drawn at a time.

| Area | Always | Before | After |
| --- | --- | --- | --- |
| `Outside` | 309,943 | 0 | 5,812 |
| `Gatehall` | 87,885 | 16,482 | 13,562 |
| `Carvings` | 277,240 | 20,888 | 61,327 |
| `GreatStair` | 155,904 | 12,672 | 22,084 |
| `Causeway` | 318,414 | 35,054 | 14,848 |
| `Undercroft` | 329,046 | 21,900 | 63,874 |
| `RelicChamber` | 170,175 | 616 | 7,534 |
| `Vista` | 116,258 | 0 | 0 |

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
