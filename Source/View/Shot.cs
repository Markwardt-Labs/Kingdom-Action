namespace Markwardt.MaximumMight;

/// <summary>One picture of a scene: where the camera stands and looks, and where it goes meanwhile.</summary>
/// <param name="From">Where it stands at first.</param>
/// <param name="At">What it looks at first.</param>
internal sealed record Shot(Vector3 From, Vector3 At)
{
    /// <summary>Where it stands at the end, or null to stand still.</summary>
    public Vector3? To { get; init; }

    /// <summary>What it circles around on its way, or null to go straight.</summary>
    public Vector3? Around { get; init; }

    /// <summary>What it looks at in the end, or null for the same as at first.</summary>
    public Vector3? AtEnd { get; init; }

    /// <summary>Somebody whose head it follows with its look, in place of a point.</summary>
    public Actor? On { get; init; }

    /// <summary>How long it takes to get to the end.</summary>
    public float Seconds { get; init; } = 6;

    /// <summary>The angle it sees.</summary>
    public float Fov { get; init; } = 42;

    /// <summary>The seconds it takes to get there from the picture before, or zero to cut.</summary>
    public float Blend { get; init; }

    /// <summary>How unsteady it is held.</summary>
    public float Sway { get; init; } = 0.4f;
}
