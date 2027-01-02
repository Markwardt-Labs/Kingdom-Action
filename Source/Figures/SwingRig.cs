namespace Markwardt.MaximumMight;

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
        ["LeftArm"] = ("LeftUpperArm", "LeftLowerArm", 0.052f, member => member.ArmGirth),
        ["RightArm"] = ("RightUpperArm", "RightLowerArm", 0.052f, member => member.ArmGirth)
    };

    private readonly string[] avoided = ["Waist", "Breast", "LeftArm", "RightArm"];
    private readonly float hairRadius = 0.022f;
    private readonly float bustDepth = 0.032f;
    private readonly float bustLeast = 0.042f;
    private readonly float bustRadius = 0.062f;
    private readonly float seatLeast = 0.065f;
    private readonly float seatRadius = 0.085f;
    private readonly float clothRadius = 0.02f;
    private readonly float hairWeight = 0.6f;
    private readonly float clothWeight = 2.2f;
    private readonly float silkWeight = 1.4f;
    private readonly float silkGust = 0.5f;

    /// <summary>Lets a wind blow through everything that swings.</summary>
    /// <param name="swing">What swings it.</param>
    /// <param name="member">Whose it is.</param>
    /// <param name="wind">Which way, and how hard.</param>
    public void Blow(SpringBoneSimulator3D swing, CastMember member, Vector3 wind)
    {
        for (int index = 0; index < swing.SettingCount; index++)
        {
            string root = swing.GetRootBoneName(index);
            bool isHair = root.StartsWith("Hair_", StringComparison.Ordinal);
            bool isSilk = IsSilk(member, root);
            // A cloak streams out behind who runs, or their legs would kick through it.
            // A headwind as hard as a run would fling a light panel back between the legs and out of sight.
            Vector3 gust = isSilk ? wind.LimitLength(silkGust) : wind;
            Vector3 pull = (Vector3.Down * (isHair ? hairWeight : isSilk ? silkWeight : clothWeight)) + (gust * (isHair ? 0.55f : isSilk ? 0.8f : root.StartsWith("Cloth_Cloak", StringComparison.Ordinal) ? 0.35f : 0.08f));
            swing.SetGravity(index, pull.Length());
            swing.SetGravityDirection(index, pull.Normalized());
        }
    }

    /// <summary>The slow gusts that keep flowing hair in motion while its owner stands still.</summary>
    /// <param name="body">How the one whose hair it is stands in the world.</param>
    /// <param name="seconds">How long they have been there.</param>
    /// <returns>A wind toward their left and back that rises and falls.</returns>
    public Vector3 Breeze(Basis body, float seconds)
    {
        float side = 0.18f + (0.14f * MathF.Sin(seconds * 1.7f)) + (0.07f * MathF.Sin(seconds * 3.1f));
        float back = 0.12f + (0.08f * MathF.Sin(seconds * 1.1f));
        return (body.X.Normalized() * side) - (body.Z.Normalized() * back);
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
            bool isSilk = IsSilk(member, chains[index][0]);
            swing.SetRootBoneName(index, chains[index][0]);
            swing.SetEndBoneName(index, chains[index][^1]);
            swing.SetExtendEndBone(index, true);
            swing.SetEndBoneLength(index, 0.06f);
            swing.SetEndBoneDirection(index, SkeletonModifier3D.BoneDirection.FromParent);
            swing.SetStiffness(index, isHair ? (member.HasFlowingHair ? 1.3f : 2.6f) : isSilk ? 0.5f : 0.9f);
            swing.SetDrag(index, isHair ? (member.HasFlowingHair ? 0.42f : 0.55f) : isSilk ? 0.28f : 0.42f);
            swing.SetGravity(index, isHair ? hairWeight : isSilk ? silkWeight : clothWeight);
            swing.SetRadius(index, isHair ? hairRadius : clothRadius);
            swing.SetEnableAllChildCollisions(index, true);
        }

        foreach ((string name, (string from, string to, float radius, Func<CastMember, float> girth)) in limbs)
        {
            Guard(skeleton, swing, name, from, to, radius * girth(member) * tall / 1.6f);
        }

        Rest(skeleton, swing, chains, tall);
        Cover(skeleton, swing, chains);
        int head = skeleton.FindBone("Head");
        SpringBoneCollisionSphere3D skull = new() { Name = "Skull", BoneName = "Head", Radius = 0.1f * tall / 1.6f, PositionOffset = skeleton.GetBoneGlobalRest(head).Basis.Inverse() * new Vector3(0, 0.1f, 0.015f) };
        swing.AddChild(skull);
        // Without a bone it stays below the feet, so that whatever hangs from a fallen body lies on the ground.
        swing.AddChild(new SpringBoneCollisionPlane3D() { Name = "Floor" });
        return swing;
    }

    // The trunk is round to whatever swings around it, and much deeper than a slim back is, and arms that hang beside it lift the hair off. Hair that lies there has the back it was laid on instead: three slimmer capsules side by side at the waist and a plane behind the chest, all of which it just touches at rest. Hair flung past the middle of something round and thin would come out in front of the neck.
    private void Rest(Skeleton3D skeleton, SpringBoneSimulator3D swing, List<List<string>> chains, float tall)
    {
        List<(int Index, List<Vector3> Joints)> lying = [.. chains
            .Select((chain, index) => (Index: index, IsHair: chain[0].StartsWith("Hair_", StringComparison.Ordinal), Joints: chain.Skip(1).Select(name => skeleton.GetBoneGlobalRest(skeleton.FindBone(name)).Origin).ToList()))
            .Where(chain => chain.IsHair && chain.Joints.Count > 0 && chain.Joints.Average(joint => joint.Z) < skeleton.GetBoneGlobalRest(skeleton.FindBone("Chest")).Origin.Z)
            .Select(chain => (chain.Index, chain.Joints))];

        if (lying.Count == 0)
        {
            return;
        }

        foreach ((int index, _) in lying)
        {
            swing.SetExcludeCollisionCount(index, avoided.Length);

            for (int part = 0; part < avoided.Length; part++)
            {
                swing.SetExcludeCollisionPath(index, part, avoided[part]);
            }
        }

        Vector3[] joints = [.. lying.SelectMany(chain => chain.Joints)];
        Transform3D chest = skeleton.GetBoneGlobalRest(skeleton.FindBone("Chest"));
        Vector3 start = skeleton.GetBoneGlobalRest(skeleton.FindBone("Hips")).Origin;

        foreach (int side in new[] { -1, 0, 1 })
        {
            Vector3 aside = Vector3.Right * (side * 0.034f * tall);
            float near = joints.Min(joint => joint.DistanceTo(Geometry3D.GetClosestPointToSegment(joint, start + aside, chest.Origin + aside)));
            Guard(skeleton, swing, $"Waist{side + 1}", "Hips", "Chest", Math.Clamp(near - hairRadius - 0.003f, 0.02f, 0.06f * tall), aside);
        }

        Vector3 back = chest.Origin with { Z = joints.Max(joint => joint.Z) + hairRadius + 0.003f };
        Quaternion behind = chest.Basis.GetRotationQuaternion().Inverse() * new Quaternion(Vector3.Up, Vector3.Forward);
        swing.AddChild(new SpringBoneCollisionPlane3D() { Name = "Back", BoneName = "Chest", PositionOffset = chest.Basis.Inverse() * (back - chest.Origin), RotationOffset = behind });

        foreach (int index in Enumerable.Range(0, chains.Count).Except(lying.Select(chain => chain.Index)))
        {
            swing.SetExcludeCollisionCount(index, 1);
            swing.SetExcludeCollisionPath(index, 0, "Back");
        }
    }

    // No capsule reaches out as far as a bust, over which hair falls in front, or a seat, over which panels hang behind. A ball in each side, which bounces with it, keeps them out.
    private void Cover(Skeleton3D skeleton, SpringBoneSimulator3D swing, List<List<string>> chains)
    {
        foreach ((string part, string hanging, float depth, float least, float most, float thick) in new[] { ("Bust", "Hair_", bustDepth, bustLeast, bustRadius, hairRadius), ("Seat", "Cloth_", 0f, seatLeast, seatRadius, clothRadius) })
        {
            List<Vector3> joints = [.. chains
                .Where(chain => chain[0].StartsWith(hanging, StringComparison.Ordinal))
                .SelectMany(chain => chain.Skip(1))
                .Select(name => skeleton.GetBoneGlobalRest(skeleton.FindBone(name)).Origin)];

            foreach (string side in new[] { "Left", "Right" })
            {
                int swell = skeleton.FindBone($"Jiggle_{part}{side}");

                if (swell < 0 || joints.Count == 0)
                {
                    continue;
                }

                Transform3D rest = skeleton.GetBoneGlobalRest(swell);
                Vector3 middle = rest.Origin + new Vector3(0, 0, depth);
                float radius = Math.Clamp(joints.Min(joint => joint.DistanceTo(middle)) - thick - 0.003f, least, most);
                swing.AddChild(new SpringBoneCollisionSphere3D() { Name = $"{part}{side}", BoneName = skeleton.GetBoneName(swell), Radius = radius, PositionOffset = rest.Basis.Inverse() * (middle - rest.Origin) });
            }
        }
    }

    // The banner and other cloth keep their weight; only the panels that hang from the belt are light.
    private bool IsSilk(CastMember member, string root)
        => member.HasFlowingSkirt && (root.StartsWith("Cloth_Front", StringComparison.Ordinal) || root.StartsWith("Cloth_Back", StringComparison.Ordinal));

    // A capsule from one joint to the next, carried by the first, or beside them.
    private void Guard(Skeleton3D skeleton, SpringBoneSimulator3D swing, string name, string from, string to, float radius, Vector3 aside = default)
    {
        Transform3D start = skeleton.GetBoneGlobalRest(skeleton.FindBone(from));
        Vector3 way = start.Basis.Inverse() * (skeleton.GetBoneGlobalRest(skeleton.FindBone(to)).Origin - start.Origin);
        SpringBoneCollisionCapsule3D capsule = new()
        {
            Name = name,
            BoneName = from,
            Radius = radius,
            Height = way.Length() + (radius * 1.4f),
            PositionOffset = (way * 0.5f) + (start.Basis.Inverse() * aside),
            RotationOffset = new Quaternion(Vector3.Up, way.Normalized())
        };
        swing.AddChild(capsule);
    }
}
