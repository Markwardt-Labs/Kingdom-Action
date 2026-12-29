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
        [StoryPoint.Relic] = "The Heartquake",
        [StoryPoint.Reborn] = "The Heartquake, drained",
        [StoryPoint.Masons] = "The Masons' Way",
        [StoryPoint.Shaft] = "The Hoist Shaft",
        [StoryPoint.Gallery] = "The Long Gallery",
        [StoryPoint.Quarry] = "The Old Quarry",
        [StoryPoint.Leap] = "The Masons' Window",
        [StoryPoint.Dawn] = "First Light",
        [StoryPoint.Camp] = "The Pilgrims' Camp"
    };

    /// <inheritdoc />
    public string this[StoryPoint point] => names[point];
}
