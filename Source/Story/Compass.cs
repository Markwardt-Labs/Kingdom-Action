namespace Markwardt.KingdomAction;

/// <summary>Turns around the vertical, for telling which way somebody looks. The temple leads to the north, into the mountain.</summary>
internal static class Compass
{
    /// <summary>Into the mountain.</summary>
    public static float North => MathF.PI;

    /// <summary>Out of it.</summary>
    public static float South => 0;

    /// <summary>To the right of whoever looks out of it.</summary>
    public static float East => MathF.PI * 0.5f;

    /// <summary>To the left of whoever looks out of it.</summary>
    public static float West => MathF.PI * -0.5f;
}
