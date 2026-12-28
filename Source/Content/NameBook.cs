namespace Markwardt.KingdomAction;

/// <summary>Names for a soldier whose player has none in mind.</summary>
internal sealed class NameBook
{
    /// <summary>The names.</summary>
    public IReadOnlyList<string> All { get; } =
    [
        "Alden", "Bram", "Cedric", "Corwin", "Dorian", "Edric", "Falk", "Garrick", "Hale", "Ivo", "Jorah", "Kellan", "Leif", "Merrick", "Osmund", "Perrin", "Rafe", "Roland", "Stellan", "Tobin", "Ulric", "Wendel", "Willem", "Yorick"
    ];

    /// <summary>Picks a name.</summary>
    /// <param name="dice">Picks it.</param>
    /// <param name="not">The name it must not be.</param>
    /// <returns>The name.</returns>
    public string Pick(Random dice, string not)
    {
        string[] others = [.. All.Where(name => name != not)];
        return others[dice.Next(others.Length)];
    }
}
