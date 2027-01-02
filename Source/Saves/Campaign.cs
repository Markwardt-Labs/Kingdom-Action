namespace Markwardt.MaximumMight;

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

    /// <summary>Its number among all that have been written down. It tells which was the last one even if the clock of the computer was wrong, and is zero in campaigns from before there were any.</summary>
    public long Turn { get; init; }
}

/// <summary>What a campaign tells beyond what is kept of it.</summary>
internal static class CampaignExtensions
{
    extension(Campaign campaign)
    {
        /// <summary>Whether the relic has already changed the hero.</summary>
        public bool IsReborn => campaign.Point >= StoryPoint.Reborn;
    }

    extension(IEnumerable<(int Slot, Campaign Campaign)> kept)
    {
        /// <summary>The place that was written last, or null when there is none.</summary>
        public int? Latest => kept.OrderByDescending(entry => entry.Campaign.Turn).ThenByDescending(entry => entry.Campaign.Saved).Select(entry => (int?)entry.Slot).FirstOrDefault();

        /// <summary>The number of the next one that is written.</summary>
        public long NextTurn => kept.Select(entry => entry.Campaign.Turn).DefaultIfEmpty().Max() + 1;
    }
}
