namespace Markwardt.KingdomAction;

/// <summary>What a level of difficulty changes.</summary>
/// <param name="Name">What it is called.</param>
/// <param name="About">What it is like.</param>
/// <param name="Harm">The factor on whatever harms the hero.</param>
/// <param name="Warning">The factor on how long enemies wind up before they strike.</param>
/// <param name="Attackers">How many of a crowd strike at once.</param>
internal sealed record DifficultyRules(string Name, string About, float Harm, float Warning, int Attackers);
