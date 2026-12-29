namespace Markwardt.MaximumMight;

/// <summary>One kind of minion.</summary>
/// <param name="Who">Whose body it has.</param>
/// <param name="Speed">How fast it runs.</param>
/// <param name="First">Its usual blow.</param>
/// <param name="Second">Its other blow.</param>
internal sealed record FoeKind(CastId Who, float Speed, Blow First, Blow Second)
{
    /// <summary>How far away it likes to stand while it waits.</summary>
    public float Distance { get; init; } = 3.4f;

    /// <summary>Whether it stands behind a shield.</summary>
    public bool HasShield { get; init; }

    /// <summary>Whether its usual blow is thrown from afar.</summary>
    public bool IsThrower { get; init; }

    /// <summary>How long it waits between blows, at least.</summary>
    public float Patience { get; init; } = 1.6f;

    /// <summary>How deep its voice is.</summary>
    public float Pitch { get; init; } = 1;

    /// <summary>Whether nothing can harm it: it has no health to lose, and only the story ends it.</summary>
    public bool IsDeathless { get; init; }
}
