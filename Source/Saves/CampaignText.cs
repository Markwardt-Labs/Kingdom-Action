namespace Markwardt.MaximumMight;

/// <summary>Turns campaigns into text and back.</summary>
internal sealed class CampaignText
{
    private readonly JsonSerializerOptions options = new()
    {
        WriteIndented = true,
        PropertyNamingPolicy = JsonNamingPolicy.CamelCase,
        Converters = { new PointConverter(), new JsonStringEnumConverter(JsonNamingPolicy.CamelCase) }
    };

    /// <summary>Writes a campaign.</summary>
    /// <param name="campaign">The campaign.</param>
    /// <returns>The text.</returns>
    public string Write(Campaign campaign)
        => JsonSerializer.Serialize(campaign, options);

    /// <summary>Reads a campaign. What is out of bounds in it is brought back into them.</summary>
    /// <param name="text">The text.</param>
    /// <param name="rules">What a name may be.</param>
    /// <returns>The campaign, or null when the text is none.</returns>
    public Campaign? Read(string text, CampaignRules rules)
    {
        try
        {
            if (JsonSerializer.Deserialize<Campaign>(text, options) is not { Name: not null, Look: not null } read)
            {
                return null;
            }

            string name = rules.Clean(read.Name);
            return read with
            {
                Name = name.Length > 0 ? name : "Soldier",
                Difficulty = Enum.IsDefined(read.Difficulty) ? read.Difficulty : Difficulty.Knight,
                Point = Enum.IsDefined(read.Point) ? read.Point : Enum.GetValues<StoryPoint>().LastOrDefault(point => point <= read.Point),
                Seconds = double.IsFinite(read.Seconds) ? Math.Max(read.Seconds, 0) : 0,
                Falls = Math.Max(read.Falls, 0),
                Turn = Math.Clamp(read.Turn, 0, int.MaxValue)
            };
        }
        catch (JsonException)
        {
            return null;
        }
    }
}
