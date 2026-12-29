# Story

The prologue as it is told: `StoryBook` with its `IBeat`s, the `Stage` they are told with, and the `Session` that runs them.

## Beats and safe points

Every `StoryPoint` is a safe point and has one beat. A beat says where and how it begins (`Setting`), puts its props and people in place (`Prepare`), and tells itself (`Play`). `Session` builds the world for the first beat and plays the rest in order. A beat may not count on anything the one before has done except for what its own `Setting` says, because the game may begin with it.

The numbers of the safe points have gaps. They are written into campaigns, so an existing one never changes, and a campaign from a later version goes on at the last point this version knows.

## Scenes

Between `Stage.Open` and `Stage.Close` the player watches: bars close, the camera is taken over by `Shot`s, minions that are fighting wait, comrades act. Within a scene every wait goes through the stage, because skipping works by letting all of them end at once: people are put where they were going, held poses are taken at their last moment, sounds are left out. Code in a scene therefore has to give the right result when it runs through in a single frame. What must not be heard or seen then asks `IsSkipping`.

Scenes are named. One that has been seen in this sitting is skipped by itself, which is what makes beginning again bearable.

## Narration

What the soldier tells stands outside the world, in the lower bar of a scene (`Stage.Narrate`). The opening is such a scene too: it is played at the `Capital`, while the squad already sits around its fire in the same world. Its siege begins exactly where the eye has come to in peace, so that the cut shows the same place.

## Walking with the squad

`March` leads the squad along a way, one behind the other, while the player is free. They jog as fast as he does, wait when he falls behind, and hurry when he gets in front. It only moves them when `Advance` is called. `Stage.Lead` does that until the hero has come far enough or a scene begins, and lets them call out to him while they wait. As long as Ser Aldous lives he leads this way; after that the squad follows the hero.

## Bringing minions in

`Stage.Bring` puts minions where it is told, so the caller makes sure that nobody can see those places (`Stage.IsWatched`):

- A scene first turns its picture away with a cut, not a blend, brings them in, and lets the picture rest there for a moment before it cuts to them.
- `Arrive` is for places the player usually has behind them. It waits until none is in the picture, and after a few seconds of being watched makes a short scene of it.
- `Reinforce` is for places in front of the player: that short scene at once, looking back at whoever sees them come. Only a hero who stands among those places is waited for until he steps away, since the picture would show them there.
- `Post` is for those who stand in wait (`AmbushBook`). Their places are too open to fill while the player is near, so a part well before theirs brings them in from where walls hide them. It does nothing when they are there already, so every part they may first be needed in calls it.

Moving a shot, a fight or an ambush can break this, which a playthrough in the integration tests checks.

## A fight without an end

`Duel` sets a comrade against a foe while the player is free: a fixed round of blows that are only shown. The foe's kind is deathless, so neither can fall and neither shows any health, and it lasts until the story takes it away and tells the end as a scene. On the great stair a `Portcullis` keeps the player out of it. The foe left at the gate beats on it until the player has gone down, and on the way back up it hangs broken.

## Talk

`Say` waits until the words have been read or clicked away, `Chat` lets the squad talk while the player goes on, `Muse` shows a thought, and `Think` shows one and waits. Only one conversation is open at a time: a new one ends the old.

## The end

`CampBeat` never ends. It offers the fire again and again, so that whoever stays can sit down as often as they like. `Stage.End` shows the end panel, and the story is meant to go on from exactly there.
