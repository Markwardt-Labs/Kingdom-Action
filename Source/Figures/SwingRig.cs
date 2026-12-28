namespace Markwardt.KingdomAction;

/// <summary>Lets hair and cloth of a body swing, and keeps them out of it.</summary>
internal sealed class SwingRig
{
    private readonly Dictionary<string, (string From, string To, float Radius, Func<CastMember, float> Girth)> limbs = new()
    {
        ["LeftThigh"] = ("LeftUpperLeg", "LeftLowerLeg", 0.092f, member => member.LegGirth),
        ["RightThigh"] = ("RightUpperLeg", "RightLowerLeg", 0.092f, member => member.LegGirth),
        ["LeftShin"] = ("LeftLowerLeg", "LeftFoot", 0.066f, member => member.LegGirth),
        ["RightShin"] = ("RightLowerLeg", "RightFoot", 0.066f, member => member.LegGirth),
        ["Waist"] = ("Hips", "Chest", 0.125f, member => member.TrunkGirth),
        ["Breast"] = ("Chest", "Neck", 0.13f, member => member.TrunkGirth),
        ["LeftArm"] = ("LeftUpperArm", "LeftLowerArm", 0.052f, _ => 1),
        ["RightArm"] = ("RightUpperArm", "RightLowerArm", 0.052f, _ => 1)
    };

    private readonly float hairWeight = 0.6f;
    private readonly float clothWeight = 2.2f;

    /// <summary>Lets a wind blow through everything that swings.</summary>
    /// <param name="swing">What swings it.</param>
    /// <param name="wind">Which way, and how hard.</param>
    public void Blow(SpringBoneSimulator3D swing, Vector3 wind)
    {
        for (int index = 0; index < swing.SettingCount; index++)
        {
            bool isHair = swing.GetRootBoneName(index).StartsWith("Hair_", StringComparison.Ordinal);
            Vector3 pull = (Vector3.Down * (isHair ? hairWeight : clothWeight)) + (wind * (isHair ? 0.55f : 0.08f));
            swing.SetGravity(index, pull.Length());
            swing.SetGravityDirection(index, pull.Normalized());
        }
    }

    /// <summary>Gives a skeleton its swinging chains.</summary>
    /// <param name="skeleton">The skeleton.</param>
    /// <param name="member">Whose it is.</param>
    /// <returns>What swings them, or null when it has none.</returns>
    public SpringBoneSimulator3D? Hang(Skeleton3D skeleton, CastMember member)
    {
        List<List<string>> chains = [.. Enumerable.Range(0, skeleton.GetBoneCount())
            .Select(skeleton.GetBoneName)
            .Where(name => name.StartsWith("Hair_", StringComparison.Ordinal) || name.StartsWith("Cloth_", StringComparison.Ordinal) || name.StartsWith("Tail_", StringComparison.Ordinal))
            .GroupBy(name => name[..name.LastIndexOf('_')])
            .Select(group => group.OrderBy(name => int.Parse(name[(name.LastIndexOf('_') + 1)..], CultureInfo.InvariantCulture)).ToList())
            .Where(chain => chain.Count > 0 && !chain[0].StartsWith("Tail_", StringComparison.Ordinal))];

        if (chains.Count == 0)
        {
            return null;
        }

        SpringBoneSimulator3D swing = new() { Name = "Swing", SettingCount = chains.Count };
        skeleton.AddChild(swing);
        float tall = skeleton.GetBoneGlobalRest(skeleton.FindBone("Head")).Origin.Y;

        for (int index = 0; index < chains.Count; index++)
        {
            bool isHair = chains[index][0].StartsWith("Hair_", StringComparison.Ordinal);
            swing.SetRootBoneName(index, chains[index][0]);
            swing.SetEndBoneName(index, chains[index][^1]);
            swing.SetExtendEndBone(index, true);
            swing.SetEndBoneLength(index, 0.06f);
            swing.SetEndBoneDirection(index, SkeletonModifier3D.BoneDirection.FromParent);
            swing.SetStiffness(index, isHair ? 2.6f : 0.9f);
            swing.SetDrag(index, isHair ? 0.55f : 0.42f);
            swing.SetGravity(index, isHair ? hairWeight : clothWeight);
            swing.SetRadius(index, isHair ? 0.022f : 0.02f);
            swing.SetEnableAllChildCollisions(index, true);
        }

        foreach ((string name, (string from, string to, float radius, Func<CastMember, float> girth)) in limbs)
        {
            Guard(skeleton, swing, name, from, to, radius * girth(member) * tall / 1.6f);
        }

        int head = skeleton.FindBone("Head");
        SpringBoneCollisionSphere3D skull = new() { Name = "Skull", BoneName = "Head", Radius = 0.1f * tall / 1.6f, PositionOffset = skeleton.GetBoneGlobalRest(head).Basis.Inverse() * new Vector3(0, 0.1f, 0.015f) };
        swing.AddChild(skull);
        return swing;
    }

    // A capsule from one joint to the next, carried by the first.
    private void Guard(Skeleton3D skeleton, SpringBoneSimulator3D swing, string name, string from, string to, float radius)
    {
        Transform3D start = skeleton.GetBoneGlobalRest(skeleton.FindBone(from));
        Vector3 way = start.Basis.Inverse() * (skeleton.GetBoneGlobalRest(skeleton.FindBone(to)).Origin - start.Origin);
        SpringBoneCollisionCapsule3D capsule = new()
        {
            Name = name,
            BoneName = from,
            Radius = radius,
            Height = way.Length() + (radius * 1.4f),
            PositionOffset = way * 0.5f,
            RotationOffset = new Quaternion(Vector3.Up, way.Normalized())
        };
        swing.AddChild(capsule);
    }
}
