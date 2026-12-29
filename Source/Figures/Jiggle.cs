namespace Markwardt.KingdomAction;

/// <summary>Lets the soft parts of a body bounce after it has moved, for a body that has bones for them.</summary>
internal sealed class Jiggle
{
    /// <summary>Takes over the bones of a skeleton that are there to bounce.</summary>
    /// <param name="skeleton">The skeleton.</param>
    public Jiggle(Skeleton3D skeleton)
    {
        this.skeleton = skeleton;
        parts = [.. Enumerable.Range(0, skeleton.GetBoneCount())
            .Where(bone => skeleton.GetBoneName(bone).StartsWith("Jiggle_", StringComparison.Ordinal))
            .Select(bone => (bone, skeleton.GetBoneName(bone).StartsWith("Jiggle_Bust", StringComparison.Ordinal) ? new Bounce(2.6f, 0.22f, 0.032f) : new Bounce(3.2f, 0.28f, 0.018f)))];
    }

    private readonly Skeleton3D skeleton;
    private readonly List<(int Bone, Bounce Bounce)> parts;

    /// <summary>Lets time pass, with the body in the pose of this moment.</summary>
    /// <param name="delta">The seconds.</param>
    public void Advance(float delta)
    {
        if (parts.Count == 0)
        {
            return;
        }

        Transform3D body = skeleton.IsInsideTree() ? skeleton.GlobalTransform : skeleton.Transform;

        foreach ((int bone, Bounce bounce) in parts)
        {
            Transform3D carrier = body * skeleton.GetBoneGlobalPose(skeleton.GetBoneParent(bone));
            Vector3 rest = skeleton.GetBoneRest(bone).Origin;
            Vector3 away = bounce.Follow(carrier * rest, delta);
            skeleton.SetBonePosePosition(bone, rest + (carrier.Basis.Inverse() * away));
        }
    }

    /// <summary>Puts everything to rest, after the body has been put somewhere else.</summary>
    public void Reset()
    {
        foreach ((int bone, Bounce bounce) in parts)
        {
            bounce.Reset();
            skeleton.SetBonePosePosition(bone, skeleton.GetBoneRest(bone).Origin);
        }
    }
}
