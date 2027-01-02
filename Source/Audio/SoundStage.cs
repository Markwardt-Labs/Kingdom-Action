namespace Markwardt.MaximumMight;

/// <summary>Plays the music and all sounds.</summary>
internal interface ISounds
{
    /// <summary>The piece that is playing or fading in, or null for none.</summary>
    Tune? Playing { get; }

    /// <summary>The seconds since the piece began.</summary>
    double MusicTime { get; }

    /// <summary>Whether the game stands still. The sounds of the world wait as it does. The music plays on, but a piece that the pictures keep to waits for them.</summary>
    bool IsStill { get; set; }

    /// <summary>The node that plays. It has to be in the tree.</summary>
    Node Node { get; }

    /// <summary>Plays a piece, or goes on with it when it is playing already.</summary>
    /// <param name="tune">The piece, or null for silence.</param>
    /// <param name="fade">The seconds the change takes.</param>
    void Play(Tune? tune, float fade = 1.5f);

    /// <summary>Plays a short piece over the music, which steps back for it.</summary>
    /// <param name="tune">The piece.</param>
    void Sting(Tune tune);

    /// <summary>Ends what is left to be heard of a world: its sounds, and a short piece over the music.</summary>
    void Leave();

    /// <summary>Plays a sound that is nowhere in the world.</summary>
    /// <param name="noise">The sound.</param>
    /// <param name="volume">How much louder or softer than usual, in decibels.</param>
    /// <param name="pitch">How much higher or lower than usual.</param>
    void Play(Noise noise, float volume = 0, float pitch = 1);

    /// <summary>Plays a sound at a place in the world.</summary>
    /// <param name="noise">The sound.</param>
    /// <param name="place">The place.</param>
    /// <param name="volume">How much louder or softer than usual, in decibels.</param>
    /// <param name="pitch">How much higher or lower than usual.</param>
    void Play(Noise noise, Vector3 place, float volume = 0, float pitch = 1);

    /// <summary>Makes a sound that goes on without an end, for somebody to put into the world.</summary>
    /// <param name="noise">The sound.</param>
    /// <param name="reach">How far it is heard, in meters.</param>
    /// <returns>What plays it. It starts by itself once it is in the tree.</returns>
    AudioStreamPlayer3D Loop(Noise noise, float reach);

    /// <summary>Plays what is heard everywhere in a place, or stops it.</summary>
    /// <param name="noise">The sound, or null for silence.</param>
    /// <param name="volume">How much louder or softer than usual, in decibels.</param>
    void Surround(Noise? noise, float volume = 0);

    /// <summary>Sets how much sounds in the world echo.</summary>
    /// <param name="share">From zero, under the open sky, to one, in the largest hall.</param>
    void Echo(float share);

    /// <summary>Takes over how loud the player wants everything.</summary>
    void ApplyLevels();

    /// <summary>Loads everything the story sounds like, so that nothing has to be fetched in the middle of it.</summary>
    void Prepare();

    /// <summary>Stops everything, for the moment before the game ends.</summary>
    void Hush();
}

