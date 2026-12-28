namespace Markwardt.KingdomAction;

/// <summary>How a part of the story begins, for when the game goes on from there.</summary>
/// <param name="Place">Where the hero stands.</param>
/// <param name="Yaw">Which way he looks.</param>
/// <param name="State">The state of the temple.</param>
internal sealed record Setting(Vector3 Place, float Yaw, VaultState State)
{
    /// <summary>Those of the squad who are still with him.</summary>
    public IReadOnlyList<CastId> Squad { get; init; } = [];

    /// <summary>Whether he has been changed already.</summary>
    public bool IsChampion => State == VaultState.After;
}
