namespace Markwardt.MaximumMight;

/// <summary>A great explosion: a ball of fire that grows, darkens and goes up as smoke, with embers that rain out of it.</summary>
internal sealed partial class Blast : Node3D, IFixture
{
    /// <summary>Lets it go off.</summary>
    /// <param name="world">The world.</param>
    /// <param name="place">Its heart.</param>
    /// <param name="size">How large it is, where one swallows a bridge.</param>
    public Blast(World world, Vector3 place, float size = 1)
    {
        this.world = world;
        Position = place;
        Color fire = new(1, 0.55f, 0.18f);
        Shader puff = ResourceLoader.Load<Shader>("res://Shaders/Puff.gdshader");
        Puff(puff, 80, 1.5f, 2.9f * size, 13 * size, 60, new Gradient { Colors = [new Color(6, 4.6f, 2.6f), new Color(4.4f, 1.9f, 0.5f), new Color(1.5f, 0.35f, 0.08f, 0.95f), new Color(0.16f, 0.1f, 0.09f, 0.6f), new Color(0.12f, 0.1f, 0.1f, 0)], Offsets = [0, 0.16f, 0.4f, 0.65f, 1] });
        Puff(puff, 60, 4.2f, 4.4f * size, 9 * size, 85, new Gradient { Colors = [new Color(1.2f, 0.5f, 0.2f, 0), new Color(0.24f, 0.19f, 0.18f, 0.75f), new Color(0.17f, 0.15f, 0.17f, 0.55f), new Color(0.15f, 0.14f, 0.17f, 0)], Offsets = [0, 0.14f, 0.5f, 1] });
        AddChild(new GpuParticles3D
        {
            Amount = 260,
            Lifetime = 2.6f,
            OneShot = true,
            Explosiveness = 0.96f,
            Emitting = true,
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
            DrawPass1 = world.Fires.Dot(0.2f * size, 6),
            VisibilityAabb = new Aabb(Vector3.One * -40, Vector3.One * 80),
            ProcessMaterial = new ParticleProcessMaterial
            {
                EmissionShape = ParticleProcessMaterial.EmissionShapeEnum.Sphere,
                EmissionSphereRadius = 1,
                Direction = Vector3.Up,
                Spread = 95,
                InitialVelocityMin = 5 * size,
                InitialVelocityMax = 24 * size,
                DampingMin = 2,
                DampingMax = 6,
                Gravity = new Vector3(0, -9, 0),
                ScaleMin = 0.4f,
                ScaleMax = 1.5f,
                Color = fire
            }
        });
        world.Effects.Flash(place + new Vector3(0, 2, 0), fire, 60, 1.8f, 46 * size);
        world.Effects.Flash(place + new Vector3(0, 6, 0), new Color(1, 0.8f, 0.5f), 34, 0.7f, 60 * size);
        world.Effects.Ring(place, 28 * size, fire with { A = 0.9f }, 0.7f);
    }

    private readonly World world;
    private float age;

    /// <inheritdoc />
    public void Advance(float step)
    {
        age += step;

        foreach (GpuParticles3D each in GetChildren().OfType<GpuParticles3D>())
        {
            each.SpeedScale = world.Pace;
        }

        if (age > 7)
        {
            world.Remove(this);
        }
    }

    private void Puff(Shader shader, int amount, float life, float width, float speed, float spread, Gradient tones)
    {
        Curve grow = new();
        grow.AddPoint(new Vector2(0, 0.25f));
        grow.AddPoint(new Vector2(0.25f, 0.8f));
        grow.AddPoint(new Vector2(1, 1.25f));
        AddChild(new GpuParticles3D
        {
            Amount = amount,
            Lifetime = life,
            OneShot = true,
            Explosiveness = 0.9f,
            Randomness = 0.4f,
            Emitting = true,
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
            VisibilityAabb = new Aabb(Vector3.One * -40, Vector3.One * 80),
            DrawPass1 = new QuadMesh { Size = Vector2.One * width, Material = new ShaderMaterial { Shader = shader } },
            ProcessMaterial = new ParticleProcessMaterial
            {
                EmissionShape = ParticleProcessMaterial.EmissionShapeEnum.Sphere,
                EmissionSphereRadius = 1.2f,
                Direction = Vector3.Up,
                Spread = spread,
                InitialVelocityMin = speed * 0.2f,
                InitialVelocityMax = speed,
                DampingMin = speed * 0.9f,
                DampingMax = speed * 1.4f,
                Gravity = new Vector3(0, 1.6f, 0),
                ScaleMin = 0.5f,
                ScaleMax = 1.2f,
                ScaleCurve = new CurveTexture { Curve = grow },
                ColorRamp = new GradientTexture1D { Gradient = tones, UseHdr = true }
            }
        });
    }
}