/// <inheritdoc cref="ISounds" />
internal sealed partial class SoundStage : Node, ISounds
{
    /// <summary>Builds the stage.</summary>
    /// <param name="settings">What the player has set.</param>
    public SoundStage(ISettingsStore settings)
    {
        this.settings = settings;
        Name = "Sounds";
        ProcessMode = ProcessModeEnum.Always;

        foreach (SoundBus bus in Enum.GetValues<SoundBus>())
        {
            if (AudioServer.GetBusIndex(bus.ToString()) < 0)
            {
                AudioServer.AddBus();
                AudioServer.SetBusName(AudioServer.BusCount - 1, bus.ToString());
                AudioServer.SetBusSend(AudioServer.BusCount - 1, "Master");
            }
        }

        // All sounds together are louder than a speaker can play. It works on what is left after the levels, which is why the master level is not on this bus.
        if (AudioServer.GetBusEffectCount(0) == 0)
        {
            AudioServer.AddBusEffect(0, new AudioEffectHardLimiter { CeilingDb = -0.5f });
        }

        int world = AudioServer.GetBusIndex(SoundBus.World.ToString());

        if (AudioServer.GetBusEffectCount(world) == 0)
        {
            AudioServer.AddBusEffect(world, new AudioEffectReverb());
        }

        reverb = (AudioEffectReverb)AudioServer.GetBusEffect(world, 0);
        Echo(0);
        decks = [Deck(SoundBus.Music), Deck(SoundBus.Music), Deck(SoundBus.Music)];
        sting = Deck(SoundBus.Music);
        airs = [Deck(SoundBus.World), Deck(SoundBus.World)];

        for (int index = 0; index < 10; index++)
        {
            flat.Add(Deck(SoundBus.Interface));
        }

        for (int index = 0; index < 28; index++)
        {
            AudioStreamPlayer3D player = new() { Bus = SoundBus.World.ToString(), UnitSize = 7, MaxDistance = 70, AttenuationFilterCutoffHz = 9000, PanningStrength = 0.8f };
            AddChild(player);
            placed.Add(player);
        }

        ApplyLevels();
    }

    private readonly ISettingsStore settings;
    private readonly NoiseBook book = new();
    private readonly AudioStreamPlayer[] decks;
    private readonly float[] loudness = [0, 0, 0];
    private readonly Dictionary<Tune, float> volumes = new()
    {
        [Tune.Title] = -3,
        [Tune.Fall] = -3,
        [Tune.Descent] = -7,
        [Tune.FirstBlood] = -6,
        [Tune.Alone] = -6,
        [Tune.Relic] = -6,
        [Tune.Transformation] = -1,
        [Tune.Champion] = -6,
        [Tune.Escape] = -6,
        [Tune.Dawn] = -4,
        [Tune.Camp] = -6,
        [Tune.Viewer] = -5,
        [Tune.Death] = -2,
        [Tune.Victory] = -2,
        [Tune.Checkpoint] = -4
    };
    private readonly AudioStreamPlayer sting;
    private readonly AudioStreamPlayer[] airs;
    private readonly AudioEffectReverb reverb;
    private readonly List<AudioStreamPlayer> flat = [];
    private readonly HashSet<AudioStreamPlayer> worldly = [];
    private readonly List<AudioStreamPlayer3D> placed = [];
    private readonly List<AudioStreamPlayer3D> loops = [];
    private readonly List<(Noise Noise, AudioStreamPlayer3D Player, double Time)> recent = [];
    private readonly Dictionary<string, AudioStream> streams = [];
    private readonly Dictionary<Noise, int> last = [];
    private readonly float[] levels = [0, 0, 0];
    private readonly float[] airLevels = [0, 0];
    private readonly float[] airLoudness = [0, 0];
    private readonly float silence = -60;
    private readonly double changeTime = 36;
    private readonly double together = 0.05;
    private readonly int crowd = 4;
    private double clock;
    private int deck;
    private int air;
    private float fadeSpeed = 1;
    private float duck;
    private bool isHushed;

    /// <inheritdoc />
    public Tune? Playing { get; private set; }

    /// <inheritdoc />
    public double MusicTime { get; private set; }

    /// <inheritdoc />
    public bool IsStill
    {
        get;
        set
        {
            field = value;

            foreach (AudioStreamPlayer player in decks)
            {
                player.StreamPaused = value && Playing == Tune.Transformation && MusicTime < changeTime;
            }

            Hold();
        }
    }

    /// <inheritdoc />
    public Node Node => this;

