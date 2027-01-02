namespace Markwardt.MaximumMight;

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

    /// <summary>Finds out whether nothing is kept in a place, not even something that cannot be read.</summary>
    /// <param name="slot">The place.</param>
    /// <returns>Whether it is free.</returns>
    bool IsFree(int slot);

    /// <summary>Writes a campaign.</summary>
    /// <param name="slot">Its place.</param>
    /// <param name="campaign">The campaign.</param>
    /// <returns>Whether it is kept now. If not, the place holds what it held before.</returns>
    bool Write(int slot, Campaign campaign);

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
    public int? Latest => Kept.Latest;

    private IEnumerable<(int Slot, Campaign Campaign)> Kept => Enumerable.Range(0, Count).Select(slot => (Slot: slot, Campaign: Read(slot))).Where(entry => entry.Campaign is not null).Select(entry => (entry.Slot, entry.Campaign!));

    /// <inheritdoc />
    public Campaign? Read(int slot)
    {
        using FileAccess? file = FileAccess.FileExists(PathOf(slot)) ? FileAccess.Open(PathOf(slot), FileAccess.ModeFlags.Read) : null;
        return file is null ? null : text.Read(file.GetAsText(), rules);
    }

    /// <inheritdoc />
    public bool IsFree(int slot)
        => !FileAccess.FileExists(PathOf(slot));

    /// <inheritdoc />
    public bool Write(int slot, Campaign campaign)
    {
        // Written beside the old one first, so that a crash in the middle of it never costs the campaign.
        string draft = $"{PathOf(slot)}.new";
        string written = text.Write(campaign with { Turn = Kept.NextTurn });

        using (FileAccess? file = FileAccess.Open(draft, FileAccess.ModeFlags.Write))
        {
            file?.StoreString(written);
        }

        // A full disk shows only once the file is closed, and nobody tells of it.
        if (FileAccess.FileExists(draft) && FileAccess.GetFileAsString(draft) == written && DirAccess.RenameAbsolute(draft, PathOf(slot)) == Error.Ok)
        {
            return true;
        }

        GD.PushError("The campaign could not be written.");
        return false;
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
