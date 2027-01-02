namespace Markwardt.MaximumMight;

/// <summary>The air and the light of a place, apart from its fires.</summary>
internal sealed record Air
{
    /// <summary>The picture of the sky, or empty for a place without one.</summary>
    public string Sky { get; init; } = "";

    /// <summary>How bright the sky is.</summary>
    public float SkyEnergy { get; init; } = 1;

    /// <summary>The light that comes from everywhere.</summary>
    public required Color Ambient { get; init; }

    /// <summary>How strong it is.</summary>
    public required float AmbientEnergy { get; init; }

    /// <summary>The cool light along the upper outline of characters, which lifts them off a dark background.</summary>
    public Color Edge { get; init; } = Colors.Black;

    /// <summary>The color of what is far away.</summary>
    public Color Haze { get; init; } = Colors.Black;

    /// <summary>How soon things are lost in it.</summary>
    public float HazeDensity { get; init; }

    /// <summary>How bright the haze is.</summary>
    public float HazeEnergy { get; init; } = 1;

    /// <summary>How much what is far away takes on the color of the sky behind it.</summary>
    public float Depth { get; init; }

    /// <summary>The height below which the haze lies thicker.</summary>
    public float Bottom { get; init; } = -200;

    /// <summary>How much thicker it lies there.</summary>
    public float BottomDensity { get; init; }

    /// <summary>How thick the air is that beams of light are seen in.</summary>
    public float Dust { get; init; }

    /// <summary>The color of what floats in it.</summary>
    public Color DustColor { get; init; } = Colors.White;

    /// <summary>How far away it is still seen.</summary>
    public float DustReach { get; init; } = 60;

    /// <summary>The color of the moon or the sun.</summary>
    public Color Sun { get; init; } = Colors.White;

    /// <summary>How strong it is, or zero for none.</summary>
    public float SunEnergy { get; init; }

    /// <summary>Where it stands: how high and from which side, in degrees.</summary>
    public Vector2 SunPlace { get; init; }

    /// <summary>How far from the eye it still throws shadows.</summary>
    public float ShadowReach { get; init; } = 70;

    /// <summary>The brightness of the whole picture.</summary>
    public float Exposure { get; init; } = 1;

    /// <summary>How much echoes here, from zero to one.</summary>
    public float Echo { get; init; } = 0.6f;

    /// <summary>What is heard everywhere here.</summary>
    public Noise Sound { get; init; } = Noise.CaveLoop;
}
