# Figures

A `Figure` is a body as it is seen: skeleton, meshes, materials, face, and the `Animator` that moves it. `FigureStore` makes them. Actors, the hall of heroes and the title use the same ones.

## What a model has to bring

The scripts in `Scripts/Support/Characters/` write one `.glb` per character, and the game finds everything in it by name:

- **Bones** of one humanoid skeleton. `WeaponR` and `WeaponL` hang in the hands, with Y along the blade. Everything called `Hair_<group>_<n>` and `Cloth_<name>_<chain>_<n>` swings, everything called `Jiggle_<part><side>` bounces, and `Half_<bone>` turns half as far as that bone.
- **Meshes** `Face` with the expressions as morphs, `Shoulders` with those for spread and raised arms if the body needs them, `Weapon...` for whatever is held, and materials named after the kind of surface (`Skin`, `Outfit`, `Hair`, `Fur`, `Eyes`, `Glow`), which `FigureShaders` replaces with its own.
- **Clips** `Idle`, `Walk` and `Run` for everybody. Companions also have `Ready`, `Talk`, `Greet`, `Charm`, `Strike` and `Cheer` of their own.

A clip that a model lacks is taken from `Assets/Animations/Common.glb`. `CastMember.Shared` lists those of them that are worth showing in the hall. The shared `Sit` is for a chair, and hands laid for one body sink into another's legs, so whoever sits on a log has their own (`seats.Seat`): fitted to the height of the log, with the hips far enough back that the distance the game moves a sitter puts them over the middle of it. Nobody sits evenly: they lean on forearms that are lowered until the sleeve touches the thigh, and that are laid there again in every frame, so chest and knees can move below them without hands sinking in. A stance can have gestures of its own, named after it (`Sit` and `SitTalk`), which `Stage.Say` lays over the upper body of whoever talks in it; the shared ones are never used for this. Clips whose hands are empty are listed in `ClipBook.IsBare`. The moments at which blows land are written beside the clips in the scripts (`beats`) and have to be repeated in `BlowBook`, `FoeBook` and `NoiseCues`.

## How movements are mixed

`Animator` works in layers, from the bottom: a gait or stance that repeats, blended by speed and played as fast as the feet need so that they do not slide; an act that plays once, fades in and out and can be held at its end; an overlay on the upper body for the raised guard; a knock that bends the spine and springs back; the turn of the head toward whatever is looked at. Loops with different lengths run in step with each other, so that a walk turns into a run on the same foot.

`JointAt` tells where a joint is at any time of a clip without showing it. The reach of blows and the place of a planted sword come from there.

Movements that go somewhere (leaps, steps through a door, a climb over an edge) keep the hips over the root, and the game moves the actor. Their feet are told in the world, against the way the actor is meant to take, so they only stand still if the game follows it: `through`, `edging` and `leaping` in `feats.py`, `breaking` in `stands.py`, `way_up` in `raids.py`. In a jump the clip only shows the body in the air, and the game lifts it. A clip whose hips still end more than a quarter of the hip height away from their start is kept in place by `ClipReel`, which hands out the way as drift; actors throw that away.

Whoever lies dead ends in a pose that rests on the floor by the skin (`Fighter.lying`), so that `LieDead` can hold the last moment of the fall.

## Faces

A character's script shapes its head with the base mesh's targets, which cannot reach every proportion. It can add a face of its own (`sculpt`, in `Scripts/Support/Characters/faces.py`): named points of the skin are moved by set distances, a smooth field carries everything between them, the small hollows and ridges of cheeks and chin are planed away, and `lower` shortens and tapers the face below the nose by height. The nose is left as the targets make it, since a fitted or planed nose stops looking real. Expressions go through the same field, so that lids still meet. The same entry places the teeth and tongue, which the base mesh leaves badly for talking: the upper teeth never show and the tongue stays behind when the jaw drops. A head with hollow cheeks but without such an entry has its mouth set right by `faces.Mouth`: the pocket behind the lips is made for round cheeks, would come out through hollow ones, and falls before the teeth as the mouth opens. It also moves the whole mouth forward where a strong jaw asks for it, since the target for that parts the lips.

A beard and bushy brows are surfaces of the `Face` mesh that use the hair material. Each lock follows the skin where it grows, through every expression, so a beard opens with the mouth and nothing shows through it.

## Combed hair

Short hair and beards are not made of single locks but combed as one mass (`groom.py`). A region of the skin, told by the angle around the head and the height from the eyes, is lifted into a closed shape. A direction of combing gives it coordinates along and across the strands, which carry the relief and the strand picture. Loose locks laid over it break up the outline, and most of their light is that of the mass, so that they do not look like straw. The direction may turn but never circle, or the strands form rings like those in wood; hair combed forward therefore has its strands running on up the back of the head.

Long manes are drawn by `tresses.py`, with such a mass close to the head below them.

