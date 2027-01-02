namespace Markwardt.MaximumMight;

/// <summary>Notes what would be heard, and plays nothing.</summary>
internal sealed class QuietSounds : ISounds
{
    /// <summary>Everything that would have been heard so far.</summary>
    public List<Noise> Heard { get; } = [];

    /// <summary>The music that was asked for, in turn, and null for silence.</summary>
    public List<Tune?> Asked { get; } = [];

    /// <summary>How many worlds have been left.</summary>
    public int Worlds { get; private set; }

    /// <inheritdoc />
    public Tune? Playing { get; private set; }

    /// <inheritdoc />
    public double MusicTime => 0;

    /// <inheritdoc />
    public bool IsStill { get; set; }

    /// <inheritdoc />
    public Node Node { get; } = new();

    /// <inheritdoc />
    public void Play(Tune? tune, float fade = 1.5f)
    {
        Asked.Add(tune);
        Playing = tune;
    }

    /// <inheritdoc />
    public void Sting(Tune tune)
    {
    }

    /// <inheritdoc />
    public void Leave()
        => Worlds++;

    /// <inheritdoc />
    public void Play(Noise noise, float volume = 0, float pitch = 1)
        => Heard.Add(noise);

    /// <inheritdoc />
    public void Play(Noise noise, Vector3 place, float volume = 0, float pitch = 1)
        => Heard.Add(noise);

    /// <inheritdoc />
    public AudioStreamPlayer3D Loop(Noise noise, float reach)
        => new();

    /// <inheritdoc />
    public void Surround(Noise? noise, float volume = 0)
    {
    }

    /// <inheritdoc />
    public void Echo(float share)
    {
    }

    /// <inheritdoc />
    public void ApplyLevels()
    {
    }

    /// <inheritdoc />
    public void Prepare()
    {
    }

    /// <inheritdoc />
    public void Hush()
        => Playing = null;
}
