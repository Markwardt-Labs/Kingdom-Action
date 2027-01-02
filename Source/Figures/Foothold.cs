namespace Markwardt.MaximumMight;

/// <summary>Keeps one foot where it has come down while the body above it turns or moves on, and lets it step after the body when that has gone too far. All places are as seen by the body.</summary>
/// <param name="size">How high the hips are, in meters.</param>
internal sealed class Foothold(float size)
{
    private readonly float stepTime = 0.16f;
    private readonly float farthest = 0.16f * size;
    private readonly float farthestTurn = 0.5f;
    private Vector3 heelBefore;
    private Vector3 ballBefore;
    private Vector3 from;
    private float turnFrom;
    private float stepped = 1;
    private float still;

    /// <summary>How far the foot is from where the movement has it, and how much higher.</summary>
    public Vector3 Shift { get; private set; }

    /// <summary>How far it is turned to the left of how the movement has it, in radians.</summary>
    public float Turn { get; private set; }

    /// <summary>Whether it is in the air to step after the body.</summary>
    public bool IsStepping => stepped < 1;

    /// <summary>Lets time pass.</summary>
    /// <param name="heel">Where the movement has the heel.</param>
    /// <param name="ball">Where it has the ball of the foot.</param>
    /// <param name="isOnBall">Whether the ball is what stands rather than the heel.</param>
    /// <param name="isDown">Whether the movement has the foot on the ground.</param>
    /// <param name="passed">Where the ground under the body has gone since the last time, or null when it does not stand on any.</param>
    /// <param name="isAlone">Whether the other foot is in the air, so that this one has to wait if it can.</param>
    /// <param name="delta">The seconds.</param>
    public void Follow(Vector3 heel, Vector3 ball, bool isOnBall, bool isDown, Transform3D? passed, bool isAlone, float delta)
    {
        if (passed is null)
        {
            stepped = 1;
        }

        if (stepped < 1)
        {
            stepped = MathF.Min(1, stepped + (delta / stepTime));
            float left = 1 - Mathf.SmoothStep(0, 1, stepped);
            Shift = (from * left) + new Vector3(0, MathF.Sin(stepped * MathF.PI) * size * MathF.Min(0.07f, (from.Length() * 0.2f) + (MathF.Abs(turnFrom) * 0.06f)), 0);
            Turn = turnFrom * left;
        }
        else if (passed is { } ground && isDown)
        {
            Hold(heel, ball, isOnBall, ground);
            still = ground.Origin.Length() > 0.05f * delta || MathF.Abs(ground.Basis.GetEuler().Y) > 0.3f * delta ? 0 : still + delta;
            float much = MathF.Max(Shift.Length() / farthest, MathF.Abs(Turn) / farthestTurn);

            // What little is left when the body has come to rest is set right too, one foot after the other.
            if (much > (isAlone ? 2 : still > 0.25f ? 0.3f : 1))
            {
                (from, turnFrom, stepped) = (Shift, Turn, 0);
            }
        }
        else
        {
            Shift *= MathF.Exp(-16 * delta);
            Turn *= MathF.Exp(-16 * delta);
        }

        heelBefore = heel + Shift;
        ballBefore = heelBefore + (new Basis(Vector3.Up, Turn) * (ball - heel));
    }

    private void Hold(Vector3 heel, Vector3 ball, bool isOnBall, Transform3D ground)
    {
        Vector3 way = ball - heel;
        Vector3 wayBefore = ground.Basis * (ballBefore - heelBefore);
        Turn = Mathf.Wrap(MathF.Atan2(wayBefore.X, wayBefore.Z) - MathF.Atan2(way.X, way.Z), -MathF.PI, MathF.PI);
        Vector3 goal = isOnBall ? (ground * ballBefore) - (new Basis(Vector3.Up, Turn) * way) : ground * heelBefore;
        Shift = (goal - heel) with { Y = 0 };
    }
}
