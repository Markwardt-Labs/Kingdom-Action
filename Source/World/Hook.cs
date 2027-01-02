namespace Markwardt.MaximumMight;

/// <summary>A hook that has been thrown.</summary>
internal sealed partial class Hook : Node3D
{
    /// <summary>Throws it.</summary>
    /// <param name="world">The world.</param>
    /// <param name="from">Who has thrown it.</param>
    /// <param name="start">Where it starts.</param>
    /// <param name="way">Which way and how fast it flies.</param>
    /// <param name="harm">How much health it costs whoever it hits.</param>
    public Hook(World world, Actor from, Vector3 start, Vector3 way, float harm)
    {
        this.world = world;
        this.from = from;
        this.way = way;
        this.harm = harm;
        Position = start;
        StandardMaterial3D iron = new() { AlbedoColor = new Color(0.32f, 0.26f, 0.24f), Metallic = 0.8f, Roughness = 0.45f, EmissionEnabled = true, Emission = new Color(1, 0.4f, 0.15f), EmissionEnergyMultiplier = 0.12f };
        TorusMesh bow = new() { InnerRadius = 0.1f, OuterRadius = 0.15f, Rings = 18, RingSegments = 8, Material = iron };
        spinner = new Node3D();
        AddChild(spinner);
        spinner.AddChild(new MeshInstance3D { Mesh = bow });
        spinner.AddChild(new MeshInstance3D { Mesh = new CylinderMesh { TopRadius = 0.022f, BottomRadius = 0.022f, Height = 0.3f, Material = iron }, Position = new Vector3(0, 0, -0.24f), RotationDegrees = new Vector3(90, 0, 0) });
        spinner.AddChild(new MeshInstance3D { Mesh = new CylinderMesh { TopRadius = 0, BottomRadius = 0.05f, Height = 0.2f, Material = iron }, Position = new Vector3(0.12f, 0, 0.1f), RotationDegrees = new Vector3(60, 0, 40) });

        // What it draws behind it in the air, or nobody would see it coming out of the dark.
        streak = new MeshInstance3D { Mesh = world.Fires.Dot(0.34f, 0.55f, 4), CastShadow = GeometryInstance3D.ShadowCastingSetting.Off, ExtraCullMargin = 1 };
        ((ShaderMaterial)((QuadMesh)streak.Mesh).Material).With("color", new Color(1, 0.62f, 0.36f));
        AddChild(streak);
        Trail();
    }

    private readonly World world;
    private readonly Actor from;
    private readonly float harm;
    private readonly Node3D spinner;
    private readonly MeshInstance3D streak;
    private Vector3 way;
    private float age;

    /// <summary>Whether it has hit something or fallen.</summary>
    public bool IsSpent { get; private set; }

    /// <summary>Lets time pass.</summary>
    /// <param name="step">The seconds.</param>
    public void Advance(float step)
    {
        age += step;
        Vector3 next = Position + (way * step);
        way.Y -= 5 * step;

        foreach (Actor friend in world.Friends.Where(friend => friend.IsAlive))
        {
            Vector3 off = next - friend.Middle;

            if (new Vector2(off.X, off.Z).Length() < friend.Radius + 0.25f && MathF.Abs(off.Y) < friend.Figure.Height * 0.55f)
            {
                HitResult result = friend.Suffer(new Hit(from, harm, (way with { Y = 0 }).Normalized(), 3));

                if (result == HitResult.Missed)
                {
                    continue;
                }

                world.Report(friend, result);
                world.Show(result, next, (way with { Y = 0 }).Normalized(), false);
                IsSpent = true;
                return;
            }
        }

        if (world.Ray(Position, next) is { } wall)
        {
            world.Effects.Play(Burst.Sparks, wall.Place, wall.Normal, null, 0.7f);
            world.Kit.Sounds.Play(Noise.HitStone, wall.Place, -4);
            IsSpent = true;
            return;
        }

        Position = next;
        spinner.Rotation = new Vector3(0, age * 21, 0);
        IsSpent = age > 3;
        Trail();
    }

    private void Trail()
    {
        Vector3 ahead = way.Normalized();
        streak.Position = ahead * -0.45f;
        streak.Basis = new Basis(new Quaternion(Vector3.Up, ahead));
    }
}