Long hair that is to lie heavy, as the champion's, is carved in masses by `mane.py`, on top of `falls.py`, which takes hair down over shoulders and back, above the skin and whatever is worn there. Ways are laid from the parting to the tips, and the hair between them is one ridged surface above that parts into broad pointed locks further down. On each side one mass falls before the shoulder, one onto it and one behind it, so that no gap opens beside the neck. Ways must not cross, and every mass begins at the parting: hair that begins in the middle of other hair looks like a shingle. On top of the head all of it lies close to the skull, and the front edge lies on temple, cheek and jaw and covers the ears, since hair that stands off there makes the face look wide. The fine strands cost no triangles: the shader carves the painted ones into the surface (`HairRelief`).

Ser Aldous's shorter hair is carved the same way: it is swept back in three coats, each shorter than the one below it, and rises slowly out of the skin at the hairline, where painted hairs hide its edge. His beard and brows are carved too (`whiskers.py`), along ways told on the base mesh so that they fit any face. Below them the skin is painted as dark as the beard. His mustache follows the skin along all of its length and not only at its roots, or its ends would dangle before an open mouth.

Such hair goes with the head down to the neck and with the skin of the shoulders below it, so that a turning head never drags it through them, and each lock is bound along its middle line, so that it never crumples. Only the ends hang on chains, which belong to the chest. Its character needs a `TrunkGirth` small enough that the capsule stays below the hair at rest, or it is pushed off the back. `HairSheen` tells how much of the lamps' color its shine takes on, which is little for dark hair to stay dark. Edges and undersides of the locks catch no light from behind, or they would glint like tin; the alpha of their colors tells the shader.

## The women

`women.py` holds what the women among the companions share: the figure, a face that each of them varies, the makeup and the thong below their skirts. A character's script changes only what makes her herself. The reshaping of the face leaves the mouth level, so that the resting expression (`mood`) is all that shows on it, and `unfold` smooths the folds a smile would leave beside it, which make a young face look old. The picture of a thong is laid out by the width of the cloth at every height, so its bands follow the edges, and it repeats the colors and the material of the outfit.

Their skins are not sculpted. Soft light from above is painted into them instead, all but the arms, which are stretched out while it is made and would keep light where they never catch it later.

Their long hair is carved like the champion's (`waves.py`), with waves that begin beside the face. Both the ridges and the rows of the surface gather along those waves, or its strands would break into zigzags, and the locks grow flat toward their points, or they would look like noodles. On the head every coat follows the skull: the front edge lies on temple, cheek and jaw, the ears are covered closely, and the outermost coat stays about two centimeters above the skin, three at the back and a little more where it curls. Only below the jaw does it gain volume (`full`). Where the head is broadest at the back the hair stops following it and falls straight to the shoulder blades, since drawn in at the nape it would look like the rim of a helmet. Hair is made while the arms are stretched out. What is to fall over the shoulder has to be guided in front of it or behind it, or it stays lying where the arm was. Short thick locks before the shoulders stay mostly with the chest (`before`), since chains would crush them against it.

Ornament on belts, bracers and bodices is wrought of real scrolls (`finery.scrolls`), since a painted one is a blur from close by. A snug belt follows the hips instead of bridging them. A skirt panel that falls over boots is told to keep clear of their cuffs, which would otherwise come through it and leave a stain in its picture.

## The strong men

`men.py` gives the champion and Ser Aldous what the base mesh's targets do not reach. `widen` moves shoulders and arms together with their joints, outward or inward and up or down, so that they slope and the arms hang clear of the ribs. The ribs follow, from nothing at the waist, and the skeleton is made anew. `harden` gives Ser Aldous a jaw with corners, a square chin and a neck as wide as the jaw, told on the base mesh so that they sit right on any head. It is used sparingly: a jaw wider than the cheekbones makes a brick of the head. Neither wears lashes or a line around the eyes, which make such a face look painted.

The champion is sculpted. `flesh.py` makes his skin finer and lets his arms hang, as they are seen most of the time, and `muscles.py` lays his muscles and the forms of his face on it, after chest and belly have been made plain: cushions that touch, with narrow valleys between them. His arms are as long as the soldier's for his height, and the forearm is nearly as thick as the arm above it, or the biceps would look like a ball stuck onto it. The game draws a coarser skin, whose normal map holds the finer form. Because the light of the game is too flat to show it, light from above and from before every side is baked onto the sculpt and painted into the skin, and what lies deep is darker and matte. Lines painted where muscles should part look like a costume instead. Of Ser Aldous only the face is sculpted that way (`face` in `fenn.py`), with a nose that is bent a little to one side, since nothing makes a face look as generic as two halves that are alike. Where the joints of a raised arm turn the skin too far, and in and around the mouth, the red of the surface map keeps away the light from behind.

His body and all he wears are measured for a man of two meters. He only grows to his real size when his file is written (`stature`), so clips divide lengths given in meters of the game by that size (`Fighter.height`), and his sword is made smaller to begin with, since it is still the one he had before.

