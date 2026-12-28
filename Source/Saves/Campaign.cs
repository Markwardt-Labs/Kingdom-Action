namespace Markwardt.KingdomAction;

/// <summary>One playthrough, as it is kept on disk.</summary>
internal sealed record Campaign
{
    /// <summary>The name the player has given the hero.</summary>
    public required string Name { get; init; }

    /// <summary>What the hero looks like.</summary>
    public required HeroLook Look { get; init; }

    /// <summary>How hard it is.</summary>
    public Difficulty Difficulty { get; init; } = Difficulty.Knight;

    /// <summary>The last safe point.</summary>
    public StoryPoint Point { get; init; } = StoryPoint.Fall;

    /// <summary>The seconds that have been played.</summary>
    public double Seconds { get; init; }

    /// <summary>How often the hero has fallen.</summary>
    public int Falls { get; init; }

    /// <summary>When it was last written down.</summary>
    public DateTimeOffset Saved { get; init; }
}
