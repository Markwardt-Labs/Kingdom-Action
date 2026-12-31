# Project

Documentation for this repository's own tooling and workflow.

## Scripts

`Scripts/` holds file-based C# apps (`dotnet run --file Scripts/<Name>.cs`, from the root) and tasks for
automated repository actions. Only what a developer runs by hand is in the folder itself; what
those are built from is in `Scripts/Support/`.

- `Scripts/Run.cs` - builds the project, brings the asset cache up to date and starts the game.
- `Scripts/Reimport.cs` - rebuilds the asset cache in `.godot/` from nothing, for when it is stale or broken.
- `Scripts/BuildCharacters.cs` - builds characters and the shared movements (see Building assets below).
- `Scripts/Publish.cs` - cuts a release (see Publishing below). A manual, human-only action.

## Building assets

The finished files are in the repository, so this is only needed to change them. All of it works on Linux.

- **Characters**: each is a Python file in `Scripts/Support/Characters/cast/`, which shapes a body, dresses it and moves it.
  `dotnet run --file Scripts/BuildCharacters.cs <names>` runs them in Blender 4.2 (`BLENDER` names the program if it is not on the path)
  and imports the result. `--draft` skips the slow baking of the textures. `Scripts/Support/Characters/Data/` holds what all of them are built from.
- **The temple, its props and the skies**: `Scripts/Support/Vault/build.py`, with the prompts and tools listed in `Assets/Vault/SOURCES.md`
  and the measures of every room in `Assets/Vault/LAYOUT.md`. After any change to a room, the scenario `ways` below bakes the ways through it again.
- **The capital and its valley**: `python3 Scripts/Support/Capital/build.py` (numpy and Pillow, about three minutes) writes `Assets/Capital/`. `land.py` holds the shape of the land and the city, `shapes.py` the things that stand there. After new files or materials: `godot --headless --import`, `build.py imports`, and import again.
- **Music and sounds**: `Scripts/Support/Audio/`, which has a README of its own.
- **Frames of the interface**: `Scripts/Support/Interface/frames.py`, a script for Blender.
- **Logo**: `Scripts/Support/Interface/logo.py`, from the pictures in `Art/` beside it. It writes the logo and its versions into `Docs/Game/Art/logo/`, and the sizes the game shows, with the startup splash, into `Assets/Interface/Logo/`, along with the chibi icon as `Icon.png` for the window, `Icon.ico` for the Windows program and `Head.png` for where it is small.

## Scripted scenarios

A Debug build uses itself with `--auto=<name>`, takes pictures into the folder named by `--out` and ends. Always run it on a virtual display:

```sh
xvfb-run -a -s "-screen 0 1600x900x24" godot --audio-driver Dummy --path . -- --auto=title --out=/tmp/shots
```

| Name | What it shows | Options |
| --- | --- | --- |
| `title` | Main menu, settings, credits, campaigns | `--only=title` for the first picture alone |
| `creator` | The maker of the hero, and the way from there into the story | `--seconds=<how long to watch the opening>`, `--every=<seconds between pictures>` |
| `hall` | Everybody in the hall of heroes, from the front, from behind and near | `--only=<files>`, `--seconds=<time per movement>` to show those as well |
| `film` | Every movement of everybody in six pictures each | `--only=<files>`, `--clips=<names>` |
| `study` | Somebody without the menus, held still in the middle of a movement, from all sides and close up | `--only=<files>`, `--clips=<names>` (else `Idle`), `--every=<seconds between moments>`, `--views=<front, quarter, other, left, right, back, face, cheek, profile, crown, chest, shoulders, boots, heels, sword, hand>` |
| `measure` | Heights, paces, lengths of movements and reach of weapons, as text | `--only=<files>` |
| `fight` | A fight without the story | `--only=soldier` for the hero as he was |
| `look` | The rooms of the temple | `--only=Before` or `After`, `--at=x,y,z,degrees;...` for places of your own |
| `play` | The game as the player uses it, with real keys, a mouse and a gamepad: leaving a scene, walking, jogging, sprinting, dodging, fighting, locking on, the pause menu and the way back. What came of every step is printed | `--point=<safe point>` |
| `story` | The story, played by a bot | `--point=<safe point>`, `--only=<last safe point>`, `--seconds`, `--pace=<how much faster>`, `--every=<seconds between pictures>` |

One more, `--auto=ways`, takes no pictures: it bakes the ways everybody finds through the temple into `Assets/Vault/Ways/`, and works with `--headless`.

## Tests

`Tests/Unit/` needs no world, `Tests/Integration/` loads the real bodies, temple and menus. Both run inside the engine:

```sh
godot --headless --path . --run-tests --quit-on-finish          # all of them
godot --headless --path . --run-tests=CombatTests --quit-on-finish
```

One of them plays the whole story in a hurry, with the same bot as the scenario `story`. It fails when a place cannot be passed or anything reports an error on the way, so a new part of the story needs its way added to the bot (`Walker`).

## Publishing

Run `Scripts/Publish.cs` locally to cut a release:

1. It prompts for the version to publish (e.g. `1.2.3`) - `MaximumMight.csproj` carries no `<Version>` of its
   own, so this is what actually gets built and published.
2. It creates the GitHub Release (and its underlying tag) for that version locally via `gh release
   create` - done locally because a repo ruleset blocks the default `GITHUB_TOKEN` from creating tags.
3. It dispatches `build.yml`'s `workflow_dispatch` trigger with the version as input. The workflow
   verifies the dispatcher has Admin permission on the repo, refuses to run from anything but `main`,
   exports and zips Windows and Linux builds via Godot's own export system, and uploads them as release assets.
4. It waits for that run to finish, rolling the release/tag back if the workflow fails, so a failed
   publish never leaves one behind. If it can't confirm the run happened at all, it leaves the release
   in place instead, rather than risk deleting one that's still running.

## Workflows

- `.github/workflows/build.yml` - builds, verifies formatting (`dotnet format --verify-no-changes`,
  never applies fixes), and runs tests on every push/PR to `main`; its `publish` job (see Publishing
  above) only runs on `workflow_dispatch`, gated on the dispatcher having Admin permission on the repo
  and the run being on `main`. Files in Git LFS are kept in the Actions cache, so that a run only downloads what has changed.
