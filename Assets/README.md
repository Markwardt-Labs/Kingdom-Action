# Assets

Everything here was made for this game by the scripts in `Scripts/Support/`. How to run them is in `Docs/Project.md`.

## What is where

- `Animations/Common.glb`: the movements all bodies share.
- `Audio/`: music and sounds. `CUES.md` says what each file is for, `SOURCES.md` what it was made from.
- `Capital/`: Highcrown under siege and the valley around it, seen from far away.
- `Characters/`: a folder per character with the model and its textures, and `Shared/` for the strands of hair and fur.
- `Interface/`: the logo with its icon and splash, iron frames, and the typefaces with their license texts.
- `Props/`: whatever moves or breaks in the temple.
- `Sky/`: the storm before and the dawn after.
- `Story/`: paintings of the old lore, which no scene shows now.
- `Vault/`: the rooms of the temple and their materials. `LAYOUT.md` holds all measures and marks, `SOURCES.md` the prompts and tools.

## Sources and licenses

| What | Source | License |
| --- | --- | --- |
| Bodies | Shaped from the base mesh, targets and rig of [MakeHuman and MPFB2](https://github.com/makehumancommunity/mpfb2) | CC0 |
| Movements | Partly taken from and built on Universal Animation Library 1 and 2 by [Quaternius](https://quaternius.com) | CC0 |
| Textures of the temple, skies, paintings of the old lore, the pictures of the logo (`Scripts/Support/Interface/Art/SOURCES.md`) | Made with an AI image generator for this game, then worked over by scripts | Own work |
| The capital | Shaped and painted by `Scripts/Support/Capital/`, without any source material | Own work |
| Music and sounds | Own compositions and designs, rendered from recorded instruments and sounds, see `Audio/SOURCES.md` | CC0, two choir patches MIT |
| Fonts | [New Rocker](https://github.com/google/fonts/tree/main/ofl/newrocker) and [Alegreya Sans](https://github.com/huertatipografica/Alegreya-Sans), see `Interface/Fonts/OFL-*.txt` | SIL Open Font License 1.1 |

## Rules for new assets

- Binary files go through Git LFS. The patterns are in `.gitattributes`.
- Something new needs a row in the table above, and its license text in `THIRD-PARTY-NOTICES.txt` when the license asks for one.
