namespace Markwardt.MaximumMight;

/// <summary>Lights fires: flames, sparks, the light they throw and the sound they make.</summary>
/// <param name="sounds">Where the sounds go.</param>
internal sealed class Fires(ISounds sounds)
{
    private readonly Dictionary<Color, ShaderMaterial> flames = [];
    private readonly Dictionary<string, ParticleProcessMaterial> motions = [];
    private QuadMesh? flame;
    private QuadMesh? spark;

    /// <summary>How fast time passes for all of them.</summary>
    public float Pace { get; set; } = 1;

    /// <summary>Lights a fire.</summary>
    /// <param name="kind">What burns.</param>
    /// <param name="color">The color of the flame, or null for that of wood.</param>
    /// <returns>The fire, with its foot at its origin.</returns>
    public Fire Light(FireKind kind, Color? color = null)
        => new(this, kind, flame ??= new QuadMesh { Size = Vector2.One, CenterOffset = new Vector3(0, 0.46f, 0) }, Material(color ?? Colors.White), Sparks(kind, color), sounds);

    /// <summary>Makes a dot of light for particles.</summary>
    /// <param name="size">How large it is, in meters.</param>
    /// <param name="energy">How bright.</param>
    /// <param name="stretch">How many times longer than wide it is, along the way it flies.</param>
    /// <returns>The mesh.</returns>
    public QuadMesh Dot(float size, float energy = 3, float stretch = 1)
        => new()
        {
            Size = Vector2.One * size,
            Material = new ShaderMaterial { Shader = ResourceLoader.Load<Shader>("res://Shaders/Spark.gdshader") }.With("energy", energy).With("stretch", stretch)
        };

    private ShaderMaterial Material(Color color)
    {
        if (!flames.TryGetValue(color, out ShaderMaterial? material))
        {
            material = new ShaderMaterial { Shader = ResourceLoader.Load<Shader>("res://Shaders/Flame.gdshader") };

            if (color != Colors.White)
            {
                material.With("core", color.Lerp(Colors.White, 0.6f)).With("body", color).With("tail", color.Darkened(0.5f));
            }

            flames.Add(color, material);
        }

        return material;
    }

    private GpuParticles3D Sparks(FireKind kind, Color? color)
    {
        float size = kind switch { FireKind.Torch => 0.5f, FireKind.Colossus => 2.6f, _ => 1 };
        string key = $"{kind}{color}";

        if (!motions.TryGetValue(key, out ParticleProcessMaterial? motion))
        {
            Gradient fade = new() { Colors = [Colors.White, new Color(1, 1, 1, 0.9f), new Color(1, 1, 1, 0)], Offsets = [0, 0.6f, 1] };
            motion = new ParticleProcessMaterial
            {
                EmissionShape = ParticleProcessMaterial.EmissionShapeEnum.Sphere,
                EmissionSphereRadius = 0.2f * size,
                Direction = Vector3.Up,
                Spread = 22,
                InitialVelocityMin = 0.7f,
                InitialVelocityMax = 1.9f,
                Gravity = new Vector3(0, 0.5f, 0),
                TurbulenceEnabled = true,
                TurbulenceNoiseStrength = 1.1f,
                TurbulenceNoiseScale = 3,
                TurbulenceInfluenceMin = 0.04f,
                TurbulenceInfluenceMax = 0.14f,
                ScaleMin = 0.5f,
                ScaleMax = 1.4f,
                Color = color ?? new Color(1, 0.45f, 0.12f),
                ColorRamp = new GradientTexture1D { Gradient = fade }
            };
            motions.Add(key, motion);
        }

        return new GpuParticles3D
        {
            Amount = kind switch { FireKind.Torch => 6, FireKind.Brazier => 18, FireKind.Candle => 1, _ => 26 },
            Lifetime = 2.2f,
            Randomness = 0.6f,
            ProcessMaterial = motion,
            DrawPass1 = spark ??= Dot(0.035f, 4),
            VisibilityAabb = new Aabb(new Vector3(-2, -1, -2), new Vector3(4, 6, 4)),
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off
        };
    }
}
