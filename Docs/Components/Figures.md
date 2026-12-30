# Figures

A `Figure` is a body as it is seen: skeleton, meshes, materials, face, and the `Animator` that moves it. `FigureStore` makes them. Actors, the hall of heroes and the title use the same ones.

## What a model has to bring

The scripts in `Scripts/Support/Characters/` write one `.glb` per character, and the game finds everything in it by name:

- **Bones** of one humanoid skeleton. `WeaponR` and `WeaponL` hang in the hands, with Y along the blade. Everything called `Hair_<group>_<n>` and `Cloth_<name>_<chain>_<n>` swings, and everything called `Jiggle_<part><side>` bounces.
- **Meshes** `Face` with the expressions as morphs, `Weapon...` for whatever is held, and materials named after the kind of surface (`Skin`, `Outfit`, `Hair`, `Fur`, `Eyes`, `Glow`), which `FigureShaders` replaces with its own.
- **Clips** `Idle`, `Walk` and `Run` for everybody. Companions also have `Ready`, `Talk`, `Greet`, `Charm`, `Strike` and `Cheer` of their own.

A clip that a model lacks is taken from `Assets/Animations/Common.glb`. `CastMember.Shared` lists those of them that are worth showing in the hall. The moments at which blows land are written beside the clips in the scripts (`beats`) and have to be repeated in `BlowBook`, `FoeBook` and `NoiseCues`.

## How movements are mixed

`Animator` works in layers, from the bottom: a gait or stance that repeats, blended by speed and played as fast as the feet need so that they do not slide; an act that plays once, fades in and out and can be held at its end; an overlay on the upper body for the raised guard; a knock that bends the spine and springs back; the turn of the head toward whatever is looked at. Loops with different lengths run in step with each other, so that a walk turns into a run on the same foot.

`JointAt` tells where a joint is at any time of a clip without showing it. The reach of blows and the place of a planted sword come from there.

Movements that go somewhere (leaps, steps through a door, a climb over an edge) keep the hips over the root, and the game moves the actor. Their feet are told in the world, against the way the actor is meant to take, so they only stand still if the game follows it: `through`, `edging` and `leaping` in `feats.py`, `breaking` in `stands.py`, `way_up` in `raids.py`. In a jump the clip only shows the body in the air, and the game lifts it. A clip whose hips still end more than a quarter of the hip height away from their start is kept in place by `ClipReel`, which hands out the way as drift; actors throw that away.

Whoever lies dead ends in a pose that rests on the floor by the skin (`Fighter.lying`), so that `LieDead` can hold the last moment of the fall.

## Faces

A character's script shapes its head with the base mesh's targets, which cannot reach every proportion. It can add a face of its own (`sculpt`, in `Scripts/Support/Characters/faces.py`): named points of the skin are moved by set distances, a smooth field carries everything between them, the small hollows and ridges of cheeks and chin are planed away, and `lower` shortens and tapers the face below the nose by height. The nose is left as the targets make it, since a fitted or planed nose stops looking real. Expressions go through the same field, so that lids still meet. The same entry places the teeth and tongue, which the base mesh leaves badly for talking: the upper teeth never show and the tongue stays behind when the jaw drops.

A beard and bushy brows are surfaces of the `Face` mesh that use the hair material. Each lock follows the skin where it grows, through every expression, so a beard opens with the mouth and nothing shows through it.

## Combed hair

Short hair and beards are not made of single locks but combed as one mass (`groom.py`). A region of the skin, told by the angle around the head and the height from the eyes, is lifted into a closed shape. A direction of combing gives it coordinates along and across the strands, which carry the relief and the strand picture. Loose locks laid over it break up the outline, and most of their light is that of the mass, so that they do not look like straw. The direction may turn but never circle, or the strands form rings like those in wood; hair combed forward therefore has its strands running on up the back of the head.

Long manes are drawn by `tresses.py`, with such a mass close to the head below them.

Long hair that is to lie heavy, as the champion's, is made by `falls.py`: its locks are rooted over the crown, share their waves with their neighbors, hang free beside the neck, and slide on over shoulders and back, above the skin and whatever is worn there. It goes with the head down to the neck and with the skin of the shoulders below it, so that a turning head never drags it through them. Only the ends hang on chains, which belong to the chest. A character with such hair needs a `TrunkGirth` small enough that the capsule stays below the hair at rest, or it is pushed off the back.

## The women

