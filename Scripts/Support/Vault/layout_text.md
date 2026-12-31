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
- Extra markers that the spec does not have: `Campfire`, `Log_1` to `Log_3` (places of the camp props) `Shaft_*` (openings of the broken vault and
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
- `Assets/Capital/Highcrown.glb` holds the valley, the burning city, villages, woods and the ranges around it all in their true size. It has no collision and no markers. `Capital` in the
  game puts it where the camp looks over the valley at the gate of the city, and the far plane of the camera reaches to its end.
- From the inside it is seen only through the great doors and through the opening of the masons above them.

