namespace Markwardt.MaximumMight;

/// <summary>What nine hundred years of gathered power do on their way into a man: light is drawn into the relic, a pillar of it falls on him, sparks climb around him, lightning strikes, and stones forget to lie on the ground.</summary>
internal sealed partial class RelicStorm : Node3D, IFixture
{
    /// <summary>Begins it, still without any strength.</summary>
    /// <param name="world">The world.</param>
    /// <param name="who">Whom it is about.</param>
    /// <param name="relic">What it comes from.</param>
    public RelicStorm(World world, Actor who, Node3D relic)
    {
        this.world = world;
        this.who = who;
        Source = relic;
        Name = "Storm";
        Position = who.GlobalPosition;

        // Drawn in from all around, faster and faster.
        inflow = Emit(420, 1.25f, 0.07f, 5, new ParticleProcessMaterial
        {
            EmissionShape = ParticleProcessMaterial.EmissionShapeEnum.SphereSurface,
            EmissionSphereRadius = 5,
            RadialAccelMin = -7.5f,
            RadialAccelMax = -5.5f,
            TangentialAccelMin = 1.5f,
            TangentialAccelMax = 4,
            Gravity = Vector3.Zero
        });
        halo = Emit(150, 0.9f, 0.08f, 6, new ParticleProcessMaterial
        {
            EmissionShape = ParticleProcessMaterial.EmissionShapeEnum.Ring,
            EmissionRingAxis = new Vector3(0.25f, 1, 0.1f).Normalized(),
            EmissionRingRadius = 0.75f,
            EmissionRingInnerRadius = 0.5f,
            EmissionRingHeight = 0.12f,
            TangentialAccelMin = 9,
            TangentialAccelMax = 14,
            RadialAccelMin = -9,
            RadialAccelMax = -5,
            Gravity = Vector3.Zero
        });
        climb = Emit(520, 1.2f, 0.05f, 6, new ParticleProcessMaterial
        {
            EmissionShape = ParticleProcessMaterial.EmissionShapeEnum.Ring,
            EmissionRingAxis = Vector3.Up,
            EmissionRingRadius = 1.7f,
            EmissionRingInnerRadius = 0.8f,
            EmissionRingHeight = 0.1f,
            Direction = Vector3.Up,
            Spread = 6,
            InitialVelocityMin = 1.4f,
            InitialVelocityMax = 4.6f,
            TangentialAccelMin = 3,
            TangentialAccelMax = 6,
            RadialAccelMin = -3.4f,
            RadialAccelMax = -1.6f,
            Gravity = new Vector3(0, 1.4f, 0)
        });
        drift = Emit(320, 4, 0.036f, 5, new ParticleProcessMaterial
        {
            EmissionShape = ParticleProcessMaterial.EmissionShapeEnum.Ring,
            EmissionRingAxis = Vector3.Up,
            EmissionRingRadius = 10,
            EmissionRingInnerRadius = 1.5f,
            EmissionRingHeight = 0.6f,
            Direction = Vector3.Up,
            Spread = 25,
            InitialVelocityMin = 0.5f,
            InitialVelocityMax = 1.9f,
            Gravity = new Vector3(0, 0.25f, 0),
            TurbulenceEnabled = true,
            TurbulenceNoiseStrength = 1.4f,
            TurbulenceNoiseScale = 2,
            TurbulenceInfluenceMin = 0.05f,
            TurbulenceInfluenceMax = 0.16f
        });
        shell = Emit(800, 1.5f, 0.07f, 7, new ParticleProcessMaterial
        {
            EmissionShape = ParticleProcessMaterial.EmissionShapeEnum.Sphere,
            EmissionSphereRadius = 0.4f,
            Direction = Vector3.Up,
            Spread = 180,
            InitialVelocityMin = 5,
            InitialVelocityMax = 17,
            DampingMin = 6,
            DampingMax = 11,
            Gravity = new Vector3(0, 0.8f, 0)
        });
        shell.OneShot = true;
        shell.Explosiveness = 0.97f;
        shell.Emitting = false;
        shell.AmountRatio = 1;
        pillar = Pillar(0.85f, 1.5f);
        core = Pillar(0.26f, 3);
        veil = Pillar(1.6f, 0.9f);
        bolts = new MeshInstance3D
        {
            Mesh = lines,
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
            MaterialOverride = new StandardMaterial3D { ShadingMode = BaseMaterial3D.ShadingModeEnum.Unshaded, BlendMode = BaseMaterial3D.BlendModeEnum.Add, CullMode = BaseMaterial3D.CullModeEnum.Disabled, AlbedoColor = new Color(2.6f, 2, 4), DisableReceiveShadows = true }
        };
        AddChild(bolts);

        for (int index = 0; index < 34; index++)
        {
            float turn = index * 2.4f;
            float far = 1.3f + (world.Dice.NextSingle() * 4.6f);
            float size = 0.05f + (world.Dice.NextSingle() * 0.13f);
            MeshInstance3D stone = new() { Mesh = world.Stones[index % world.Stones.Count], Scale = Vector3.One * size, Visible = false };
            AddChild(stone);
            stones.Add((stone, turn, far, 0.5f + (world.Dice.NextSingle() * 3), Vector3.Zero));
        }
    }

