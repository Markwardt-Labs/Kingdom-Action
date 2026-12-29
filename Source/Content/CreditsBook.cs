namespace Markwardt.MaximumMight;

/// <summary>What the credits say.</summary>
internal sealed class CreditsBook
{
    /// <summary>The parts of the credits: a heading and its lines. The first has none, as it stands under the logo.</summary>
    public IReadOnlyList<(string Heading, string[] Lines)> Parts { get; } =
    [
        ("", ["A game by Markwardt Labs"]),
        ("Engine", ["Godot Engine, by Juan Linietsky, Ariel Manzur and contributors", ".NET, by Microsoft and contributors"]),
        ("Bodies", ["Shaped from the base mesh and targets of MakeHuman and MPFB2, released under CC0 by the MakeHuman community"]),
        ("Movements", ["Built on the Universal Animation Library 1 and 2 by Quaternius, released under CC0"]),
        ("Letters", ["New Rocker by Pablo Impallari, SIL Open Font License 1.1", "Alegreya Sans by Juan Pablo del Peral, Huerta Tipográfica, SIL Open Font License 1.1"]),
        ("Music and sounds", ["Composed, performed and mixed for this game", "The full list of sources is in Assets/Audio/SOURCES.md"]),
        ("Thank you", ["for walking down the stairs with them"])
    ];
}
