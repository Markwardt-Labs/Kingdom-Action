namespace Markwardt.KingdomAction;

/// <summary>Campaigns that are kept in memory, so that no test touches the player's own.</summary>
internal sealed class MemoryCampaigns : ICampaignStore
{
    private readonly Dictionary<int, Campaign> kept = [];

    /// <inheritdoc />
    public int Count => 4;

    /// <inheritdoc />
    public int? Latest => kept.OrderByDescending(entry => entry.Value.Saved).Select(entry => (int?)entry.Key).FirstOrDefault();

    /// <inheritdoc />
    public Campaign? Read(int slot)
        => kept.GetValueOrDefault(slot);

    /// <inheritdoc />
    public void Write(int slot, Campaign campaign)
        => kept[slot] = campaign;

    /// <inheritdoc />
    public void Delete(int slot)
        => kept.Remove(slot);
}
