namespace Markwardt.MaximumMight;

/// <summary>One leap, climb or fall that is decided beforehand: the body follows its line, whatever is in the way.</summary>
/// <param name="Goal">Where the feet are in the end.</param>
/// <param name="Seconds">How long it takes.</param>
internal sealed record Flight(Vector3 Goal, float Seconds)
{
    /// <summary>How far its highest point lies above the higher one of its two ends.</summary>
    public float Height { get; init; }

    /// <summary>Whether it goes straight and always as fast, as a climb does, in place of the arc of a leap.</summary>
    public bool IsSteady { get; init; }

    /// <summary>Gets the yaw whoever flies turns to on the way, or null when they keep looking where they looked.</summary>
    public float? Facing { get; init; }

    /// <summary>How far the body turns over around its own middle on the way, as the axis and the angle around it, or zero to stay upright.</summary>
    public Vector3 Tumble { get; init; }

    /// <summary>The movement that is shown meanwhile, or null to leave the body as it is. One that is the same as that of the line before goes on.</summary>
    public string? Clip { get; init; }

    /// <summary>The movement that is repeated once that one is over, or null for its last moment to be held.</summary>
    public string? Then { get; init; }

    /// <summary>How fast that movement is played.</summary>
    public float Speed { get; init; } = 1;

    /// <summary>Whether that movement is repeated until the end.</summary>
    public bool IsLoop { get; init; }

    /// <summary>How hard the ground is hit in the end, or zero for not at all.</summary>
    public float Impact { get; init; }

    /// <summary>Finds a place on the line.</summary>
    /// <param name="from">Where it began.</param>
    /// <param name="share">How much of the time has passed, from zero to one.</param>
    /// <returns>The place.</returns>
    public Vector3 At(Vector3 from, float share)
    {
        Vector3 straight = from.Lerp(Goal, share);

        if (IsSteady)
        {
            return straight;
        }

        // Thrown things rise and fall for as long as the square roots of the two heights say.
        float top = MathF.Max(from.Y, Goal.Y) + Height;
        float rise = MathF.Sqrt(top - from.Y);
        float drop = MathF.Sqrt(top - Goal.Y);
        float time = (share * (rise + drop)) - rise;
        return straight with { Y = top - (time * time) };
    }
}
