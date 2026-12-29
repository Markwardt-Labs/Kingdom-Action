namespace Markwardt.MaximumMight;

/// <summary>The openings in the dome over the chamber of the relic.</summary>
internal sealed class DomeBook
{
    /// <summary>All of them, in the order in which they are used.</summary>
    public IReadOnlyList<DomeHole> Holes { get; } =
    [
        new(new(34, -13.6f, -269.4f), new(34, -13.6f, -272.4f), new(34, -36, -277.5f)),
        new(new(18.22f, -13.6f, -303.24f), new(20.52f, -13.6f, -301.31f), new(24.42f, -36, -298.03f)),
        new(new(50.87f, -13.6f, -278.18f), new(48.42f, -13.6f, -279.91f), new(44.24f, -36, -282.83f)),
        new(new(17.13f, -13.6f, -278.18f), new(19.58f, -13.6f, -279.91f), new(23.76f, -36, -282.83f)),
        new(new(49.78f, -13.6f, -303.24f), new(47.48f, -13.6f, -301.31f), new(43.58f, -36, -298.03f))
    ];
}
