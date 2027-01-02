namespace Markwardt.MaximumMight;

/// <summary>A leg of a skeleton, by the places of its bones, and what keeps its foot on the ground.</summary>
/// <param name="Thigh">The upper leg.</param>
/// <param name="Shin">The lower leg.</param>
/// <param name="Foot">The foot, which turns at the ankle.</param>
/// <param name="Toes">The toes, which turn at the ball of the foot.</param>
/// <param name="Hold">What keeps the foot where it has come down.</param>
internal sealed record Leg(int Thigh, int Shin, int Foot, int Toes, Foothold Hold)
{
    /// <summary>Whether the skeleton has all of it.</summary>
    public bool IsWhole => Thigh >= 0 && Shin >= 0 && Foot >= 0 && Toes >= 0;
}
