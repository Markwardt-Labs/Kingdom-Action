namespace Markwardt.KingdomAction;

/// <summary>A great blade that swings across the way.</summary>
internal sealed partial class Blade : Node3D, IFixture, IPeril
{
    /// <summary>Hangs it up.</summary>
    /// <param name="world">The world.</param>
    /// <param name="mark">Where it hangs. It swings around the local Z.</param>
    /// <param name="shift">At which part of its swing it begins, from zero to one.</param>
    public Blade(World world, Transform3D mark, float shift)
    {
        this.world = world;
        Transform = mark;
        clock = shift * period;
        arm = new Node3D();
        AddChild(arm);

        if (world.Kit.Scenery.Make(world.Kit.Scenery.PathOf("Blade")) is { } model)
        {
            arm.AddChild(model);
            Clear(model);
        }

        lane = mark.Basis.Z.Normalized();
        across = mark.Basis.X.Normalized();
    }

    private readonly World world;
    private readonly Node3D arm;
    private readonly Vector3 lane;
    private readonly Vector3 across;
    private readonly float period = 2.9f;
    private readonly float swing = 1.12f;
    private float clock;
    private float rested;
    private float before;

    /// <summary>Whether it swings. Until then it hangs still.</summary>
    public bool IsOn { get; set; } = true;

    /// <summary>Whether it is safe to go past it at this moment, for somebody who needs some time to do so.</summary>
    /// <param name="seconds">How much time.</param>
    /// <returns>Whether it is.</returns>
    public bool IsClear(float seconds)
        => Enumerable.Range(0, 9).All(part => MathF.Abs(AngleAt(clock + (seconds * part / 8))) > 0.36f);

    /// <inheritdoc />
    public bool Threatens(Vector3 place)
        => MathF.Abs((place - GlobalPosition).Dot(lane)) < 1.3f && MathF.Abs((place - GlobalPosition).Dot(across)) < 5 && MathF.Abs(place.Y - GlobalPosition.Y) < 8;

    /// <inheritdoc />
    public void Advance(float step)
    {
        rested -= step;

        if (!IsOn)
        {
            return;
        }

        clock += step;
        float angle = AngleAt(clock);
        arm.Rotation = new Vector3(0, 0, angle);

        // It is heard as it comes through the middle.
        if (before * angle < 0)
        {
            world.Kit.Sounds.Play(Noise.BladeSwing, GlobalPosition + (Vector3.Down * 4.5f));
        }

        float way = MathF.Sign(angle - before);
        before = angle;

        foreach (Actor actor in world.Friends.Concat(world.Foes).Where(actor => actor.IsAlive))
        {
            Vector3 off = actor.Middle - GlobalPosition;

            if (MathF.Abs(off.Dot(lane)) > 0.3f + actor.Radius || off.Length() > 8)
            {
                continue;
            }

            // Seen from the hinge, the body and the blade must lie in the same direction.
            float turn = MathF.Atan2(off.Dot(across), -off.Y);

            if (MathF.Abs(turn - angle) < 0.3f + (actor.Radius / 5) && (rested <= 0 || actor is Foe))
            {
                Vector3 push = (across * way) + (lane * MathF.Sign(off.Dot(lane)) * 0.6f);
                HitResult result = actor.Suffer(new Hit(null, actor is Foe ? 100 : 25, push.Normalized(), 9, true));

                if (result != HitResult.Missed)
                {
                    rested = 0.8f;
                    world.Report(actor, result);
                    world.Show(result, actor.Middle, push.Normalized(), true);
                }
            }
        }
    }

    private float AngleAt(float time)
        => swing * MathF.Sin(time / period * MathF.Tau);

    // Its way leads through the place of the camera, where it must not fill the picture.
    private void Clear(Node3D model)
    {
        Shader near = ResourceLoader.Load<Shader>("res://Shaders/LevelNear.gdshader");

        foreach (MeshInstance3D mesh in model.FindChildren("*", nameof(MeshInstance3D), true, false).OfType<MeshInstance3D>())
        {
            for (int surface = 0; surface < mesh.Mesh.GetSurfaceCount(); surface++)
            {
                if (mesh.GetActiveMaterial(surface)?.Duplicate() is ShaderMaterial material)
                {
                    material.Shader = near;
                    mesh.SetSurfaceOverrideMaterial(surface, material.With("near_fade", 2.6f));
                }
            }
        }
    }
}
