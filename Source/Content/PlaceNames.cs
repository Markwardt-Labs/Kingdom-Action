namespace Markwardt.MaximumMight;

/// <summary>What the safe points are called where campaigns are listed.</summary>
internal interface IPlaceNames
{
    /// <summary>Names a safe point.</summary>
    /// <param name="point">The safe point.</param>
    /// <returns>Its name.</returns>
    string this[StoryPoint point] { get; }
}

/// <inheritdoc cref="IPlaceNames" />
internal sealed class PlaceNames : IPlaceNames
{
    private readonly Dictionary<StoryPoint, string> names = new()
    {
        [StoryPoint.Fall] = "The Fall of Valdrenn",
        [StoryPoint.Path] = "The Pilgrims' Path",
        [StoryPoint.Doors] = "The Founder's Vault",
        [StoryPoint.FirstBlood] = "The Great Stair",
        [StoryPoint.HoldingTheLine] = "The Causeway",
        [StoryPoint.Alone] = "The Undercroft",
        [StoryPoint.Last] = "The Last of Six",
        [StoryPoint.Relic] = "The Wellstone",
        [StoryPoint.Reborn] = "The Wellstone, drained",
        [StoryPoint.Traps] = "The Ossuary",
        [StoryPoint.Causeway] = "The Broken Causeway",
        [StoryPoint.Statue] = "The Kneeling Smith",
        [StoryPoint.Stair] = "The Ruined Stair",
        [StoryPoint.Carvings] = "The Hall of Carvings",
        [StoryPoint.Gatehall] = "The Gatehall",
        [StoryPoint.Dawn] = "First Light",
        [StoryPoint.Camp] = "The Pilgrims' Camp"
    };

    /// <inheritdoc />
    public string this[StoryPoint point] => names[point];
}
