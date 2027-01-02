namespace Markwardt.MaximumMight;

/// <summary>Everything that flies, glows and puffs for a moment.</summary>
internal sealed partial class Effects : Node3D
{
    /// <summary>Prepares the effects.</summary>
    /// <param name="fires">Makes glowing dots.</param>
    public Effects(Fires fires)
    {
        Name = "Effects";
        this.fires = fires;

        for (int index = 0; index < 5; index++)
        {
            OmniLight3D lamp = new() { Visible = false, OmniRange = 6, OmniAttenuation = 1.4f, LightVolumetricFogEnergy = 0.4f };
            AddChild(lamp);
            lamps.Add((lamp, 0, 1, 0));
        }
    }

    private readonly Fires fires;
    private readonly Dictionary<(Burst Kind, Color Color), List<GpuParticles3D>> pools = [];
    private readonly List<(OmniLight3D Lamp, float Left, float Length, float Energy)> lamps = [];
    private readonly List<(MeshInstance3D Ring, float Age, float Length)> rings = [];
    private readonly Dictionary<(Color Color, bool IsGround), ShaderMaterial> ringPaints = [];
    private readonly List<(MeshInstance3D Star, Figure Figure, float Age, float Length)> glints = [];
    private readonly QuadMesh starMesh = new() { Size = Vector2.One * 0.8f };
    private readonly QuadMesh ringMesh = new() { Size = Vector2.One, Orientation = PlaneMesh.OrientationEnum.Y };
    private readonly BoxMesh groundMesh = new() { Size = Vector3.One };
    private ShaderMaterial? starPaint;
    private int nextLamp;
    private float pace = 1;

    /// <summary>How fast time passes for what flies.</summary>
    public float Pace
    {
        get => pace;
        set
        {
            if (value != pace)
            {
                pace = value;
                pools.Values.SelectMany(pool => pool).ToList().ForEach(puff => puff.SpeedScale = value);
            }
        }
    }

    /// <summary>Lets something fly.</summary>
    /// <param name="kind">What.</param>
    /// <param name="place">Where.</param>
    /// <param name="way">Which way.</param>
    /// <param name="color">Its color, or null for the usual one.</param>
    /// <param name="size">How large it is.</param>
    public void Play(Burst kind, Vector3 place, Vector3 way, Color? color = null, float size = 1)
    {
        Color tone = color ?? Usual(kind);

        if (!pools.TryGetValue((kind, tone), out List<GpuParticles3D>? pool))
        {
            pool = [];
            pools.Add((kind, tone), pool);
        }

        GpuParticles3D? puff = pool.Count >= 14 ? pool[0] : pool.Find(each => !each.Emitting);

        if (puff is null)
        {
            puff = Make(kind, tone);
            AddChild(puff);
        }

        pool.Remove(puff);
        pool.Add(puff);
        puff.Position = place;
        Vector3 up = way.LengthSquared() > 0.001f ? way.Normalized() : Vector3.Up;
        puff.Basis = new Basis(new Quaternion(Vector3.Up, up)).Scaled(Vector3.One * size);

        // The emitter gives its own size only to how far things fly, not to the things themselves.
        ParticleProcessMaterial motion = (ParticleProcessMaterial)puff.ProcessMaterial;
        float grown = kind == Burst.Dust ? MathF.Max(1, size * 0.8f) : MathF.Max(1, MathF.Sqrt(size));
        motion.ScaleMin = 0.5f * grown;
        motion.ScaleMax = 1.3f * grown;
        puff.Restart();
    }

    /// <summary>Lets dust rise from the ground.</summary>
    /// <param name="place">Where.</param>
    /// <param name="size">How much.</param>
    public void Dust(Vector3 place, float size)
        => Play(Burst.Dust, place + new Vector3(0, 0.08f, 0), Vector3.Up, null, size);