    /// <inheritdoc />
    public void Play(Tune? tune, float fade = 1.5f)
    {
        // The change runs into the battle by itself.
        if (tune == Playing || isHushed || (tune == Tune.Champion && Playing == Tune.Transformation))
        {
            return;
        }

        Playing = tune;
        MusicTime = 0;
        fadeSpeed = 1 / MathF.Max(fade, 0.01f);

        // The softest gives way, so that a piece that is still fading out is not cut off when the next change comes soon.
        deck = Enumerable.Range(0, decks.Length).Where(index => index != deck).MinBy(index => decks[index].Playing ? levels[index] : -1);
        decks[deck].Stop();
        levels[deck] = 0;

        if (tune is { } chosen)
        {
            decks[deck].Stream = Music(chosen);
            loudness[deck] = volumes[chosen];
            decks[deck].VolumeDb = silence;

            // Nothing is there to be faded over at the beginning.
            levels[deck] = decks.Any(each => each.Playing) ? 0 : 1;
            decks[deck].Play();
        }
    }

    /// <inheritdoc />
    public void Sting(Tune tune)
    {
        if (!isHushed)
        {
            sting.Stream = Load(MusicPath(tune), false);
            sting.VolumeDb = volumes[tune];
            sting.Play();
        }
    }

    /// <inheritdoc />
    public void Leave()
    {
        sting.Stop();

        foreach (AudioStreamPlayer player in worldly)
        {
            player.Stop();
        }

        placed.ForEach(player => player.Stop());
    }

    /// <inheritdoc />
    public void Play(Noise noise, float volume = 0, float pitch = 1)
    {
        if (isHushed)
        {
            return;
        }

        AudioStreamPlayer player = flat.Find(each => !each.Playing && !each.StreamPaused) ?? flat[0];
        player.Stream = Pick(noise);
        player.VolumeDb = book[noise].Volume + volume;
        player.PitchScale = pitch * Vary(noise);
        player.Play();
        flat.Remove(player);
        flat.Add(player);

        if (noise < Noise.UiMove)
        {
            worldly.Add(player);
        }
        else
        {
            worldly.Remove(player);
        }
    }

    /// <inheritdoc />
    public void Play(Noise noise, Vector3 place, float volume = 0, float pitch = 1)
    {
        if (isHushed)
        {
            return;
        }

        if (Voice(noise, place) is not { } player)
        {
            return;
        }

        player.Stream = Pick(noise);
        player.VolumeDb = book[noise].Volume + volume + 2;
        player.PitchScale = pitch * Vary(noise);
        player.Position = place;
        player.Play();
        placed.Remove(player);
        placed.Add(player);
        recent.RemoveAll(start => start.Player == player);
        recent.Add((noise, player, clock));
    }

    /// <inheritdoc />
    public AudioStreamPlayer3D Loop(Noise noise, float reach)
    {
        AudioStreamPlayer3D player = new()
        {
            Stream = Pick(noise),
            VolumeDb = book[noise].Volume,
            Bus = SoundBus.World.ToString(),
            MaxDistance = reach,
            UnitSize = reach * 0.16f,
            AttenuationFilterCutoffHz = 9000
        };

        player.TreeEntered += () => loops.Add(player);
        player.TreeExiting += () => loops.Remove(player);

        // The same fire burns in many places, which would all flicker as one if they began together.
        player.TreeEntered += () =>
        {
            if (!isHushed)
            {
                player.Play((float)(player.Stream.GetLength() * Random.Shared.NextDouble()));
            }
        };
        return player;
    }

    /// <inheritdoc />
    public void Surround(Noise? noise, float volume = 0)
    {
        AudioStream? next = noise is { } chosen && !isHushed ? Pick(chosen) : null;

        // One blends into the other, and what is still to be heard goes on when it is asked for again.
        if (airs[air].Stream != next)
        {
            air = 1 - air;

            if (airs[air].Stream != next || !airs[air].Playing)
            {
                airs[air].Stop();
                airs[air].Stream = next;
                airs[air].VolumeDb = silence;
                airLevels[air] = 0;

                if (next is not null)
                {
                    airs[air].Play();
                }
            }
        }

        if (noise is { } heard)
        {
            airLoudness[air] = book[heard].Volume + volume;
        }
    }

