namespace Markwardt.MaximumMight;

/// <summary>Campaigns that are kept in memory, so that no test touches the player's own.</summary>
internal sealed class MemoryCampaigns : ICampaignStore
{
    private readonly Dictionary<int, Campaign> kept = [];

    /// <inheritdoc />
    public int Count => 4;

    /// <summary>Whether nothing more can be written, as on a full disk.</summary>
    public bool IsFull { get; set; }

    /// <summary>The places that hold something nobody can read.</summary>
    public HashSet<int> Spoiled { get; } = [];

    /// <inheritdoc />
    public int? Latest => Kept.Latest;

    private IEnumerable<(int Slot, Campaign Campaign)> Kept => kept.Select(entry => (entry.Key, entry.Value));

    /// <inheritdoc />
    public Campaign? Read(int slot)
        => kept.GetValueOrDefault(slot);

    /// <inheritdoc />
    public bool IsFree(int slot)
        => !kept.ContainsKey(slot) && !Spoiled.Contains(slot);

    /// <inheritdoc />
    public bool Write(int slot, Campaign campaign)
    {
        if (!IsFull)
        {
            kept[slot] = campaign with { Turn = Kept.NextTurn };
            Spoiled.Remove(slot);
        }

        return !IsFull;
    }

    /// <inheritdoc />
    public void Delete(int slot)
    {
        kept.Remove(slot);
        Spoiled.Remove(slot);
    }
}
