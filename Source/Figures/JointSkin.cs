namespace Markwardt.MaximumMight;

/// <summary>
/// Keeps the skin around the shoulders in shape, for a body so heavy there that it was made with help for it: bones that turn half as far as
/// the arms, and shapes that even out the chest where the arms are spread or raised.
/// </summary>
internal sealed class JointSkin
{
    /// <summary>Takes over the help that a body was made with.</summary>
    /// <param name="skeleton">The skeleton.</param>
    /// <param name="shoulders">The skin around the shoulders, with a shape for each arm that is spread or raised, or null for a body without them.</param>
    public JointSkin(Skeleton3D skeleton, MeshInstance3D? shoulders)
    {
        this.skeleton = skeleton;
        this.shoulders = shoulders;
        chest = skeleton.FindBone("UpperChest");
        halves = [.. Enumerable.Range(0, skeleton.GetBoneCount())
            .Where(bone => skeleton.GetBoneName(bone).StartsWith(prefix, StringComparison.Ordinal))
            .Select(bone => (bone, skeleton.FindBone(skeleton.GetBoneName(bone)[prefix.Length..]), skeleton.GetBoneRest(bone).Basis.GetRotationQuaternion()))];

        if (shoulders is not null)
        {
            arms = [.. new[] { "Left", "Right" }.Select(side => (skeleton.FindBone($"{side}UpperArm"), shoulders.FindBlendShapeByName($"{side}Spread"), shoulders.FindBlendShapeByName($"{side}Raised")))];
        }
    }

    private readonly string prefix = "Half_";
    private readonly Skeleton3D skeleton;
    private readonly MeshInstance3D? shoulders;
    private readonly int chest;
    private readonly List<(int Half, int Limb, Quaternion Start)> halves;
    private readonly List<(int Arm, int Spread, int Raised)> arms = [];

    /// <summary>Brings the skin into the shape that belongs to the pose of this moment.</summary>
    public void Follow()
    {
        foreach ((int half, int limb, Quaternion start) in halves)
        {
            skeleton.SetBonePoseRotation(half, start.Slerp(skeleton.GetBonePoseRotation(limb), 0.5f));
        }

        Vector2 drawn = Vector2.Zero;

        for (int side = 0; side < arms.Count; side++)
        {
            (int arm, int spread, int raised) = arms[side];
            // An arm points along the Y axis of its bone.
            Vector3 way = skeleton.GetBoneGlobalPose(chest).Basis.Inverse() * skeleton.GetBoneGlobalPose(arm).Basis.Y.Normalized();
            float up = Mathf.RadToDeg(MathF.Acos(Mathf.Clamp(-way.Y, -1, 1)));
            float above = Mathf.SmoothStep(95, 135, up);
            // One that reaches ahead presses the chest together instead of drawing it out.
            float aside = Mathf.Clamp((up - 45) / 40, 0, 1) * (1 - above) * Mathf.SmoothStep(0.85f, 0.35f, way.Z);
            shoulders!.SetBlendShapeValue(spread, aside);
            shoulders.SetBlendShapeValue(raised, above);
            drawn[side] = aside + above;
        }

        shoulders?.SetInstanceShaderParameter("drawn_out", drawn);
    }
}