Shoulders as heavy as his would shrink toward the joint when an arm is raised, and the edge of the chest would stand before it like the rim of a breastplate. So the skin there bends with a bone that turns half as far as the arm (`Skeleton.halve`), his shoulders rise more with the arms than other people's (`rise`), and two shapes for each arm draw the chest out, one for a spread arm and one for a raised one. They are worked out from moments of his own clips (`Flesh.relaxed`, `bends`), and `JointSkin` mixes them by where the arm points. What is painted dark between arm and chest takes on the color around it along with them, which the vertices carry, since it then lies in the open.

## Hands and clothes

The grip of a sword lies aslant in the fist, since a blade held straight across the hand bends the wrist whenever it hangs or points. A pose names that angle (`slant`): most when the blade hangs, least when it is raised. `Idle` of the soldiers and of the champion is worked out the other way round from other poses (`stood_easy` in `squad.py`): the arm is hung by gravity first, and the sword points wherever a nearly straight wrist then holds it. The champion's empty arm is told by its joints there (`resting_hand`), since a place for the hand alone leaves open how the arm shows its muscles.

The soldiers of the Chain have arms far longer than a person's, so places for their hands, thought out for human arms, would push the elbows out to the shoulders. `limbs.py` tells their arms and the Headsman's by the joints instead: how far the upper arm swings, stands off and rolls, and how far the elbow bends. What is held is given the direction it should point in, and the wrist follows only as far as a real one turns. A second hand on a haft is then laid onto it, wherever the first one carries it.

A hand that rests on the body is not placed by numbers alone. `Fighter.touching` brings it closer from outside until it meets cloth, skin or hair, and closes the fingers until they lie there too. Such a hand is told from the hips or the head, so that it stays where it touches while the chest breathes.

`press` in `fitting.py` pushes a garment below whatever is worn over it, and `rigid` keeps armor from bending with the arms. The top of a cloak is `still`: it stays on the armor below it and only the rest swings.

## Colors of the hero

Skin, hair and eyes are painted in the middle tones named by `Palette.PaintedSkin` and `Palette.PaintedIris`, and the shaders carry the difference to the chosen color onto the whole texture. Hair is painted in grey. The brows and stubble are marked in the blue channel of the surface map and follow the hair. The two bodies of the hero use the same three numbers, which is why the colors survive the change.

## Hair and cloth

`SwingRig` hangs all chains into one spring simulator with capsules along the limbs, as thick as the body and clothes of that character make them (`LegGirth`, `TrunkGirth`, `ArmGirth`). The capsules of the trunk are round and much deeper than a back, so long hair would bulge over them, and those of the upper arms would lift it off. Hair that hangs behind somebody ignores both and has slimmer ones side by side along the back instead, fitted so that it just touches them as it was modelled. No capsule reaches as far out as a bust or a seat, so each side of both has a ball that bounces with it, or hair that falls in front and panels that hang behind would sink in. A plane at the feet keeps what hangs from a fallen body on the ground. It works in world space, so running makes hair stream by itself. Who runs on the spot in the hall gets a headwind instead, which cloth follows far less than hair, so that skirts stay where they belong; a cloak follows it more, or the legs would kick through. After an actor is put somewhere else the springs are reset, or they would whip across the room.

Somebody with `HasFlowingHair` has softer springs, a slow breeze of their own so that the hair lives while they stand, and gentler strand shading, since the coarse strand picture makes a great mane look like straw. Their hair has to keep to the head: its chains begin below the chin and belong to the chest, since hair that hangs from the head passes through the body of whoever leans forward and looks ahead, and the breeze stays slight, since a stronger one holds the whole mane out to one side.

Somebody with `HasFlowingSkirt` has lighter, looser springs on the panels that hang from the belt (not on a banner or other cloth), and the breeze moves them too. How hard a wind they feel is capped, since a running headwind would otherwise fling them back out of sight. What is worn below the panels is part of the body mesh's outfit, so a wide swing never uncovers chest or groin. Panels that swing are marked `sways` in the character's script, as rags and things held in the hand are, which leaves them out when the skin is shaded, or their shadow would stay on the legs.

## What bounces

A body with `Jiggle_` bones (the bust and the seat of the women) has them moved by `Jiggle`, each as a weight on a short spring (`Bounce`). It lags when the body changes its speed and not while the speed is steady, has no pull of its own, so the shape at rest is the modelled one, and stays within two centimeters, which the cloth over it can follow. It advances with the body, by the clock of its world. `jiggle_bones` in the scripts gives the bones their share of the skin, gives whatever lies on the skin the share of the skin below it so that the two cannot part, and leaves the middle of the chest still. Cloth that spans the gap there goes along with both sides and not with the ribs behind it, or the skin would slide over its edge whenever the back bends.

Shadows of hair are off: on a face, the shadows of single locks look like dirt.
