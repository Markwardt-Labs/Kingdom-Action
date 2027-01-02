namespace Markwardt.MaximumMight;

/// <summary>The body of somebody: a model that moves, shows what it feels and wears its colors. It looks along its positive Z.</summary>
internal sealed partial class Figure : Node3D
{
    /// <summary>Puts a body together.</summary>
    /// <param name="member">Whose body it is.</param>
    /// <param name="body">The model.</param>
    /// <param name="reels">All movements it knows.</param>
    /// <param name="own">The names of those that were made for it alone.</param>
    /// <param name="paces">What has been found out about the paces of this model.</param>
    /// <param name="shaders">The materials of characters.</param>
    /// <param name="swing">Lets hair and cloth swing.</param>
    public Figure(CastMember member, Node3D body, IReadOnlyDictionary<string, ClipReel> reels, IReadOnlyList<string> own, Dictionary<(string Slow, string? Fast), float[]> paces, FigureShaders shaders, SwingRig swing)
    {
        Member = member;
        Own = own;
        this.shaders = shaders;
        Name = member.File;
        AddChild(body);
        Skeleton = body.FindChildren("*", nameof(Skeleton3D), true, false).OfType<Skeleton3D>().First();
        meshes = [.. body.FindChildren("*", nameof(MeshInstance3D), true, false).OfType<MeshInstance3D>()];
        body.FindChildren("*", nameof(AnimationPlayer), true, false).ToList().ForEach(player => player.Free());

        foreach (MeshInstance3D mesh in meshes)
        {
            for (int surface = 0; surface < mesh.Mesh.GetSurfaceCount(); surface++)
            {
                string part = mesh.Mesh.SurfaceGetMaterial(surface)?.ResourceName ?? "";

                if (!shaders.Knows(part))
                {
                    continue;
                }

                ShaderMaterial material = shaders.Of(member, part);
                mesh.SetSurfaceOverrideMaterial(surface, material);
                tinted.Add((material, part));

                // The shadows of locks on a face look like dirt. A beard is part of the face and one smooth mass.
                if (part == "Hair" && mesh.Name != "Face")
                {
                    mesh.CastShadow = GeometryInstance3D.ShadowCastingSetting.Off;
                }
            }

            mesh.CustomAabb = new Aabb(new Vector3(-1.6f, -0.6f, -1.6f), new Vector3(3.2f, 3.6f, 3.2f));
        }

        Motion = new Animator(Skeleton, reels, paces);
        Face = new Face(Skeleton, meshes.Where(mesh => mesh.Name != "Shoulders"));
        regard = new Regard(Skeleton, Motion, Face);
        joints = new(Skeleton, meshes.Find(mesh => mesh.Name == "Shoulders"));
        jiggle = new(Skeleton);
        rig = swing;

        // Hair and cloth swing by the same clock as the body, or they would whip about while the world is slow.
        Skeleton.ModifierCallbackModeProcess = Skeleton3D.ModifierCallbackModeProcessEnum.Manual;
        this.swing = swing.Hang(Skeleton, member);
        head = Skeleton.FindBone("Head");
        Height = head < 0 ? 1 : Skeleton.GetBoneGlobalRest(head).Origin.Y + (0.24f * Skeleton.GetBoneGlobalRest(head).Origin.Y / 1.6f);
        weapon = Skeleton.FindBone("WeaponR");

        if (weapon >= 0 && meshes.Find(mesh => mesh.Name == "Weapon") is { } held)
        {
            Grip = Held(held);
            WeaponLength = MathF.Max(0.3f, Reach(held));
        }
    }

    private readonly FigureShaders shaders;
    private readonly List<MeshInstance3D> meshes;
    private readonly List<(ShaderMaterial Material, string Part)> tinted = [];
    private readonly SwingRig rig;
    private readonly JointSkin joints;
    private readonly Regard regard;
    private readonly Jiggle jiggle;
    private readonly SpringBoneSimulator3D? swing;
    private readonly int head;
    private readonly int weapon;
    private readonly float shortest = 0.002f;
    private Color flash;
    private float flashLeft;
    private float flashLength = 1;
    private float vanished;
    private float thinned;
    private Vector3 blowing;
    private Vector3 wind;
    private float stirred;
    private float unshown = 1;

    /// <summary>Whose body it is.</summary>
    public CastMember Member { get; }

    /// <summary>The names of the movements that were made for this body alone.</summary>
    public IReadOnlyList<string> Own { get; }

    /// <summary>The skeleton.</summary>
    public Skeleton3D Skeleton { get; }

    /// <summary>What moves the body.</summary>
    public Animator Motion { get; }

    /// <summary>What moves the face.</summary>
    public Face Face { get; }

    /// <summary>The place in the world that head and eyes turn to, or null for nothing.</summary>
    public Vector3? Watched
    {
        get => regard.At;
        set => regard.At = value;
    }

    /// <summary>How tall the body is, in meters.</summary>
    public float Height { get; }

    /// <summary>How long what it holds is, from the hand to the tip.</summary>
    public float WeaponLength { get; } = 1;

    /// <summary>Where the hand was when what it holds was modelled into it. Y runs along the blade.</summary>
    public Transform3D Grip { get; } = Transform3D.Identity;

    /// <summary>How much of the body has burned away, from zero to one.</summary>
    public float Vanished
    {
        get => vanished;
        set
        {
            vanished = value;
            Visible = value < 1;
            meshes.ForEach(mesh => mesh.SetInstanceShaderParameter("vanish", value));
        }
    }

