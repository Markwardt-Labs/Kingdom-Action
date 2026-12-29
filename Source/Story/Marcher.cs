namespace Markwardt.MaximumMight;

/// <summary>One of those who march, and how far they have got.</summary>
/// <param name="who">Who.</param>
/// <param name="aside">How far to the side of the way they keep.</param>
/// <param name="end">Where they stop in the end.</param>
internal sealed class Marcher(Comrade who, float aside, Vector3 end)
{
    /// <summary>Who.</summary>
    public Comrade Who => who;

    /// <summary>How far to the side of the way they keep.</summary>
    public float Aside => aside;

    /// <summary>Where they stop in the end.</summary>
    public Vector3 End => end;

    /// <summary>The place of the way they go to next.</summary>
    public int Next { get; set; }

    /// <summary>Whether they have arrived.</summary>
    public bool IsThere { get; set; }
}
