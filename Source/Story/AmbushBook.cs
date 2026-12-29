namespace Markwardt.MaximumMight;

/// <summary>Everybody who comes out of the side tunnels on the way out. They are brought in while nobody can see those, which may be a part of the story before the one they belong to, so they are written down here.</summary>
internal sealed class AmbushBook
{
    /// <summary>In the workshop of the masons.</summary>
    public AmbushPlan Workshop { get; } = new()
    {
        Sight = 0,
        Who =
        [
            (CastId.Rusher, new(59.2f, -35, -335.4f), Compass.East), (CastId.Rusher, new(82, -35, -336.4f), Compass.West), (CastId.Bearer, new(63.6f, -35, -306.6f), Compass.North),
            (CastId.Rusher, new(61, -35, -334.6f), Compass.East), (CastId.Thrower, new(80, -35, -335.4f), Compass.West), (CastId.Rusher, new(62.8f, -35, -308.6f), Compass.North)
        ]
    };

    /// <summary>On the shelf beyond the bridge of timber.</summary>
    public AmbushPlan Shelf { get; } = new()
    {
        Sight = 0,
        Who =
        [
            (CastId.Bearer, new(86.6f, 6, -128.6f), Compass.North), (CastId.Rusher, new(83, 6, -115.4f), Compass.North), (CastId.Bearer, new(53.8f, 6, -118.4f), Compass.North),
            (CastId.Rusher, new(85.2f, 6, -130.6f), Compass.North), (CastId.Thrower, new(82.8f, 6, -118), Compass.North), (CastId.Rusher, new(54, 6, -121), Compass.North)
        ]
    };

    /// <summary>Behind the pillars of the hall that the masons left standing.</summary>
    public AmbushPlan Pillars { get; } = new()
    {
        Sight = 9,
        Who =
        [
            (CastId.Bearer, new(30.4f, 15.5f, -80.4f), Compass.East), (CastId.Rusher, new(29.2f, 15.5f, -73), Compass.East), (CastId.Rusher, new(29.4f, 15.5f, -81.6f), Compass.East),
            (CastId.Thrower, new(28.6f, 15.5f, -77), Compass.East), (CastId.Bearer, new(28.8f, 15.5f, -74.6f), Compass.East)
        ]
    };
}