    /// <inheritdoc />
    public void Echo(float share)
    {
        reverb.RoomSize = 0.35f + (0.5f * share);
        reverb.Damping = 0.55f;
        reverb.Hipass = 0.18f;
        reverb.PredelayMsec = 25 + (55 * share);
        reverb.Wet = 0.24f * share;
        reverb.Dry = 1;
    }

    /// <inheritdoc />
    public void ApplyLevels()
    {
        Level(SoundBus.Music, settings.Master * settings.Music);
        Level(SoundBus.World, settings.Master * settings.Effects);
        Level(SoundBus.Interface, settings.Master * settings.Effects);
    }

    /// <inheritdoc />
    public void Prepare()
    {
        foreach (Noise noise in Enum.GetValues<Noise>())
        {
            book[noise].Paths.ToList().ForEach(path => Load(path, IsLoop(noise)));
        }

        Enum.GetValues<Tune>().Where(tune => tune != Tune.Viewer).ToList().ForEach(tune => Music(tune));
    }

    /// <inheritdoc />
    public void Hush()
    {
        isHushed = true;

        foreach (Node child in GetTree().Root.FindChildren("*", nameof(AudioStreamPlayer), true, false).Concat(GetTree().Root.FindChildren("*", nameof(AudioStreamPlayer3D), true, false)))
        {
            child.Call(AudioStreamPlayer.MethodName.Stop);
        }
    }

    /// <inheritdoc />
    public override void _Process(double delta)
    {
        clock += delta;
        MusicTime += decks[deck].StreamPaused ? 0 : delta;
        duck = Mathf.MoveToward(duck, sting.Playing ? 1 : 0, (float)delta * (sting.Playing ? 4 : 0.8f));

        // The change is loud enough for the picture. The battle that follows leaves room for its sounds.
        if (Playing == Tune.Transformation && MusicTime > changeTime)
        {
            loudness[deck] = Mathf.MoveToward(loudness[deck], volumes[Tune.Champion], (float)delta * 0.5f);
        }

        for (int index = 0; index < decks.Length; index++)
        {
            levels[index] = Mathf.MoveToward(levels[index], index == deck ? 1 : 0, (float)delta * fadeSpeed);
            decks[index].VolumeDb = levels[index] <= 0 ? silence : Mathf.LinearToDb(MathF.Sqrt(levels[index])) + loudness[index] - (duck * 14);

            if (index != deck && levels[index] <= 0 && decks[index].Playing)
            {
                decks[index].Stop();
            }
        }

        for (int index = 0; index < airs.Length; index++)
        {
            airLevels[index] = Mathf.MoveToward(airLevels[index], index == air ? 1 : 0, (float)delta);
            airs[index].VolumeDb = airLevels[index] <= 0 ? silence : Mathf.LinearToDb(MathF.Sqrt(airLevels[index])) + airLoudness[index];

            if (index != air && airLevels[index] <= 0 && airs[index].Playing)
            {
                airs[index].Stop();
            }
        }

        if (IsStill)
        {
            Hold(); // What was asked for just before only begins now.
        }

        // A pause holds them by itself, and lets all of them go on afterwards.
        if (!GetTree().Paused)
        {
            loops.ForEach(Rest);
        }
    }

    private AudioStreamPlayer Deck(SoundBus bus)
    {
        AudioStreamPlayer player = new() { Bus = bus.ToString() };
        AddChild(player);
        return player;
    }

    private void Hold()
    {
        foreach (AudioStreamPlayer player in worldly)
        {
            player.StreamPaused = IsStill;
        }

        placed.ForEach(player => player.StreamPaused = IsStill);
    }

    // A fire costs as much beyond its reach as beside it, and a temple has more than a hundred.
    private void Rest(AudioStreamPlayer3D loop)
    {
        if (loop.GetViewport().GetCamera3D() is { } camera)
        {
            bool isFar = camera.GlobalPosition.DistanceTo(loop.GlobalPosition) > loop.MaxDistance;

            if (loop.StreamPaused != isFar)
            {
                loop.StreamPaused = isFar;
            }
        }
    }

