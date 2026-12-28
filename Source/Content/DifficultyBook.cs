namespace Markwardt.KingdomAction;

/// <summary>What the levels of difficulty change.</summary>
internal interface IDifficultyBook
{
    /// <summary>Finds the rules of a level.</summary>
    /// <param name="level">The level.</param>
    /// <returns>Its rules.</returns>
    DifficultyRules this[Difficulty level] { get; }
}

/// <inheritdoc cref="IDifficultyBook" />
internal sealed class DifficultyBook : IDifficultyBook
{
    private readonly Dictionary<Difficulty, DifficultyRules> rules = new()
    {
        [Difficulty.Squire] = new("Squire", "Blows hurt less and enemies give longer warnings.", 0.6f, 1.35f, 1),
        [Difficulty.Knight] = new("Knight", "The fight as it is meant to be.", 1, 1, 2),
        [Difficulty.Warlord] = new("Warlord", "Blows hurt more, enemies are quicker, and more of them strike at once.", 1.5f, 0.8f, 3)
    };

    /// <inheritdoc />
    public DifficultyRules this[Difficulty level] => rules[level];
}
