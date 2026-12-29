namespace Markwardt.MaximumMight;

/// <summary>What the player wants the hero to do at one moment.</summary>
internal readonly record struct Intent
{
    /// <summary>Where to go over the ground, at most one long.</summary>
    public Vector3 Move { get; init; }

    /// <summary>Whether to walk rather than jog.</summary>
    public bool IsWalk { get; init; }

    /// <summary>Whether a light blow has just been asked for.</summary>
    public bool Light { get; init; }

    /// <summary>Whether a heavy blow has just been asked for.</summary>
    public bool Heavy { get; init; }

    /// <summary>Whether the guard is to be up.</summary>
    public bool IsBlock { get; init; }

    /// <summary>Whether a jump has just been asked for.</summary>
    public bool Jump { get; init; }

    /// <summary>Whether the jump is still held.</summary>
    public bool IsJumpHeld { get; init; }

    /// <summary>Whether to roll out of the way.</summary>
    public bool Dodge { get; init; }

    /// <summary>Whether to run as fast as he can, which goes before walking.</summary>
    public bool IsSprint { get; init; }

    /// <summary>Whether something is to be opened, taken or used.</summary>
    public bool Act { get; init; }
}
