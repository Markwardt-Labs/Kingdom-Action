namespace Markwardt.KingdomAction;

/// <summary>The colors the hero can be given.</summary>
internal interface IPalette
{
    /// <summary>The colors of skin.</summary>
    IReadOnlyList<Swatch> Skins { get; }

    /// <summary>The colors of hair.</summary>
    IReadOnlyList<Swatch> Hairs { get; }

    /// <summary>The colors of eyes.</summary>
    IReadOnlyList<Swatch> Eyes { get; }

    /// <summary>The skin the models are painted in, which other skins are measured against.</summary>
    Color PaintedSkin { get; }

    /// <summary>The iris the models are painted with, which other eyes are measured against.</summary>
    Color PaintedIris { get; }
}

/// <inheritdoc cref="IPalette" />
internal sealed class Palette : IPalette
{
    /// <inheritdoc />
    public IReadOnlyList<Swatch> Skins { get; } =
    [
        new("Snow", new Color("eebfa2")),
        new("Fair", new Color("e2a781")),
        new("Tanned", new Color("cf9068")),
        new("Honey", new Color("bd7e52")),
        new("Olive", new Color("a8784d")),
        new("Copper", new Color("99603c")),
        new("Umber", new Color("7a4a2e")),
        new("Ebony", new Color("553223"))
    ];

    /// <inheritdoc />
    public IReadOnlyList<Swatch> Hairs { get; } =
    [
        new("Raven", new Color("1d1a1e")),
        new("Dark brown", new Color("3b2416")),
        new("Chestnut", new Color("6b3a1c")),
        new("Copper", new Color("a34a1a")),
        new("Flame", new Color("c2300f")),
        new("Sand", new Color("a87c48")),
        new("Gold", new Color("dba33c")),
        new("Ash", new Color("8b857e")),
        new("Silver", new Color("cfd0d6")),
        new("Midnight", new Color("26355f"))
    ];

    /// <inheritdoc />
    public IReadOnlyList<Swatch> Eyes { get; } =
    [
        new("Brown", new Color("7a5230")),
        new("Dark", new Color("46301f")),
        new("Hazel", new Color("8f7431")),
        new("Green", new Color("4f8f45")),
        new("Sea", new Color("3a9b94")),
        new("Blue", new Color("3f78c0")),
        new("Ice", new Color("9cc4de")),
        new("Grey", new Color("83898f")),
        new("Amber", new Color("cf8a1f")),
        new("Violet", new Color("7c55b8"))
    ];

    /// <inheritdoc />
    public Color PaintedSkin { get; } = new("cf9068");

    /// <inheritdoc />
    public Color PaintedIris { get; } = new("7a5230");
}
