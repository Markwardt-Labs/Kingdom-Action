namespace Markwardt.MaximumMight;

/// <summary>The air of every place.</summary>
internal sealed class AirBook
{
    /// <summary>The mountain in the night of the storm.</summary>
    public Air Storm { get; } = new()
    {
        Sky = "res://Assets/Sky/storm_night.jpg",
        SkyEnergy = 1.15f,
        Ambient = new Color(0.5f, 0.42f, 0.72f),
        AmbientEnergy = 0.55f,
        Haze = new Color(0.24f, 0.15f, 0.28f),
        HazeEnergy = 0.6f,
        HazeDensity = 0.0008f,
        Depth = 0.7f,
        Dust = 0.003f,
        DustColor = new Color(0.75f, 0.6f, 0.8f),
        Sun = new Color(0.62f, 0.68f, 1),
        SunEnergy = 1.1f,
        SunPlace = new Vector2(43, -23),
        Exposure = 1.2f,
        Echo = 0.05f,
        Sound = Noise.WindLoop
    };

    /// <summary>The mountain when the storm has passed.</summary>
    public Air Dawn { get; } = new()
    {
        Sky = "res://Assets/Sky/first_light.jpg",
        SkyEnergy = 1.1f,
        Ambient = new Color(0.72f, 0.62f, 0.8f),
        AmbientEnergy = 0.8f,
        Haze = new Color(0.8f, 0.58f, 0.55f),
        HazeEnergy = 0.7f,
        HazeDensity = 0.0005f,
        Depth = 0.7f,
        Dust = 0.002f,
        DustColor = new Color(1, 0.85f, 0.75f),
        Sun = new Color(1, 0.72f, 0.45f),
        SunEnergy = 1.9f,
        SunPlace = new Vector2(15, 50),
        Exposure = 1.1f,
        Echo = 0.02f,
        Sound = Noise.WindLoop
    };

    /// <summary>The halls near the doors.</summary>
    public Air Halls { get; } = new() { Ambient = new Color(0.6f, 0.58f, 0.68f), AmbientEnergy = 0.95f, Dust = 0.01f, DustColor = new Color(0.6f, 0.68f, 0.9f), Exposure = 1.35f, Echo = 0.6f };

    /// <summary>The shaft of the great stair.</summary>
    public Air Shaft => Halls with { Echo = 0.8f };

    /// <summary>The cavern of the causeway.</summary>
    public Air Cavern { get; } = new()
    {
        Ambient = new Color(0.48f, 0.55f, 0.8f),
        AmbientEnergy = 0.9f,
        Haze = new Color(0.12f, 0.16f, 0.34f),
        HazeEnergy = 0.8f,
        HazeDensity = 0.004f,
        Bottom = -44,
        BottomDensity = 0.1f,
        Dust = 0.008f,
        DustColor = new Color(0.55f, 0.62f, 0.9f),
        DustReach = 110,
        Exposure = 1.35f,
        Echo = 1
    };

    /// <summary>The rooms below.</summary>
    public Air Depths { get; } = new() { Ambient = new Color(0.42f, 0.6f, 0.62f), AmbientEnergy = 1.15f, Dust = 0.014f, DustColor = new Color(0.55f, 0.75f, 0.72f), Exposure = 1.35f, Echo = 0.55f };

    /// <summary>The chamber of the relic.</summary>
    public Air Chamber { get; } = new() { Ambient = new Color(0.6f, 0.53f, 0.76f), AmbientEnergy = 0.9f, Dust = 0.01f, DustColor = new Color(0.65f, 0.6f, 0.95f), Exposure = 1.35f, Echo = 0.85f };

    /// <summary>The rough tunnels of the masons.</summary>
    public Air Tunnels { get; } = new() { Ambient = new Color(0.56f, 0.54f, 0.7f), AmbientEnergy = 0.95f, Dust = 0.008f, DustColor = new Color(0.85f, 0.68f, 0.55f), Exposure = 1.35f, Echo = 0.5f };

    /// <summary>The upper tunnels of the masons, into which the morning comes from outside.</summary>
    public Air Draft { get; } = new() { Ambient = new Color(0.5f, 0.62f, 0.86f), AmbientEnergy = 1.05f, Dust = 0.0065f, DustColor = new Color(0.55f, 0.72f, 1), Exposure = 1.35f, Echo = 0.4f };

    /// <summary>The hall in which everybody can be looked at.</summary>
    public Air Heroes { get; } = new() { Ambient = new Color(0.44f, 0.46f, 0.66f), AmbientEnergy = 0.62f, Haze = new Color(0.05f, 0.05f, 0.1f), HazeDensity = 0.012f, Dust = 0.012f, DustColor = new Color(0.52f, 0.52f, 0.55f), Echo = 0.4f };

    /// <summary>The land around the capital on a morning of peace. Its sky and its haze are painted by the shaders of the capital.</summary>
    public Air Peace { get; } = new()
    {
        Ambient = new Color(0.60f, 0.70f, 0.95f),
        AmbientEnergy = 0.75f,
        Sun = new Color(1, 0.83f, 0.60f),
        SunEnergy = 2.9f,
        SunPlace = new Vector2(24, -65),
        ShadowReach = 620,
        Echo = 0,
        Sound = Noise.WindLoop
    };

    /// <summary>The same land under the smoke of the siege.</summary>
    public Air Siege { get; } = new()
    {
        Ambient = new Color(0.42f, 0.42f, 0.58f),
        AmbientEnergy = 0.4f,
        Sun = new Color(1, 0.50f, 0.22f),
        SunEnergy = 0.75f,
        SunPlace = new Vector2(24, -65),
        ShadowReach = 620,
        Echo = 0,
        Sound = Noise.FoeHorde
    };

    /// <summary>Gets the air of a part of the temple.</summary>
    /// <param name="area">The part.</param>
    /// <param name="state">The state the temple is in.</param>
    /// <param name="height">How high up in it.</param>
    /// <returns>Its air. While the temple falls, it is full of dust and lit by fires that have spread.</returns>
    public Air Of(VaultArea area, VaultState state, float height = 0)
    {
        Air outside = state == VaultState.Before ? Storm : Dawn;

        if (area == VaultArea.Outside)
        {
            return outside;
        }

        bool isAiry = IsAiry(area, height);
        Air air = (area switch
        {
            VaultArea.Gatehall or VaultArea.Carvings => Halls,
            VaultArea.GreatStair => Shaft,
            VaultArea.Causeway => Cavern,
            VaultArea.Undercroft => Depths,
            VaultArea.MasonsStair or VaultArea.MasonsGallery => isAiry ? Draft : Tunnels,
            _ => Chamber
        }) with
        { Sky = outside.Sky, SkyEnergy = outside.SkyEnergy, Sun = outside.Sun, SunPlace = outside.SunPlace };
        return state == VaultState.Before || isAiry ? air : air with
        {
            Ambient = air.Ambient.Lerp(new Color(0.8f, 0.55f, 0.45f), 0.16f),
            Dust = air.Dust * 1.15f,
            DustColor = air.DustColor.Lerp(new Color(1, 0.7f, 0.5f), 0.2f)
        };
    }

    /// <summary>Whether the air from outside reaches a place in the mountain.</summary>
    /// <param name="area">The part of the temple.</param>
    /// <param name="height">How high up in it.</param>
    /// <returns>Whether it does.</returns>
    public bool IsAiry(VaultArea area, float height)
        => area == VaultArea.MasonsGallery && height > 11.5f;
}
