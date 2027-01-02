# Combat

The `Actor`s (`Hero`, `Comrade`, `Foe`) and the rules by which they hurt each other: `Blow`, `Hit`, `AttackRing`, `BlowBook`, `FoeBook`.

## How a blow lands

A `Blow` names a clip and the moments in it at which it reaches somebody. At such a moment `World.Strike` hits everybody of another side within reach and arc, at once, instead of following the blade with collision shapes. That is forgiving in the way the genre expects and does not depend on the frame rate. Something solid between the two stops it. Blows step toward the nearest enemy in the wanted direction (`World.Aim`), and end their step where the enemy stands, or at an edge.

A blow that lands holds the world for a few hundredths of a second, shakes the camera, throws sparks and flashes the body it hit. What stops one is told by `HitResult`, and everything that is seen and heard follows from that in `World.Show`. A `BladeTrail` shows only the sweep of a blow and not how it is drawn back: `Blow.Sweep` tells how long before the hit it may begin. Everything that flies keeps to the pace of the world, so it slows down with the story.

A heavy blow makes one ring on the ground, however many it hits, or a crowd would vanish behind them. Rings of blows and landings are painted onto what the picture shows of the ground (`GroundRing.gdshader`), so they follow slopes and steps and end at an edge. `World.Shock` finds the ground for them, and makes none where there is none.

## The hero

`HeroState` is what he is busy with. Wishes are kept for a moment (a jump pressed just before landing still jumps), a jump is possible shortly after an edge has been left, and letting go early makes it lower. Light blows chain as long as the next one is asked for in time. A heavy one after any light one is the finisher. Dodging ends a blow while it is still being drawn back or after it has landed, and one asked for in between follows as soon as it can. Raising the guard takes back a blow asked for just before, and a blow in the air that the ground cuts short is struck on the ground, unless he holds his guard up by then. The guard faces the enemy he pushes toward, else the one before him, but never turns away from a blow for somebody who does not strike. A fall leads back to the safe place he had when it began. So does a gap in which he neither falls nor stands (`IsWedged`), which costs nothing. A scene that begins before he is back keeps him, and he is only brought back if it has left him in the depths.

The soldier has the same states, but `IsChampion` closes most ways into them.

After a missed jump he returns to `Safe`, the last place he stood on that `World.IsSafe` calls one: wide enough, not the bottom of a pit, and nothing that swings, shoots or crumbles within reach. Until he lets go of the stick, or the picture is back, he stays there, or he would run off the same edge unseen. A jump close under a ledge goes up before it goes on, so that a late one does not end beneath it.

## Minions

A `Foe` waits, notices, hunts, circles and strikes. `AttackRing` hands out turns, so that only as many strike at once as the difficulty allows, never two within a third of a second, and only one at a time as long as the hero is an ordinary man. None of them runs after him into a pit, not even when he hangs from its edge. The rest keep their distance and threaten: only those who strike next close in, without waiting for anybody who cannot get to him, and all of them make room for each other, so that a crowd surrounds the hero instead of standing in a knot. Nobody keeps a distance from behind a bar that holds the hero back (`Stage.Bar`): they come over to his side and stay there. Beside a wall they give way along it, and where they get nowhere they stand for a moment, or they would walk on the spot. Where the story wants the hero beaten, `World.IsFrenzied` lets all of them strike at once. Every blow has a windup, which a sound and a glint announce (a star that stays on the weapon and is as large from afar as from near), and the difficulty stretches or shortens it, but never how far they leap with it. Whoever is not in the picture comes into it before striking, or holds back for some seconds.

- The raider rushes and leaps.
- The bulwark keeps its shield toward the hero. Only a heavy blow opens it, and splinters fly when it does.
- The hurler keeps away and throws hooks (`Hook`), which a guard stops. They glow a little and draw a streak, or nobody would see them come in the dark.

Fights in the story wait for the last of them, so none may get lost: one that has got nowhere for a long while and is not seen turns up again where its hunt began (`Scent`).

An ordinary man's sword makes them flinch only now and then, and one that does not flinch goes on with its blow. A heavy blow makes them reel, and a reeling one takes twice as much from the next.

## Finding the way

Whoever is not led by the player walks with a `Guide`. It asks the `WayMap` for a way to the goal and hands out the next bit of it, so that corners, stairs and pits are gone around rather than run into. In the open it goes straight, and asks again only when the goal has moved. It is in the open as soon as the rest of the way is one line, however many pieces of the floor that crosses, since nobody keeps a distance or circles who still has a corner before them. Somebody who does not get on although they want to hops over whatever low is in front of them, or steps to the side for a moment, which frees two that block each other or one that hangs on something that is not on the map, such as a fallen body.

## Comrades

A `Comrade` follows the way the hero has come (`Trodden`) rather than the hero, so that nobody walks into a pit or a wall, and keeps up with whatever pace he takes. In a fight they go for every minion they can see, each for one that nobody else has taken if there is one, strike almost without a rest, and win it without much help. In the first two fights they leave one to the hero for a few seconds (`Stage.Spare`), or he would learn neither to strike nor to block, and keep their eyes on it when nobody else is left. Their deaths belong to the story.

While the hero stands, whoever is near him stays where he is, and whoever stands too close to somebody steps back without turning away. Whoever is ahead of him when he sets out runs on slowly until he has been overtaken, instead of crossing his way to get behind him.

## Eyes

In a fight everybody watches his enemy (`Actor.Rival`): a minion its prey once it has noticed it, a comrade the minion he goes for, and the hero the one he is locked on to, or else the one he has just struck at or the nearest before him. He does not change between two who are about as near.
