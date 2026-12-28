# Story

The prologue as it is told: `StoryBook` with its `IBeat`s, the `Stage` they are told with, and the `Session` that runs them.

## Beats and safe points

Every `StoryPoint` is a safe point and has one beat. A beat says where and how it begins (`Setting`), puts its props and people in place (`Prepare`), and tells itself (`Play`). `Session` builds the world for the first beat and plays the rest in order. A beat may not count on anything the one before has done except for what its own `Setting` says, because the game may begin with it.

The numbers of the safe points have gaps. They are written into campaigns, so an existing one never changes, and a campaign from a later version goes on at the last point this version knows.

## Scenes

Between `Stage.Open` and `Stage.Close` the player watches: bars close, the camera is taken over by `Shot`s, minions that are fighting wait, comrades act. Within a scene every wait goes through the stage, because skipping works by letting all of them end at once: people are put where they were going, held poses are taken at their last moment, sounds are left out. Code in a scene therefore has to give the right result when it runs through in a single frame. What must not be heard or seen then asks `IsSkipping`.

Scenes are named. One that has been seen in this sitting is skipped by itself, which is what makes beginning again bearable.

## Talk

`Say` waits until the words have been read or clicked away, `Chat` lets the squad talk while the player goes on, `Muse` shows a thought, and `Think` shows one and waits. Only one conversation is open at a time: a new one ends the old.

## The end

`CampBeat` never ends. It offers the fire again and again, so that whoever stays can sit down as often as they like. `Stage.End` shows the end panel, and the story is meant to go on from exactly there.