    private void Level(SoundBus bus, float share)
    {
        int index = AudioServer.GetBusIndex(bus.ToString());
        AudioServer.SetBusMute(index, share <= 0.001f);
        AudioServer.SetBusVolumeDb(index, share <= 0.001f ? silence : Mathf.LinearToDb(share * share));
    }

    // Whatever plays the next sound in the world, or null when it would not be missed.
    private AudioStreamPlayer3D? Voice(Noise noise, Vector3 place)
    {
        Vector3? ear = GetViewport()?.GetCamera3D()?.GlobalPosition;

        float Far(Vector3 from)
            => ear is { } at ? at.DistanceTo(from) : 0;

        recent.RemoveAll(start => clock - start.Time >= together);
        (Noise Noise, AudioStreamPlayer3D Player, double Time)[] same = [.. recent.Where(start => start.Noise == noise)];

        // Many of a kind at one moment are only louder, not more. The nearest are heard.
        if (same.Length >= crowd)
        {
            AudioStreamPlayer3D farthest = same.Select(start => start.Player).MaxBy(player => Far(player.Position))!;
            return Far(place) < Far(farthest.Position) ? farthest : null;
        }

        return placed.Find(each => !each.Playing && !each.StreamPaused)
            ?? placed.Find(each => Far(each.Position) > each.MaxDistance)
            ?? (Far(place) > placed[0].MaxDistance ? null : placed[0]);
    }

    private float Vary(Noise noise)
        => noise >= Noise.UiMove && noise != Noise.UiType ? 1 : 0.95f + (0.1f * Random.Shared.NextSingle());

    private string MusicPath(Tune tune)
        => $"res://Assets/Audio/Music/{JsonNamingPolicy.SnakeCaseLower.ConvertName(tune.ToString())}.ogg";

    // The change and the battle after it are on one clock, so that the band does not miss a beat.
    private AudioStream Music(Tune tune)
    {
        if (tune != Tune.Transformation)
        {
            return Load(MusicPath(tune), tune is not (Tune.Fall or Tune.Dawn));
        }

        AudioStreamInteractive joined = new() { ClipCount = 2, InitialClip = 0 };
        joined.SetClipName(0, "change");
        joined.SetClipStream(0, Load(MusicPath(Tune.Transformation), false));
        joined.SetClipAutoAdvance(0, AudioStreamInteractive.AutoAdvanceMode.Enabled);
        joined.SetClipAutoAdvanceNextClip(0, 1);
        joined.SetClipName(1, "battle");
        joined.SetClipStream(1, Load(MusicPath(Tune.Champion), true));
        joined.AddTransition(0, 1, AudioStreamInteractive.TransitionFromTime.End, AudioStreamInteractive.TransitionToTime.Start, AudioStreamInteractive.FadeMode.Disabled, 0);
        return joined;
    }

    private bool IsLoop(Noise noise)
        => book[noise].IsLoop || noise == Noise.FoeHorde;

    private AudioStream Pick(Noise noise)
    {
        NoiseEntry entry = book[noise];
        int index = 0;

        if (entry.Paths.Count > 1)
        {
            // Never the same one twice in a row.
            index = Random.Shared.Next(entry.Paths.Count - 1);
            index += index >= last.GetValueOrDefault(noise, -1) && last.ContainsKey(noise) ? 1 : 0;
            last[noise] = index;
        }

        return Load(entry.Paths[index], IsLoop(noise));
    }

    private AudioStream Load(string path, bool isLoop)
    {
        if (!streams.TryGetValue(path, out AudioStream? stream))
        {
            stream = ResourceLoader.Load<AudioStream>(path);

            if (stream is AudioStreamOggVorbis vorbis)
            {
                vorbis.Loop = isLoop;
            }

            streams.Add(path, stream);
        }

        return stream;
    }
}