    /// <summary>Lets a light flash up.</summary>
    /// <param name="place">Where.</param>
    /// <param name="color">Its color.</param>
    /// <param name="energy">How bright it is.</param>
    /// <param name="seconds">How long it takes to go out.</param>
    /// <param name="range">How far it reaches.</param>
    public void Flash(Vector3 place, Color color, float energy, float seconds, float range = 6)
    {
        nextLamp = (nextLamp + 1) % lamps.Count;
        OmniLight3D lamp = lamps[nextLamp].Lamp;
        lamp.Position = place;
        lamp.LightColor = color;
        lamp.OmniRange = range;
        lamp.LightEnergy = energy;
        lamp.Visible = true;
        lamps[nextLamp] = (lamp, seconds, seconds, energy);
    }

    /// <summary>Lets a ring run outward.</summary>
    /// <param name="place">Its middle.</param>
    /// <param name="size">How wide it gets.</param>
    /// <param name="color">Its color.</param>
    /// <param name="seconds">How long it runs.</param>
    /// <param name="slope">Which way the ground faces that it is painted on, or null for a ring that lies flat on water or hangs in the air.</param>
    public void Ring(Vector3 place, float size, Color color, float seconds = 0.45f, Vector3? slope = null)
    {
        bool isGround = slope is not null;

        if (!ringPaints.TryGetValue((color, isGround), out ShaderMaterial? paint))
        {
            paint = new ShaderMaterial { Shader = ResourceLoader.Load<Shader>($"res://Shaders/{(isGround ? "GroundRing" : "Ring")}.gdshader") }.With("color", color);
            ringPaints.Add((color, isGround), paint);
        }

        MeshInstance3D ring = new()
        {
            Mesh = isGround ? groundMesh : ringMesh,
            MaterialOverride = paint,
            Position = isGround ? place : place + new Vector3(0, 0.07f, 0),
            Basis = new Basis(new Quaternion(Vector3.Up, slope ?? Vector3.Up)).Scaled(Vector3.One * size),
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off
        };
        AddChild(ring);
        rings.Add((ring, 0, seconds));
    }

    /// <summary>Lets a star flash on a weapon, and go along with it.</summary>
    /// <param name="figure">Whoever holds the weapon.</param>
    /// <param name="seconds">How long it is seen.</param>
    public void Glint(Figure figure, float seconds)
    {
        starPaint ??= new ShaderMaterial { Shader = ResourceLoader.Load<Shader>("res://Shaders/Glint.gdshader") };
        MeshInstance3D star = new() { Mesh = starMesh, MaterialOverride = starPaint, Position = GlintPlace(figure), CastShadow = GeometryInstance3D.ShadowCastingSetting.Off, ExtraCullMargin = 4 };
        AddChild(star);
        glints.Add((star, figure, 0, seconds));
    }

    /// <summary>Lets time pass.</summary>
    /// <param name="step">The seconds.</param>
    public void Advance(float step)
    {
        for (int index = 0; index < lamps.Count; index++)
        {
            (OmniLight3D lamp, float left, float length, float energy) = lamps[index];

            if (left > 0)
            {
                left = MathF.Max(0, left - step);
                float share = left / length;
                lamp.LightEnergy = energy * share * share;
                lamp.Visible = left > 0;
                lamps[index] = (lamp, left, length, energy);
            }
        }

        for (int index = rings.Count - 1; index >= 0; index--)
        {
            (MeshInstance3D ring, float age, float length) = rings[index];
            age += step;
            ring.SetInstanceShaderParameter("at", MathF.Min(1, age / length));
            rings[index] = (ring, age, length);

            if (age >= length)
            {
                ring.QueueFree();
                rings.RemoveAt(index);
            }
        }

        for (int index = glints.Count - 1; index >= 0; index--)
        {
            (MeshInstance3D star, Figure figure, float age, float length) = glints[index];
            age += step;
            glints[index] = (star, figure, age, length);

            if (age >= length || !IsInstanceValid(figure))
            {
                star.QueueFree();
                glints.RemoveAt(index);
                continue;
            }

            star.Position = GlintPlace(figure);
            star.SetInstanceShaderParameter("strength", MathF.Sin(MathF.PI * MathF.Sqrt(age / length)));
        }
    }

    private Vector3 GlintPlace(Figure figure)
        => figure.WeaponPlace * new Vector3(0, figure.WeaponLength * 0.8f, 0);

