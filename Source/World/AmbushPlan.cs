namespace Markwardt.MaximumMight;

/// <summary>Minions who are to stand in wait together.</summary>
internal sealed record AmbushPlan
{
    /// <summary>How far they see.</summary>
    public required float Sight { get; init; }

    /// <summary>Which kind and where, with the way they look.</summary>
    public required IReadOnlyList<(CastId Kind, Vector3 Place, float Yaw)> Who { get; init; }
}
