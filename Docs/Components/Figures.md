# Figures

A `Figure` is a body as it is seen: skeleton, meshes, materials, face, and the `Animator` that moves it. `FigureStore` makes them. Actors, the hall of heroes and the title use the same ones.

## What a model has to bring

The scripts in `Scripts/Support/Characters/` write one `.glb` per character, and the game finds everything in it by name:

- **Bones** of one humanoid skeleton. `WeaponR` and `WeaponL` hang in the hands, with Y along the blade. Everything called `Hair_<group>_<n>` and `Cloth_<name>_<chain>_<n>` swings.
- **Meshes** `Face` with the expressions as morphs, `Weapon...` for whatever is held, and materials named after the kind of surface (`Skin`, `Outfit`, `Hair`, `Fur`, `Eyes`, `Glow`), which `FigureShaders` replaces with its own.
- **Clips** `Idle`, `Walk` and `Run` for everybody. Companions also have `Ready`, `Talk`, `Greet`, `Charm`, `Strike` and `Cheer` of their own.

A clip that a model lacks is taken from `Assets/Animations/Common.glb`. `CastMember.Shared` lists those of them that are worth showing in the hall. The moments at which blows land are written beside the clips in the scripts (`beats`) and have to be repeated in `BlowBook`, `FoeBook` and `NoiseCues`.

## How movements are mixed

`Animator` works in layers, from the bottom: a gait or stance that repeats, blended by speed and played as fast as the feet need so that they do not slide; an act that plays once, fades in and out and can be held at its end; an overlay on the upper body for the raised guard; a knock that bends the spine and springs back; the turn of the head toward whatever is looked at. Loops with different lengths run in step with each other, so that a walk turns into a run on the same foot.

`JointAt` tells where a joint is at any time of a clip without showing it. The reach of blows and the place of a planted sword come from there.

## Colors of the hero

Skin, hair and eyes are painted in the middle tones named by `Palette.PaintedSkin` and `Palette.PaintedIris`, and the shaders carry the difference to the chosen color onto the whole texture. Hair is painted in grey. The brows and stubble are marked in the blue channel of the surface map and follow the hair. The two bodies of the hero use the same three numbers, which is why the colors survive the change.

## Hair and cloth

`SwingRig` hangs all chains into one spring simulator with capsules along the limbs, as thick as the clothes of that character make them (`LegGirth`, `TrunkGirth`). It works in world space, so running makes hair stream by itself. Who runs on the spot in the hall gets a headwind instead, which cloth follows far less than hair, so that skirts stay where they belong. After an actor is put somewhere else the springs are reset, or they would whip across the room.

Shadows of hair are off: on a face, the shadows of single locks look like dirt.
