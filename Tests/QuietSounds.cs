namespace Markwardt.KingdomAction;

/// <summary>Notes what would be heard, and plays nothing.</summary>
internal sealed class QuietSounds : ISounds
{
    /// <summary>Everything that would have been heard so far.</summary>
    public List<Noise> Heard { get; } = [];

    /// <inheritdoc />
    public Tune? Playing { get; private set; }

    /// <inheritdoc />
    public double MusicTime => 0;

    /// <inheritdoc />
    public Node Node { get; } = new();

    /// <inheritdoc />
    public void Play(Tune? tune, float fade = 1.5f)
        => Playing = tune;

    /// <inheritdoc />
    public void Sting(Tune tune)
    {
    }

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
    public void Hush()
        => Playing = null;
}
