namespace Markwardt.MaximumMight;

/// <summary>What the game knows about somebody who has a body in it.</summary>
/// <param name="Id">Who it is.</param>
/// <param name="File">The name of the folder and the model.</param>
/// <param name="Name">The name shown to the player.</param>
/// <param name="Title">What they are, in a few words.</param>
/// <param name="Group">The group they are listed in.</param>
/// <param name="About">A few sentences about them for the hall of heroes.</param>
/// <param name="Accent">The color of their speech bubbles and of the light behind them.</param>
internal sealed record CastMember(CastId Id, string File, string Name, string Title, CastGroup Group, string About, Color Accent)
{
    /// <summary>How high their voice is, where one is an ordinary man.</summary>
    public float Pitch { get; init; } = 1;

    /// <summary>How much thicker their upper arms are than those of an ordinary man, so that torn sleeves stay outside of them.</summary>
    public float ArmGirth { get; init; } = 1;

    /// <summary>How much wider than their legs what they wear on them is, so that a skirt or an apron stays outside of it.</summary>
    public float LegGirth { get; init; } = 1;

    /// <summary>How much wider than their trunk what they wear on it is, so that a cape stays outside of it.</summary>
    public float TrunkGirth { get; init; } = 1;

    /// <summary>Whether their hair is long and light: it swings more freely, stirs in a slow breeze of its own and is shaded smoothly.</summary>
    public bool HasFlowingHair { get; init; }

    /// <summary>How much of the light's own color the shine of their hair takes on, from 0 to 1. A dark mane of many locks would glow in the colors of the lamps.</summary>
    public float HairSheen { get; init; } = 1;

    /// <summary>How deep the strands painted on their hair are carved into it, from 0 to 1.</summary>
    public float HairRelief { get; init; }

    /// <summary>Whether the panels of their skirt are of light cloth, which swings widely and stirs in a slow breeze.</summary>
    public bool HasFlowingSkirt { get; init; }

    /// <summary>Whether they wear a cloak over armor, which stays hidden even where it comes through the cloth for a moment.</summary>
    public bool HasCloak { get; init; }

    /// <summary>The clips everybody shares that belong to this one as well, for the hall of heroes, on top of those in the model.</summary>
    public IReadOnlyList<string> Shared { get; init; } = [];

    /// <summary>What they say when they are looked at in the hall of heroes.</summary>
    public string Greeting { get; init; } = "";

    /// <summary>Whether the player's colors of hair, skin and eyes are laid over the model.</summary>
    public bool IsHero => Group == CastGroup.Hero;

    /// <summary>The place of the model in the project.</summary>
    public string Path => $"res://Assets/Characters/{File}/{File}.glb";
}
