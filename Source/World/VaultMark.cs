namespace Markwardt.KingdomAction;

/// <summary>A place that the builder of the temple has marked.</summary>
/// <param name="Name">Its name, which begins with what belongs there.</param>
/// <param name="Area">The part of the temple it is in.</param>
/// <param name="State">The only state it is there in, or null for both.</param>
/// <param name="Place">Where it is and how it is turned.</param>
internal sealed record VaultMark(string Name, VaultArea Area, VaultState? State, Transform3D Place)
{
    /// <summary>What belongs there: the name without its number.</summary>
    public string Kind => Name.LastIndexOf('_') is > 0 and int cut ? Name[..cut] : Name;
}
