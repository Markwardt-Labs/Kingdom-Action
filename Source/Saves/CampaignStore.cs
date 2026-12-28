namespace Markwardt.KingdomAction;

/// <summary>Keeps the player's campaigns between runs of the game, in a few places.</summary>
internal interface ICampaignStore
{
    /// <summary>How many places there are.</summary>
    int Count { get; }

    /// <summary>The place that was played last, or null when none has been.</summary>
    int? Latest { get; }

    /// <summary>Reads a campaign.</summary>
    /// <param name="slot">Its place, counted from zero.</param>
    /// <returns>The campaign, or null when the place is free or cannot be read.</returns>
    Campaign? Read(int slot);

    /// <summary>Writes a campaign.</summary>
    /// <param name="slot">Its place.</param>
    /// <param name="campaign">The campaign.</param>
    void Write(int slot, Campaign campaign);

    /// <summary>Frees a place.</summary>
    /// <param name="slot">The place.</param>
    void Delete(int slot);
}

/// <inheritdoc cref="ICampaignStore" />
[ExcludeFromCodeCoverage]
internal sealed class CampaignStore : ICampaignStore
{
    private readonly CampaignText text = new();
    private readonly CampaignRules rules = new();

    /// <inheritdoc />
    public int Count => 4;

    /// <inheritdoc />
    public int? Latest => Enumerable.Range(0, Count)
        .Select(slot => (Slot: slot, Campaign: Read(slot)))
        .Where(entry => entry.Campaign is not null)
        .OrderByDescending(entry => entry.Campaign!.Saved)
        .Select(entry => (int?)entry.Slot)
        .FirstOrDefault();

    /// <inheritdoc />
    public Campaign? Read(int slot)
    {
        using FileAccess? file = FileAccess.FileExists(PathOf(slot)) ? FileAccess.Open(PathOf(slot), FileAccess.ModeFlags.Read) : null;
        return file is null ? null : text.Read(file.GetAsText(), rules);
    }

    /// <inheritdoc />
    public void Write(int slot, Campaign campaign)
    {
        // Written beside the old one first, so that a crash in the middle of it never costs the campaign.
        string draft = $"{PathOf(slot)}.new";
        using (FileAccess? file = FileAccess.Open(draft, FileAccess.ModeFlags.Write))
        {
            if (file is null || !file.StoreString(text.Write(campaign)))
            {
                GD.PushError($"The campaign could not be written: {FileAccess.GetOpenError()}");
                return;
            }
        }

        DirAccess.RenameAbsolute(draft, PathOf(slot));
    }

    /// <inheritdoc />
    public void Delete(int slot)
    {
        if (FileAccess.FileExists(PathOf(slot)))
        {
            DirAccess.RemoveAbsolute(PathOf(slot));
        }
    }

    private string PathOf(int slot)
        => $"user://campaign_{slot + 1}.json";
}
