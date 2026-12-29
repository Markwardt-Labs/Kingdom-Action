namespace Markwardt.MaximumMight;

/// <summary>Everybody who stands in wait on the way out. They are brought in from wherever they cannot be seen, which more than one part of the story does, so they are written down here.</summary>
internal sealed class AmbushBook
{
    /// <summary>Among the traps of the undercroft.</summary>
    public AmbushPlan Traps { get; } = new() { Sight = 12, Who = [(CastId.Rusher, new(31.4f, -34, -234), Compass.North), (CastId.Rusher, new(35.6f, -34, -232.6f), Compass.North), (CastId.Rusher, new(37.6f, -34, -236.4f), Compass.West), (CastId.Rusher, new(30, -34, -237.6f), Compass.North)] };

    /// <summary>On the platform where the line was held.</summary>
    public AmbushPlan Line { get; } = new() { Sight = 17, Who = [(CastId.Bearer, new(0.4f, -30, -153), Compass.North), (CastId.Rusher, new(-4.6f, -30, -150.6f), Compass.North), (CastId.Rusher, new(4.8f, -30, -151), Compass.North), (CastId.Thrower, new(-3.2f, -30, -145.4f), Compass.North)] };

    /// <summary>Beyond the kneeling smith.</summary>
    public AmbushPlan Smith { get; } = new() { Sight = 13, Who = [(CastId.Thrower, new(1.6f, -30, -114.2f), Compass.North)] };

    /// <summary>At the foot of the great stair.</summary>
    public AmbushPlan StairFoot { get; } = new() { Sight = 11, Who = [(CastId.Rusher, new(-4, -30, -97), Compass.North), (CastId.Rusher, new(3.6f, -30, -95), Compass.North), (CastId.Bearer, new(0, -30, -93), Compass.North)] };

    /// <summary>On a landing of the great stair.</summary>
    public AmbushPlan StairThrower { get; } = new() { Sight = 9, Who = [(CastId.Thrower, new(12, -24, -84.4f), Compass.West)] };

    /// <summary>On the balcony where the knight fell.</summary>
    public AmbushPlan Balcony { get; } = new() { Sight = 15, Who = [(CastId.Bearer, new(9, -18, -103), Compass.East), (CastId.Rusher, new(11.4f, -18, -108.6f), Compass.South), (CastId.Rusher, new(6.6f, -18, -110), Compass.East), (CastId.Rusher, new(13.4f, -18, -106.4f), Compass.South), (CastId.Thrower, new(5.4f, -18, -104), Compass.East)] };

    /// <summary>Early in the hall of carvings.</summary>
    public AmbushPlan CarvingsNear { get; } = new() { Sight = 10, Who = [(CastId.Rusher, new(-1.6f, -6, -63), Compass.North), (CastId.Rusher, new(2, -6, -62), Compass.North)] };

    /// <summary>Farther into the hall of carvings.</summary>
    public AmbushPlan CarvingsFar { get; } = new() { Sight = 12, Who = [(CastId.Bearer, new(0, -6, -48.6f), Compass.North), (CastId.Thrower, new(3, -6, -47.4f), Compass.North), (CastId.Rusher, new(-3, -6, -48), Compass.North)] };
}
