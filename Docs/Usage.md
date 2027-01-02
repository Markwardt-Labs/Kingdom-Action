# Usage

How to play the game, and how to start it for other purposes than playing.

## The main menu

Behind it the soldier sits at the campfire, facing you, with the burning capital at his back. Once the campaign played last is past his change, the champion stands there in his place.

- **Continue** goes on with the campaign that was played last, **Load Campaign** with any other. Both appear once there is a campaign.
- **New Campaign** leads to the maker of the hero. It takes a free place. There are four, and when all are taken the game asks which campaign is given up. A campaign that cannot be read keeps its place until it is deleted under **Load Campaign** or given up.
- **Hall of Heroes** shows every character of the game.
- **Settings** holds controls, picture, sound and play. They are kept in the player's own folder, apart from the campaigns.

## Making a hero

It happens at the same fire, in the same view, and the story begins right from there. Skin, hair and eyes are picked from swatches, the name is typed or rolled. With a gamepad, the name field opens a board of letters. The difficulty can be changed at any time under **Difficulty** in the pause menu.

| Difficulty | What it changes |
| --- | --- |
| Squire | Blows hurt less, enemies warn longer, one strikes at a time |
| Knight | The fight as it is meant to be, two strike at a time |
| Warlord | Blows hurt more, enemies are quicker, three strike at a time |

## The hall of heroes

Pick a character on the left and a movement on the right. Everybody begins standing idle. Dragging turns the stand, the wheel or the triggers go nearer, `Q` and `E` or the shoulder buttons call up the next one. Slow motion and turning by itself help to look closely.

## Controls

| Action | Keyboard and mouse | Gamepad |
| --- | --- | --- |
| Move | W A S D | Left stick |
| Walk or jog | C changes over | Push the stick a little to walk |
| Sprint | Hold Shift | Hold B |
| Look | Mouse | Right stick |
| Light attack | Left mouse | X |
| Heavy attack | F or mouse 4 | Y |
| Block | Hold right mouse | Hold LB |
| Jump, climb up | Space | A |
| Dodge | Alt | B |
| Act | E | RT |
| Lock on, or look ahead when no enemy is in sight | Tab or middle mouse | R3 |
| Lock on to the next enemy | Flick the mouse to its side | Flick the right stick to its side |
| Go on in a talk, hold to skip a scene | Space, Enter, E or left mouse | A or X |
| Pause | Esc | Menu |

Everything but looking and pausing can be put on other keys and buttons in the settings. On a gamepad, sprinting stays with the dodge. Hints name the keys of whatever was used last. A gamepad vibrates with everything that shakes the camera; how hard is set under *Game*.

## Playing

- On the way into the temple the hero is an ordinary soldier: one slow swing, a guard, and no jumping, dodging or sprinting. He walks and jogs as fast as later. Follow the others, who wait when you fall behind.
- Later he strikes in chains: three light blows, a heavy one, or a heavy one after light ones, which goes all the way around. A heavy blow makes an enemy reel, and another one hurts it twice as much then. Shields only fall to heavy blows.
- A guard stops most of a blow from the front and nothing from behind. Push toward an enemy to turn the guard to it. A dodge passes through blows.
- Jump at an edge and he holds on to it. Falling into the depths costs a little health and leads back to the last safe ledge.
- Health is not regained in a fight. The game saves at every safe point, and falling leads back to the last of them. If it could not save, it says so, and the campaign stays as it was saved before.

## Developer mode

Switched on under *Game* in the settings, it adds **Skip to Part** to the pause menu, which leads to every safe point of the story, forward or back. Scenes seen before play again there. So that the player's progress is not lost, the campaign is not saved from the first skip on, until it is opened again from the main menu.

## Launch options

Options of the game come after `--`:

| Option | What it does |
| --- | --- |
| `--point=<name>` | Begins at a safe point without the menu and keeps no campaign: `Fall`, `Path`, `Doors`, `FirstBlood`, `HoldingTheLine`, `Alone`, `Last`, `Relic`, `Reborn`, `Masons`, `Shaft`, `Gallery`, `Quarry`, `Leap`, `Dawn`, `Camp` |

```sh
godot --path . -- --point=Relic
```
