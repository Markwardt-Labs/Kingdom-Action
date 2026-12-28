namespace Markwardt.KingdomAction;

/// <summary>What the player has chosen for the hero, as places in the lists of <see cref="IPalette"/>. New colors go at the end of those lists, since a campaign keeps the places.</summary>
/// <param name="Skin">The color of his skin.</param>
/// <param name="Hair">The color of his hair.</param>
/// <param name="Eyes">The color of his eyes.</param>
internal sealed record HeroLook(int Skin = 2, int Hair = 1, int Eyes = 0);
