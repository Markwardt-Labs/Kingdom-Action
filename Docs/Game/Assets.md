# Assets from Action-Sim

Draw from the Action-Sim workspace and tailor what is taken to this game's style. This is what is there as of 2026-12-27. Everything under "How to tailor" is *(proposed)*.

## What exists

Action-Sim has very few asset files: two animation libraries and two fonts. Its characters, monsters, weapons, places, sounds and music are all made by code. Reusing "assets" therefore mostly means copying and changing that code.

| What | In Action-Sim | How to tailor |
| --- | --- | --- |
| Animations | `Assets/Animations/UAL1.glb`, `UAL2.glb` | Use as they are and add hand-written moves |
| Body builder | `MeasureBook`, `Physique`, `Anatomy`, `Sculpting/` | New exaggerated measures: lanky man, muscular man, full-busted women of varied builds, comedic builds |
| Armor | `OutfitBook` (the Vanguard outfit has plate) | A hero suit in full, damaged and broken states |
| Faces | `FacePainter`, `FaceBook` | New adult faces: strong jaws and brows with big expressive eyes, as in Maximo. Drop the youthful look |
| Customization | `Wardrobe`, `Appearance` | Skin, eye and hair colors, hairstyles, hats and dyes already work as choices |
| Hair | `HairBook`, `Hairdresser` | Add big spiky and flowing 80s styles |
| Clothes | `OutfitBook`, `Tailor` | New plain soldier clothes, a ripped version, companion costumes. Existing outfits do not fit |
| Humanoid monsters | `Lancer`, `FoeArt` | Base for dark army soldiers |
| Creatures | `Mote`, `Wisp`, `Bulwark`, `Darter` | Fodder, caster, brute and hound, reshaped and recolored |
| Large creatures | `Brood`, `Longjaw`, `Toller` | Starting points for the monstrous tyrants and overlords, scaled up and redesigned |
| People doing things | `FolkAnimator`, `RoutineBook` | Base for enemies and resistance working, marching and resting |
| Hero's room | `Roomwright`, `RoomBook`, `FurnitureBook` | They build floors, walls, lamps and furniture: a base for the placeable items |
| Magic | `SpellBook`, spell casting clips, `EffectLayer` | New spells and louder effects |
| Weapons | Blade, pole, mallet, `BladeTrail` | The one-handed sword first; then a shield and oversized weapon types |
| Weapon moves | `BladeArt`, `PoleArt`, `MalletArt` | Bases for sword, spear and hammer combos |
| Places | `Carpenter`, `Housewright`, `SceneBuilder` | Ruin the buildings. A temple and large terrain are new work |
| Shaders | `Character.gdshader`, `Painted.gdshaderinc` | Add the hard light, rim light and gloss of the style |
| Sound and music | `SoundBank`, `Orchestra`, `DrumKit`, `AmbienceBook` | Heavier impacts. Distorted guitar does not exist yet |
| Speech bubbles and cutscenes | `Interface/Bubbles/`, `DialogPanel`, `BarkPanel` | Keep how they work, restyled for this game |
| Controls | `InputBindings`, `PlayerControls` | Keyboard with mouse, and gamepad, with hints for the one in use |
| Fonts | Cinzel, Alegreya Sans | Reuse for text. The title needs its own lettering |

## Animation coverage

The libraries already hold clips for a single sword swing, a three-part sword string, blocking, rolling, jumping and landing, climbing up a ledge, sliding, knockback, death and shambling monsters, plus shield holding, striking, dashing and breaking. Missing and to be made by hand: greatsword and axe moves, the transformation, air attacks, plunges, ledge hanging, wall climbing, gliding, riding and the absorption. The libraries only fit people, so everything below needs movement of its own, driven by code as Action-Sim's large creatures are.

| Body | Who has it |
| --- | --- |
| Four or more legs | Mounts, Sigrun's tiger, Old Tine, Ulrek, Skitha, Dorgan, Ysga's thicket |
| Serpent below the waist | Zerelle |
| Extra arms | Karzoth, Nhazir, Ruk, Sallow |
| Floating, or carried | Isaveth, Sallow, Nhazir's litter |
| Person-shaped but huge | Vulmar, Gorm, Mograth, Morrow. The clips may do, slowed and weighted |
| Close to a person | Hroth, Emeric. The clips should do |

## Risks to test first

1. **Proportions.** Action-Sim requires every body's thighs and shins to match the animation skeleton so that feet stay on the ground. Tall, lanky men need longer legs, so leg length and hip height must be made adjustable.
2. **Bulk.** A huge torso and arms, a large bust or a fat build will clip with animations made for a normal body. Arm spacing needs adjustment.
3. **Style.** The current look is slender 2000s console anime with soft painted shade. Moving to the chunky, rounded, textured look of Maximo may mean rewriting much of the shaping and painting, not only changing numbers.
4. **Open world.** Action-Sim builds separate arenas and places. Loading a large seamless world is new work.
5. **Living world.** Groups that travel, do things and refill areas, also far from the player, are new work.
6. **Followers.** Companions who keep up through climbing and leaping, and who run off and return without looking foolish, are new work. Sigrun brings a tiger as well.
7. **Monstrous bosses.** Most tyrants and overlords have bodies no existing clip fits, and some are climbed or fought in pieces. Each is close to a project of its own.

If risks 1 to 3 fail, the fallback is modeled characters made to the same skeleton.

## Licenses

| What | License |
| --- | --- |
| Action-Sim code | MIT, the owner's own |
| Quaternius animations | CC0 |
| Cinzel and Alegreya Sans | SIL Open Font License 1.1; keep the notices |
