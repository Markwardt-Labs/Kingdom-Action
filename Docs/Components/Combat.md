# Combat

The `Actor`s (`Hero`, `Comrade`, `Foe`) and the rules by which they hurt each other: `Blow`, `Hit`, `AttackRing`, `BlowBook`, `FoeBook`.

## How a blow lands

A `Blow` names a clip and the moments in it at which it reaches somebody. At such a moment `World.Strike` hits everybody of another side within reach and arc, at once, instead of following the blade with collision shapes. That is forgiving in the way the genre expects and does not depend on the frame rate. Blows step toward the nearest enemy in the wanted direction (`World.Aim`), and end their step where the enemy stands.

A blow that lands holds the world for a few hundredths of a second, shakes the camera, throws sparks and flashes the body it hit. What stops one is told by `HitResult`, and everything that is seen and heard follows from that in `World.Show`.

## The hero

`HeroState` is what he is busy with. Wishes are kept for a moment (a jump pressed just before landing still jumps), a jump is possible shortly after an edge has been left, and letting go early makes it lower. Light blows chain as long as the next one is asked for in time. A heavy one after a light one is the finisher. Dodging ends a blow after it has landed, but never before.

The soldier has the same states, but `IsChampion` closes most ways into them.

After a missed jump he returns to `Safe`, the last place he stood on that `World.IsSafe` calls one: wide enough, not the bottom of a pit, and nothing that swings, shoots or crumbles within reach.

## Minions

A `Foe` waits, notices, hunts, circles and strikes. `AttackRing` hands out turns, so that only as many strike at once as the difficulty allows, never two within a third of a second, and only one at a time as long as the hero is an ordinary man. The rest keep their distance and threaten. Every blow has a windup, which a sound and a glint announce, and the difficulty stretches or shortens it.

- The raider rushes and leaps.
- The bulwark keeps its shield toward the hero. Only a heavy blow opens it.
- The hurler keeps away and throws hooks (`Hook`), which a guard stops.

Minions go straight for their prey and keep off edges, without any map of the temple. What that cannot solve, `Scent` does: one that sees nobody and gets nowhere goes back to where it last saw its prey, and after a long while turns up again where its hunt began, unseen. Fights in the story wait for the last of them, so none may get lost.

A heavy blow makes them reel, and a reeling one takes twice as much from the next.

## Comrades

A `Comrade` follows the way the hero has come (`Trodden`) rather than the hero, so that nobody walks into a pit or a wall, and keeps up with whatever pace he takes. In a fight they pick a minion of their own and are strong enough to look useful, but cannot win it for the player. Their deaths belong to the story.