    private readonly World world;
    private readonly Actor who;
    private readonly Color violet = new(0.68f, 0.42f, 1);
    private readonly GpuParticles3D inflow;
    private readonly GpuParticles3D halo;
    private readonly GpuParticles3D climb;
    private readonly GpuParticles3D drift;
    private readonly GpuParticles3D shell;
    private readonly MeshInstance3D pillar;
    private readonly MeshInstance3D core;
    private readonly MeshInstance3D veil;
    private readonly MeshInstance3D bolts;
    private readonly ImmediateMesh lines = new();
    private readonly List<(MeshInstance3D Stone, float Turn, float Far, float Height, Vector3 Speed)> stones = [];
    private Vector3 above = new(0, 2.6f, 0);
    private float strength;
    private float lift;
    private float clock;
    private float boltIn;
    private float boltsFor;
    private bool hasBurst;

    /// <summary>How strong it is to become, from zero to one.</summary>
    public float Goal { get; set; }

    /// <summary>What it comes from, or null when that is empty.</summary>
    public Node3D? Source { get; set; }

    // The middle of the body, also while it floats above the ground.
    private Vector3 Heart => who.Middle + who.Figure.Position;

    /// <summary>Lets it all break out at once.</summary>
    /// <param name="force">How hard, where one is a lot.</param>
    /// <param name="isLast">Whether the stones are thrown away with it, and nothing is held up any longer.</param>
    public void Burst(float force, bool isLast = false)
    {
        shell.Position = Heart - Position;
        shell.Scale = Vector3.One * (0.6f + (force * 0.5f));
        shell.Restart();
        boltsFor = 0.5f + (force * 0.4f);

        if (isLast)
        {
            hasBurst = true;

            for (int index = 0; index < stones.Count; index++)
            {
                (MeshInstance3D stone, float turn, float far, float height, _) = stones[index];
                Vector3 way = (stone.Position with { Y = 0 }).Normalized();
                stones[index] = (stone, turn, far, height, (way * (7 + (world.Dice.NextSingle() * 9))) + new Vector3(0, 2 + (world.Dice.NextSingle() * 4), 0));
            }
        }
    }

    /// <inheritdoc />
    public void Advance(float step)
    {
        clock += step;
        strength = Mathf.MoveToward(strength, Goal, step * 0.7f);
        lift = Mathf.MoveToward(lift, Goal > 0.3f && !hasBurst ? 1 : 0, step * 0.45f);

        if (Source is { } source)
        {
            above = source.GlobalPosition - Position;
        }

        inflow.Position = halo.Position = above;

        // The light falls on the relic, and only a breath of it goes on down to him, or he could not be seen for it.
        pillar.Position = new Vector3(0, above.Y + 7.6f, 0);
        core.Position = new Vector3(0, above.Y + 8.2f, 0);
        veil.Position = new Vector3(0, 8.4f, 0);

        foreach (GpuParticles3D each in new[] { inflow, halo, climb, drift })
        {
            each.Emitting = strength > 0.02f;
            each.AmountRatio = Math.Clamp(strength, 0.02f, 1);
        }

        Stretch(pillar, strength * strength * 0.85f);
        Stretch(core, MathF.Max(0, strength - 0.35f) * 1.4f);
        Stretch(veil, strength * 0.16f);
        Heave(step);
        Strike(step);
    }

    private void Stretch(MeshInstance3D light, float power)
    {
        light.Visible = power > 0.01f;
        float breath = 1 + (0.09f * MathF.Sin(clock * 9)) + (0.05f * MathF.Sin(clock * 23));
        light.Scale = new Vector3(breath, 1, breath);
        light.SetInstanceShaderParameter("strength", power);
    }

    private void Heave(float step)
    {
        for (int index = 0; index < stones.Count; index++)
        {
            (MeshInstance3D stone, float turn, float far, float height, Vector3 speed) = stones[index];

            // Right before the lens one of them would hide everything.
            stone.Visible = (lift > 0.01f || hasBurst) && stone.GlobalPosition.DistanceTo(world.Camera.GlobalPosition) > 3;

            if (hasBurst)
            {
                if (stone.Position.Y > 0.05f || speed.Y > 0)
                {
                    speed += Vector3.Down * 15 * step;
                    stone.Position += speed * step;
                    stone.Rotation += new Vector3(5, 3, 4) * step;
                }
            }
            else
            {
                turn += step * (0.25f + (strength * 0.9f));
                float rise = lift * lift * (3 - (2 * lift));
                stone.Position = new Vector3(MathF.Sin(turn) * far, (rise * height) + (0.12f * rise * MathF.Sin((clock * 1.9f) + (index * 1.7f))) + 0.03f, MathF.Cos(turn) * far);
                stone.Rotation = new Vector3(clock * 0.7f, clock * 0.4f, index) * rise;
            }

            stones[index] = (stone, turn, far, height, speed);
        }
    }

