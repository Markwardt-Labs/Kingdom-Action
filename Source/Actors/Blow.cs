namespace Markwardt.MaximumMight;

/// <summary>One way to strike.</summary>
/// <param name="Clip">The movement.</param>
/// <param name="Impacts">The seconds of the movement at which it strikes.</param>
/// <param name="Harm">How much health it costs whoever it hits.</param>
internal sealed record Blow(string Clip, float[] Impacts, float Harm)
{
    /// <summary>How fast the movement is played.</summary>
    public float Speed { get; init; } = 1;

    /// <summary>The second of the movement it begins at.</summary>
    public float From { get; init; }

    /// <summary>The second of the movement from which on the next blow can follow.</summary>
    public float Chain { get; init; }

    /// <summary>The second of the movement from which on the body is free again.</summary>
    public float End { get; init; }

    /// <summary>How far it reaches, from the middle of the body.</summary>
    public float Reach { get; init; } = 2.2f;

    /// <summary>How wide it sweeps, in degrees.</summary>
    public float Arc { get; init; } = 130;

    /// <summary>How hard it throws back.</summary>
    public float Push { get; init; } = 3;

    /// <summary>Whether it breaks guards and staggers.</summary>
    public bool IsHeavy { get; init; }

    /// <summary>How far whoever strikes goes along to reach somebody.</summary>
    public float Stride { get; init; } = 1.4f;

    /// <summary>How many seconds of the movement before it strikes the blade has been drawn back and is swung, from when on it leaves a trail.</summary>
    public float Sweep { get; init; } = 0.17f;

    /// <summary>What is heard when it is swung.</summary>
    public Noise Noise { get; init; } = Noise.Swing;
}
