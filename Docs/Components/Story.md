# Story

The prologue as it is told: `StoryBook` with its `IBeat`s, the `Stage` they are told with, and the `Session` that runs them.

## Beats and safe points

Every `StoryPoint` is a safe point and has one beat. A beat says where and how it begins (`Setting`), puts its props and people in place (`Prepare`), and tells itself (`Play`). `Session` builds the world for the first beat and plays the rest in order. A beat may not count on anything the one before has done except for what its own `Setting` says, because the game may begin with it.

The numbers of the safe points have gaps. Campaigns keep the number and not the name, so an existing one never changes, and a campaign from a later version goes on at the last point this version knows.

## Scenes

Between `Stage.Open` and `Stage.Close` the player watches: bars close, the camera is taken over by `Shot`s, minions that are fighting wait, comrades act. Within a scene every wait goes through the stage, because skipping works by letting all of them end at once: people are put where they were going, held poses are taken at their last moment, sounds are left out. Code in a scene therefore has to give the right result when it runs through in a single frame. What must not be heard or seen then asks `IsSkipping`. A movement that is started without waiting for it has to be awaited before its result is set, or it ends after the scene and undoes it. Leaving a scene takes a new press, so that a button still held from the fight before does not do it. It never reaches into the scene after.

A scene that begins from play picks people up wherever they are, so those who are far behind are still running when they are needed: `Stage.Gather` puts them where they were sent, while the picture is somewhere else.

`Stage.Put` also ends what somebody was looking at, so they stay turned the way they are put. An act goes on until it ends or is ended (`Animator.Rest`): whoever is sent somewhere out of a held pose needs that first, or they slide there in it.

Scenes are named. One that has been seen in this sitting is skipped by itself, which is what makes beginning again bearable.

## Narration

What the soldier tells stands outside the world, in the lower bar of a scene (`Stage.Narrate`). The opening is such a scene too, and one without a cut: from the `Portrait` of the soldier at the campfire the eye goes past his shoulder and out over the valley to the burning `Capital`, along its walls, and back the way it came, without ever turning around, as he comes to speak of himself. The squad is out of sight until the eye is far away, because the menu shows him alone.

## Waiting to begin

The world of a new campaign is already there behind the main menu. `Session` then has its first beat prepared but not begun, and `Begin` hands it the campaign the player has made meanwhile. So the first scene has to go on from whatever picture the camera shows, which `FallBeat` does.

## Walking with the squad

`March` leads the squad along a way, one behind the other, while the player is free. They jog as fast as he does, wait when he falls behind, and hurry when he gets in front. It only moves them when `Advance` is called. `Stage.Lead` does that until the hero has come far enough or a scene begins, and lets them call out to him while they wait. As long as Ser Aldous lives he leads this way; after that the squad follows the hero on the way he has walked (`Trodden`), not through the air he has fallen through. That way also decides where they stand at first, so a beat that begins right before a shut gate lays it anew.

## Bringing minions in

`Stage.Bring` puts minions where it is told, so the caller makes sure that nobody can see those places (`Stage.IsWatched`):

- A scene first turns its picture away with a cut, not a blend, brings them in, and lets the picture rest there for a moment before it cuts to them.
- `Arrive` is for places the player usually has behind them. It waits until none is in the picture, and after a few seconds of being watched makes a short scene of it.
- `Reinforce` is for places in front of the player: that short scene at once, looking back at whoever sees them come. Only a hero who stands among those places is waited for until he steps away, since the picture would show them there.
- `Hang` is for places without ground, such as the outside of the bridge or an opening in the dome, from where they climb or plunge in right away (`Foe.ClimbIn`, `Foe.PlungeIn`).
- `Post` is for those who stand in wait (`AmbushBook`), mostly in side tunnels. It does nothing when they are there already, so every part they may first be needed in calls it.

Moving a shot, a fight or an ambush can break this, which a playthrough in the integration tests checks.

## Fights that are only shown

`LastStand` tells the duel between the knight and the headsman blow by blow. Its times come from the clips: each exchange starts a movement of both at once, and what lands is shown at the moment the weapon is there. Both are moved along the ground by hand, since nobody in a scene is pushed by a blow. The headsman's kind is deathless, so nothing the player does can end it, and it goes on beating on the `Portcullis` afterwards.

Leaps, climbs and falls are `Flight`s: lines a body follows whatever is in the way, with a movement shown meanwhile. `Actor.IsFrozen` holds somebody in the middle of one while the rest of the world goes on.

## Rooms that change in the middle

The temple as a whole is in one state, but a scene may bring a single room into the other (`VaultShell.Enter`), as the bridge that is blown up and the undercroft that caves in. Every beat after that one does so again in its `Prepare`, because the game may begin with it. So do all beats in the tunnels of the masons with what is left of the chamber (`RebornBeat.Abandon`), since he can walk back to it from any of them.

## Talk

`Say` waits until the words have been read or clicked away, `Chat` lets the squad talk while the player goes on, `Muse` shows a thought, and `Think` shows one and waits. Talk in passing waits its turn, so that every conversation is heard to its end. `Alarm` is for what cannot wait and cuts in, and a scene ends all of it. The hero jogs past a place in seconds, so passing talk is kept to a few short lines, and `Listen` holds the story back until they have been said where it must not run ahead of them. Where the hero could run ahead meanwhile, `Bar` keeps him there. A bar has to close the way from wall to wall, so it stands in a doorway or a corridor and never in an open room.

`Attention` tells everybody where to look (`Actor.Heeded`). In a scene everybody near looks at whoever talks, and whoever talks at the one he answers. `Look` comes first: it turns the whole body, and somebody told to look at a minion or a place keeps looking there, while one told to look at a friend still looks at whoever talks. A gaze farther off than twelve meters is only a way to stand. Minions in a scene watch the one they are sent for, or the nearest before them. Those who only stand about or climb have seen nobody yet.

Talk in passing is meant for whoever has spoken before or answers next, and for the hero where nobody else speaks. Those two look at each other, and the hero and whoever stands close by at the one who talks, but only if he is before them, and on the run for no longer than a glance. A hero who is left standing looks now and then at the nearest comrade or at something worth it (`Dressing.Sights`), until the player does anything.

What somebody feels stays on the face until the scene ends, so listeners need a mood too when something happens before them (`Feel`). Only a shout goes back by itself to what they felt before. Outside of scenes faces are grim in a fight and calm otherwise, and a shout only lies over that (`Face.IsShouting`) for as long as it is written, and for a second at least. Gestures last as long as the mouth moves, not as long as the bubble is there to be read.

## The end

`CampBeat` never ends. It offers the fire again and again, so that whoever stays can sit down as often as they like. `Stage.End` shows the end panel, and the story is meant to go on from exactly there.
