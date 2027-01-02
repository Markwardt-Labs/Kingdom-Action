namespace Markwardt.MaximumMight;

/// <summary>Turns head and eyes to what somebody looks at: the eyes get there first, the head follows as far as a neck turns, and everybody takes a moment of their own to notice.</summary>
/// <param name="skeleton">The skeleton.</param>
/// <param name="motion">What moves the head.</param>
/// <param name="face">What moves the eyes.</param>
internal sealed class Regard(Skeleton3D skeleton, Animator motion, Face face)
{
    private readonly int head = skeleton.FindBone("Head");
    private readonly float haste = 3.6f + (Random.Shared.NextSingle() * 2);
    private readonly float reach = 1.9f;
    private Vector3? seen;
    private float late;
    private bool isNoticing;
    private bool isLed;
    private Vector2 turn;
    private Vector2 speed;
    private float share;

    /// <summary>The place in the world that is looked at, or null for nothing.</summary>
    public Vector3? At { get; set; }

    /// <summary>Tells the head where to turn, before the body is shown.</summary>
    /// <param name="delta">The seconds.</param>
    public void Lead(float delta)
    {
        Notice(delta);

        // Acts move the head as they need it, and nobody looks at what is behind him.
        Vector2? way = head >= 0 && seen is { } place && motion.Act is null ? Toward(place, Basis.Identity) : null;
        bool isTurning = way is { } there && MathF.Abs(there.X) < reach;

        if (isTurning)
        {
            Vector2 goal = way!.Value.Clamp(new Vector2(-0.95f, -0.5f), new Vector2(0.95f, 0.4f));

            if (share <= 0)
            {
                (turn, speed) = (goal, Vector2.Zero);
            }

            speed += (((goal - turn) * haste * haste) - (speed * 2 * haste)) * delta;
            turn += speed * delta;
        }

        share = Mathf.MoveToward(share, isTurning ? 1 : 0, delta * 2.2f);
        motion.Look = turn;
        motion.Heed = share * share * (3 - (2 * share));
    }

    /// <summary>Lets the eyes do the rest of the way, once the body is shown.</summary>
    public void Follow()
    {
        if (head >= 0 && seen is { } place)
        {
            isLed = true;
            Vector2 way = Toward(place, skeleton.GetBoneGlobalPose(head).Basis.Orthonormalized() * skeleton.GetBoneGlobalRest(head).Basis.Orthonormalized().Inverse());
            face.Gaze = way * (1 - Mathf.SmoothStep(0.9f, 1.3f, MathF.Abs(way.X)));
        }
        else if (isLed)
        {
            isLed = false;
            face.Gaze = Vector2.Zero;
        }
    }

    private void Notice(float delta)
    {
        bool isNew = At is { } next && seen is { } last ? next.DistanceTo(last) > 0.5f : At != seen;

        if (isNew && !isNoticing)
        {
            late = 0.05f + (Random.Shared.NextSingle() * 0.35f);
        }

        late -= delta;
        isNoticing = isNew && late > 0;
        seen = isNoticing ? seen : At;
    }

    // As turns to the left and downward, for a head that is turned like this.
    private Vector2 Toward(Vector3 place, Basis turned)
    {
        Vector3 way = turned.Inverse() * ((skeleton.GlobalTransform.AffineInverse() * place) - (skeleton.GetBoneGlobalPose(head) * new Vector3(0, 0.09f, 0)));
        return new Vector2(MathF.Atan2(way.X, way.Z), -MathF.Atan2(way.Y, new Vector2(way.X, way.Z).Length()));
    }
}
