[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Build](https://github.com/Markwardt-Labs/Kingdom-Action/actions/workflows/build.yml/badge.svg)](https://github.com/Markwardt-Labs/Kingdom-Action/actions/workflows/build.yml)
[![Coverage](.github/badges/badge_linecoverage.svg)](https://github.com/Markwardt-Labs/Kingdom-Action/actions/workflows/build.yml)

# Kingdom Action

A third person action platformer in a heavy metal medieval fantasy, built with Godot 4.7.2 and C#. The kingdom of Valdrenn is falling, and six tired soldiers are sent into the Founder's Vault to fetch the one thing that might save it. One of them walks out again, a good deal larger. The prologue can be played from its first shot to the campfire outside the temple, and a hall of heroes shows every companion of the story to come with all of their movements. Everything in it is original. What it is built from is listed in [Assets/README.md](Assets/README.md) and [THIRD-PARTY-NOTICES.txt](THIRD-PARTY-NOTICES.txt).

## Requirements

- Windows 10 or 11, 64-bit, or Linux, x86-64 (glibc-based distro), with graphics that support Vulkan. No separate .NET runtime install is needed.
- A keyboard and mouse, or a gamepad.

## Installing

Download the `.zip` for your platform from the latest [Release](https://github.com/Markwardt-Labs/Kingdom-Action/releases/latest) and extract the whole of it. The program needs the files and folders beside it.

- **Windows** - extract `KingdomAction-windows.zip` and run `KingdomAction.exe`.
- **Linux** - extract `KingdomAction-linux.zip`, mark the program executable if needed (`chmod +x KingdomAction.x86_64`), and run it.

## Documentation

| File | Covers |
| --- | --- |
| [Docs/Usage.md](Docs/Usage.md) | Player guide: menus, making a hero, controls, how fighting works, launch options |
| [Docs/Game/](Docs/Game) | Game design, most of which is planned and not built yet, and the concept art |
| [Docs/Architecture.md](Docs/Architecture.md) | Design decisions and their reasons |
| [Docs/Project.md](Docs/Project.md) | Repository tooling: scripts, scripted scenarios, building assets, publishing, CI |
| [Docs/Components/](Docs/Components) | One file per complex internal component: figures, combat, story, world, interface, audio |
