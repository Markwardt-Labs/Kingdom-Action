# Audio

`SoundStage` plays everything. `NoiseBook` and `Tune` say which files belong to a name, and `Scripts/Support/Audio/` makes the files.

## Music

One piece plays at a time. Asking for the one that plays already changes nothing, so beats can simply say what belongs to them. `Sting` lays a short piece over the music, which steps back for it. The transformation and the battle after it are joined into one stream, so that the band does not miss a beat. Music plays on while the game is paused, except for the transformation, since the pictures of that scene keep to it. A piece that is fading out is not cut off when the next change comes at once.

## Sounds

A `Noise` has several takes, of which one is picked and bent a little in pitch, so that ten steps are not ten times the same step. Steps follow the ground: stone, earth, or the water of the flooded undercroft, where they splash as well. Voices are bent by `CastMember.Pitch`, which gives each man and minion a voice of their own out of a few recordings. The number of sounds at once is limited: one that is too far away to be heard gives way first, then the oldest, and of many equal sounds at one moment only the nearest are played. Loops out of reach are paused, since mixing all fires of the temple would cost more than everything else that is heard.

The sounds of the world wait while the game is paused and end when the world is left, as does a sting.

What is heard everywhere (`Surround`) and how much it echoes (`Echo`) belong to the air of a room. The air of one room blends into that of the next.

## Levels

The master level is multiplied into the three buses below `Master`, so that the limiter on `Master` works on what really comes out, and only where it would be too loud for the speaker. A level at zero mutes its bus.

## In the hall of heroes

`NoiseCues` holds the sounds of movements that are shown without a fight around them. In a fight the sounds come from the rules, not from the clips.