    // Lightning out of the relic, into him and into the ground around him. Each bolt is drawn anew many times in a second.
    private void Strike(float step)
    {
        boltIn -= step;
        boltsFor -= step;

        if (boltIn > 0)
        {
            return;
        }

        boltIn = 0.045f;
        lines.ClearSurfaces();
        int count = boltsFor > 0 ? 9 : world.Dice.NextSingle() < (strength - 0.3f) * 1.2f ? 1 + world.Dice.Next(3) : 0;

        if (count == 0)
        {
            return;
        }

        Vector3 eye = world.Camera.GlobalPosition - Position;
        lines.SurfaceBegin(Mesh.PrimitiveType.Triangles);

        for (int index = 0; index < count; index++)
        {
            float turn = world.Dice.NextSingle() * MathF.Tau;
            float far = 0.4f + (world.Dice.NextSingle() * (boltsFor > 0 ? 6.5f : 3));
            Vector3 goal = index % 3 == 0 ? Heart - Position : new Vector3(MathF.Sin(turn) * far, 0.03f, MathF.Cos(turn) * far);
            Fork(above, goal, eye, 0.017f, 11);
        }

        lines.SurfaceEnd();
    }

    private void Fork(Vector3 from, Vector3 to, Vector3 eye, float width, int parts)
    {
        Vector3 last = from;
        float wild = from.DistanceTo(to) * 0.11f;

        for (int part = 1; part <= parts; part++)
        {
            float share = part / (float)parts;
            Vector3 next = from.Lerp(to, share);

            if (part < parts)
            {
                next += new Vector3(world.Dice.NextSingle() - 0.5f, world.Dice.NextSingle() - 0.5f, world.Dice.NextSingle() - 0.5f) * 2 * wild;
            }

            Vector3 side = (next - last).Cross(eye - last).Normalized() * width * (1.15f - (share * 0.7f));

            foreach (Vector3 corner in new[] { last - side, last + side, next + side, last - side, next + side, next - side })
            {
                lines.SurfaceAddVertex(corner);
            }

            if (part == parts / 2 && parts > 4)
            {
                Fork(next, next + ((to - from) * 0.3f) + (new Vector3(world.Dice.NextSingle() - 0.5f, world.Dice.NextSingle() - 0.5f, world.Dice.NextSingle() - 0.5f) * wild * 6), eye, width * 0.6f, 4);
            }

            last = next;
        }
    }

    private MeshInstance3D Pillar(float radius, float speed)
    {
        MeshInstance3D light = new()
        {
            Mesh = new CylinderMesh { TopRadius = radius * 1.5f, BottomRadius = radius, Height = 17, RadialSegments = 32, Rings = 4, CapTop = false, CapBottom = false },
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
            MaterialOverride = new ShaderMaterial { Shader = ResourceLoader.Load<Shader>("res://Shaders/Beam.gdshader") }.With("color", violet).With("speed", speed)
        };
        AddChild(light);
        return light;
    }

    private GpuParticles3D Emit(int amount, float life, float size, float energy, ParticleProcessMaterial motion)
    {
        Curve shrink = new();
        shrink.AddPoint(new Vector2(0, 0.2f));
        shrink.AddPoint(new Vector2(0.25f, 1));
        shrink.AddPoint(new Vector2(1, 0));
        motion.ScaleMin = 0.35f;
        motion.ScaleMax = 1.4f;
        motion.ScaleCurve = new CurveTexture { Curve = shrink };
        motion.Color = Colors.White;

        // Mostly violet, with some that burn white and a few of gold.
        motion.ColorInitialRamp = new GradientTexture1D { Gradient = new Gradient { Colors = [violet, new Color(0.5f, 0.55f, 1), new Color(0.95f, 0.88f, 1), new Color(1, 0.75f, 0.4f)], Offsets = [0, 0.45f, 0.8f, 1] } };
        GpuParticles3D particles = new()
        {
            Amount = amount,
            AmountRatio = 0.02f,
            Lifetime = life,
            Emitting = false,
            ProcessMaterial = motion,
            DrawPass1 = world.Fires.Dot(size, energy),
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
            VisibilityAabb = new Aabb(new Vector3(-20, -6, -20), new Vector3(40, 24, 40))
        };
        AddChild(particles);
        return particles;
    }
}
