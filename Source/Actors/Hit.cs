namespace Markwardt.KingdomAction;

/// <summary>A blow that lands.</summary>
/// <param name="From">Who struck, or null for a trap.</param>
/// <param name="Harm">How much health it costs.</param>
/// <param name="Way">Which way it throws, over the ground.</param>
/// <param name="Push">How hard it throws.</param>
/// <param name="IsHeavy">Whether it breaks guards and staggers.</param>
internal sealed record Hit(Actor? From, float Harm, Vector3 Way, float Push, bool IsHeavy = false);
