# Architecture

This document explains the high-level design decisions behind the game's implementation -
*why* it's built the way it is, not the class-by-class mechanics of *how*.

## One world that is stepped by itself

`World._Process` moves everything that belongs to the world, in steps of at most a sixtieth of a second: hero, minions, traps, fires, camera. Physics ticks, timers, tweens and animation players of the engine are not used in it. That makes slow motion, the short stop at a hard blow, pausing and scripted runs at several times the usual speed one number each, and nothing can go on while the rest stands still. The price is that every moving part has to be told that time passes.

## The story is plain code that waits

Each part of the story is an `async` method that reads from top to bottom like a script: somebody says something, somebody walks somewhere, wait until these three are dead. It waits on the `Clock` of the world instead of on real time, so it stands still when the world does and ends when the world is left. State machines and timeline files were considered. Both spread one scene over several places, and neither makes a fight that begins in the middle of a talk any easier.

## Beginning again instead of repairing

When the hero dies, the whole world is thrown away and built anew at the last safe point. Every part of the story therefore only has to describe how it begins (`Setting`), and that is also all that is needed to load a campaign or to start the game anywhere for a test. Models stay loaded, so it takes no time. Scenes that have been seen in this sitting are skipped the second time.

## One hero in two bodies

The soldier and the champion are two models with movements of their own, but one actor with one set of rules in which the soldier lacks most moves. The change is a cut in the middle of a flash. Morphing one body into the other would have forced both into the same proportions, clothes and hair.

## Characters are built by scripts

No character is modelled by hand. Python code shapes the body from an open base mesh, sews the clothes onto it, grows the hair, paints the textures, bakes the shades and poses the movements. All of them share one skeleton, one set of materials and one look, any of them can be changed by changing a line, and the way from source to file is repeatable. The same goes for the temple and for the music and sounds.

## Movements are read, not played by the engine

`Animator` reads the clips of all bodies once and mixes them itself: a gait by speed, an action over it, a raised guard on the upper body, a knock, a turned head. The engine's animation tree could do most of it, but it would have to be told about the time of the world on every step, and it cannot say where the blade will be in a tenth of a second, which blows and traps are measured with.

## No outlines and no cel shading

The look follows the action games of the early 2000s: rounded shapes, painted textures, soft shades, bright edges of light. The characters' materials therefore soften the border of light and shadow, tint it warm on skin, and add a rim of light in a color that follows the room.

## The areas are single models with marks in them

Each room is one file with visible geometry, collision and empty nodes whose names say what belongs there: torches, blades, slabs, ledges, sounds. The game builds the moving parts from those marks. Rooms can thus be rebuilt without touching code, and code never holds the coordinates of a trap. The places where people stand in scenes are the exception: they belong to the story and are written there.

## Everything is internal

Nothing uses the game as a library. Namespaces are flat and folders group files by what they are about, so that moving a file changes nothing else.