    /// <summary>How much of the body is left out because it stands right before the camera, from zero to one.</summary>
    public float Thinned
    {
        get => thinned;
        set
        {
            if (value != thinned)
            {
                thinned = value;
                meshes.ForEach(mesh => mesh.SetInstanceShaderParameter("thinned", value));
            }
        }
    }

    /// <summary>Where the middle of the head is in the world.</summary>
    public Vector3 HeadPlace => head < 0 ? GlobalPosition + (Vector3.Up * Height * 0.9f) : Skeleton.GlobalTransform * (Skeleton.GetBoneGlobalPose(head) * new Vector3(0, 0.09f * Height / 1.8f, 0.02f));

    /// <summary>Where the hand that holds the weapon is in the world, turned so that Y runs along the blade.</summary>
    public Transform3D WeaponPlace => weapon < 0 ? GlobalTransform : Skeleton.GlobalTransform * Skeleton.GetBoneGlobalPose(weapon);

    /// <summary>Gives the hero the colors the player has chosen.</summary>
    /// <param name="look">The colors.</param>
    public void Tint(HeroLook look)
    {
        foreach ((ShaderMaterial material, string part) in tinted)
        {
            shaders.Tint(material, part, look);
        }
    }

    /// <summary>Lights the whole body up for a moment.</summary>
    /// <param name="color">The color, whose alpha is how much of it there is at first.</param>
    /// <param name="seconds">How long it takes to go out.</param>
    public void Flash(Color color, float seconds)
    {
        flash = color;
        flashLeft = seconds;
        flashLength = seconds;
    }

    /// <summary>Sets the color the edges glow in while the body burns away.</summary>
    /// <param name="color">The color.</param>
    public void Ember(Color color)
        => meshes.ForEach(mesh => mesh.SetInstanceShaderParameter("ember", color));

    /// <summary>Shows or hides what is held.</summary>
    /// <param name="isArmed">Whether it is shown.</param>
    public void Arm(bool isArmed)
        => meshes.Where(mesh => mesh.Name.ToString().StartsWith("Weapon", StringComparison.Ordinal)).ToList().ForEach(mesh => mesh.Visible = isArmed);

    /// <summary>Finds a joint in the world.</summary>
    /// <param name="bone">The name of the bone.</param>
    /// <returns>Where it is and how it is turned.</returns>
    public Transform3D Joint(string bone)
        => Skeleton.FindBone(bone) is >= 0 and int place ? Skeleton.GlobalTransform * Skeleton.GetBoneGlobalPose(place) : GlobalTransform;

    /// <summary>Lets everything that swings or bounces come to rest, after the body has been put somewhere else.</summary>
    public void Settle()
    {
        swing?.Reset();
        jiggle.Reset();
    }

    /// <summary>Lets a wind blow through hair and cloth, for whoever runs without getting anywhere.</summary>
    /// <param name="wind">Which way, and how hard.</param>
    public void Blow(Vector3 wind)
    {
        this.wind = wind;
        Stir();
    }

    /// <summary>Lets time pass and shows the body as it is then.</summary>
    /// <param name="delta">The seconds.</param>
    public void Advance(float delta)
    {
        Motion.Advance(delta);
        unshown += delta;

        // Hair and cloth go on by as much with a tiny step as with a whole one, and would fly on while a blow holds the world still.
        if (unshown >= shortest)
        {
            float passed = unshown;
            unshown = 0;
            Refresh(passed);
        }
    }

    /// <summary>Shows the body as it is now.</summary>
    /// <param name="delta">The seconds since it was last shown.</param>
    public void Refresh(float delta)
    {
        regard.Lead(delta);
        Motion.Show();
        joints.Follow();
        regard.Follow();
        Face.Advance(delta);
        jiggle.Advance(delta);

        if (Member.HasFlowingHair || Member.HasFlowingSkirt)
        {
            stirred += delta;
            Stir();
        }

        Skeleton.Advance(delta);

        if (flashLeft > 0)
        {
            flashLeft = MathF.Max(0, flashLeft - delta);
            Color now = flash with { A = flash.A * flashLeft / flashLength };
            meshes.ForEach(mesh => mesh.SetInstanceShaderParameter("flash", now));
        }
    }

    // The skin remembers how the hand was held, while the skeleton may rest in another pose.
    private Transform3D Held(MeshInstance3D held)
    {
        for (int bind = 0; bind < (held.Skin?.GetBindCount() ?? 0); bind++)
        {
            string name = held.Skin!.GetBindName(bind).ToString();

            if (name == "WeaponR" || (name.Length == 0 && held.Skin.GetBindBone(bind) == weapon))
            {
                return held.Skin.GetBindPose(bind).AffineInverse();
            }
        }

        return Skeleton.GetBoneGlobalRest(weapon);
    }

    // How far the points of the weapon reach from the hand, along the blade.
    private float Reach(MeshInstance3D held)
    {
        Transform3D back = Grip.AffineInverse();
        return held.Mesh.GetFaces().Max(point => (back * point).Y);
    }

    private void Stir()
    {
        if (swing is null)
        {
            return;
        }

        Vector3 pull = Member.HasFlowingHair || Member.HasFlowingSkirt ? wind + rig.Breeze(IsInsideTree() ? GlobalBasis : Basis, stirred) : wind;

        if (pull.DistanceTo(blowing) > 0.02f)
        {
            blowing = pull;
            rig.Blow(swing, Member, pull);
        }
    }
}