    private Color Usual(Burst kind)
        => kind switch
        {
            Burst.Sparks => new Color(1, 0.62f, 0.25f),
            Burst.Flecks => new Color(0.95f, 0.3f, 0.16f),
            Burst.Dust => new Color(0.5f, 0.44f, 0.4f, 0.42f),
            Burst.Chips => new Color(0.34f, 0.31f, 0.33f),
            Burst.Drops => new Color(0.34f, 0.46f, 0.52f),
            _ => new Color(0.7f, 0.5f, 1)
        };

    private GpuParticles3D Make(Burst kind, Color color)
    {
        (int amount, float life, float speed, float spread, float gravity, float radius, float drag) = kind switch
        {
            Burst.Sparks => (22, 0.55f, 6.5f, 58, -13f, 0.05f, 2f),
            Burst.Flecks => (16, 0.6f, 5, 62, -14f, 0.12f, 1.5f),
            Burst.Dust => (9, 1.1f, 1.5f, 88, 0.35f, 0.28f, 2.6f),
            Burst.Chips => (12, 0.9f, 4.2f, 50, -15f, 0.2f, 0.4f),
            Burst.Drops => (26, 0.8f, 5, 34, -15f, 0.2f, 0.3f),
            _ => (30, 1.3f, 2.6f, 180, 0.8f, 0.3f, 1.6f)
        };
        Curve shrink = new();
        shrink.AddPoint(new Vector2(0, kind == Burst.Dust ? 0.35f : 1));
        shrink.AddPoint(new Vector2(1, kind == Burst.Dust ? 1 : 0));
        Gradient fade = new() { Colors = [Colors.White, new Color(1, 1, 1, 0.8f), new Color(1, 1, 1, 0)], Offsets = [0, 0.35f, 1] };
        ParticleProcessMaterial motion = new()
        {
            // Dust is pushed aside all around, and does not rise between the feet.
            EmissionShape = kind == Burst.Dust ? ParticleProcessMaterial.EmissionShapeEnum.Ring : ParticleProcessMaterial.EmissionShapeEnum.Sphere,
            EmissionSphereRadius = radius,
            EmissionRingAxis = Vector3.Up,
            EmissionRingRadius = radius * 2,
            EmissionRingInnerRadius = radius,
            EmissionRingHeight = 0.05f,
            RadialAccelMin = kind == Burst.Dust ? 3.4f : 0,
            RadialAccelMax = kind == Burst.Dust ? 5 : 0,
            Direction = Vector3.Up,
            Spread = spread,
            InitialVelocityMin = speed * 0.35f,
            InitialVelocityMax = speed,
            Gravity = new Vector3(0, gravity, 0),
            DampingMin = drag,
            DampingMax = drag * 1.6f,
            ScaleMin = 0.5f,
            ScaleMax = 1.3f,
            ScaleCurve = new CurveTexture { Curve = shrink },
            Color = color,
            ColorRamp = new GradientTexture1D { Gradient = fade },
            ParticleFlagAlignY = kind is Burst.Sparks or Burst.Flecks or Burst.Drops,
            AngleMin = -180,
            AngleMax = 180
        };
        Mesh mesh = kind switch
        {
            Burst.Sparks => fires.Dot(0.04f, 7, 6),
            Burst.Flecks => fires.Dot(0.065f, 3.2f, 2.6f),
            Burst.Motes => fires.Dot(0.09f, 5),
            Burst.Drops => fires.Dot(0.055f, 1.2f, 2),
            Burst.Chips => new BoxMesh { Size = Vector3.One * 0.075f, Material = new StandardMaterial3D { AlbedoColor = color, Roughness = 1 } },
            _ => new QuadMesh { Size = Vector2.One * 0.95f, Material = new ShaderMaterial { Shader = ResourceLoader.Load<Shader>("res://Shaders/Puff.gdshader") } }
        };
        return new GpuParticles3D
        {
            OneShot = true,
            Emitting = false,
            Amount = amount,
            Lifetime = life,
            Explosiveness = 0.94f,
            ProcessMaterial = motion,
            DrawPass1 = mesh,
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
            SpeedScale = pace,
            VisibilityAabb = new Aabb(new Vector3(-4, -4, -4), new Vector3(8, 8, 8))
        };
    }
}