`women.py` holds what the women among the companions share: the figure, a face that each of them varies, the makeup, a mane that lies close to the skull, and the thong below their skirts. A character's script changes only what makes her herself. The reshaping of the face leaves the mouth level, so that the resting expression (`mood`) is all that shows on it, and `unfold` smooths the folds a smile would leave beside it, which make a young face look old. The picture of a thong is laid out by the width of the cloth at every height, so its bands follow the edges, and it repeats the colors and the material of the outfit.

Hair is made while the arms are stretched out. What is to fall over the shoulder has to be guided in front of it or behind it, or it stays lying where the arm was.

## The strong men

`men.py` gives the champion and Ser Aldous what the base mesh's targets do not reach. `widen` carries shoulders and arms outward together with their joints: a chest this broad on ordinary shoulders leaves the arms hanging inside the ribs, however the pose holds them. The ribs follow, from nothing at the waist, and the skeleton is made anew. `harden` lays the bones of a man under the face, told on the base mesh so that they sit right on any head: a brow ridge, a jaw with corners, a square chin and a neck as wide as the jaw. Neither wears lashes or a line around the eyes, which make such a face look painted.

## Hands and clothes

The grip of a sword lies aslant in the fist, since a blade held straight across the hand bends the wrist whenever it hangs or points. A pose names that angle (`slant`): most when the blade hangs, least when it is raised. The soldiers' and the champion's `Idle` is worked out the other way round from other poses: the arm is hung by gravity first, and the sword points wherever a straight wrist then holds it.

The soldiers of the Chain have arms far longer than a person's, so places for their hands, thought out for human arms, would push the elbows out to the shoulders. `limbs.py` tells their arms and the Headsman's by the joints instead: how far the upper arm swings, stands off and rolls, and how far the elbow bends. What is held is given the direction it should point in, and the wrist follows only as far as a real one turns. A second hand on a haft is then laid onto it, wherever the first one carries it.

A hand that rests on the body is not placed by numbers alone. `Fighter.touching` brings it closer from outside until it meets cloth, skin or hair, and closes the fingers until they lie there too. Such a hand is told from the hips or the head, so that it stays where it touches while the chest breathes.

`press` in `fitting.py` pushes a garment below whatever is worn over it, and `rigid` keeps armor from bending with the arms. The top of a cloak is `still`: it stays on the armor below it and only the rest swings.

## Colors of the hero

Skin, hair and eyes are painted in the middle tones named by `Palette.PaintedSkin` and `Palette.PaintedIris`, and the shaders carry the difference to the chosen color onto the whole texture. Hair is painted in grey. The brows and stubble are marked in the blue channel of the surface map and follow the hair. The two bodies of the hero use the same three numbers, which is why the colors survive the change.

## Hair and cloth

`SwingRig` hangs all chains into one spring simulator with capsules along the limbs, as thick as the clothes of that character make them (`LegGirth`, `TrunkGirth`). A plane at the feet keeps what hangs from a fallen body on the ground. It works in world space, so running makes hair stream by itself. Who runs on the spot in the hall gets a headwind instead, which cloth follows far less than hair, so that skirts stay where they belong; a cloak follows it more, or the legs would kick through. After an actor is put somewhere else the springs are reset, or they would whip across the room.

Somebody with `HasFlowingHair` has softer springs, a slow breeze of their own so that the hair lives while they stand, and gentler strand shading, since the coarse strand picture makes a great mane look like straw. Their hair has to keep to the head: its chains begin below the chin, and the breeze stays slight, since a stronger one holds the whole mane out to one side.

Somebody with `HasFlowingSkirt` has lighter, looser springs on the panels that hang from the belt (not on a banner or other cloth), and the breeze moves them too. How hard a wind they feel is capped, since a running headwind would otherwise fling them back out of sight. What is worn below the panels is part of the body mesh's outfit, so a wide swing never uncovers chest or groin. Panels that swing are marked `sways` in the character's script, which leaves them out when the skin is shaded, or their shadow would stay on the legs.

## What bounces

A body with `Jiggle_` bones (the bust and the seat of the women) has them moved by `Jiggle`, each as a weight on a short spring (`Bounce`). It lags when the body changes its speed and not while the speed is steady, has no pull of its own, so the shape at rest is the modelled one, and stays within a few centimeters. It advances with the body, by the clock of its world. `jiggle_bones` in the scripts gives the bones their share of the skin, gives whatever lies on the skin the share of the skin below it so that the two cannot part, and leaves the middle of the chest still.

Shadows of hair are off: on a face, the shadows of single locks look like dirt.
