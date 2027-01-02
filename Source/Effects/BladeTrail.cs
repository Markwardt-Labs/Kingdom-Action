namespace Markwardt.MaximumMight;

/// <summary>What a swung blade leaves behind in the air for a moment.</summary>
internal sealed partial class BladeTrail : MeshInstance3D
{
    /// <summary>Follows a blade.</summary>
    /// <param name="figure">Whoever holds it.</param>
    /// <param name="color">The color of the trail.</param>
    public BladeTrail(Figure figure, Color color)
    {
        this.figure = figure;
        Name = "Trail";
        TopLevel = true;
        Mesh = band;
        CastShadow = ShadowCastingSetting.Off;
        ExtraCullMargin = 30;
        MaterialOverride = new ShaderMaterial { Shader = ResourceLoader.Load<Shader>("res://Shaders/Slash.gdshader") }.With("color", color);
    }

    private readonly Figure figure;
    private readonly ImmediateMesh band = new();
    private readonly List<(Vector3 Hand, Vector3 Way, float Age)> past = [];
    private readonly float life = 0.16f;
    private readonly float slowest = 9;
    private readonly int parts = 6;
    private readonly int rows = 4;

    /// <summary>Whether the blade is being swung.</summary>
    public bool IsOn { get; set; }

    /// <summary>How many moments of the swing are still seen.</summary>
    public int Length => past.Count;

    /// <summary>Lets time pass.</summary>
    /// <param name="step">The seconds.</param>
    public void Advance(float step)
    {
        for (int index = 0; index < past.Count; index++)
        {
            past[index] = past[index] with { Age = past[index].Age + step };
        }

        past.RemoveAll(sample => sample.Age > life);

        if (IsOn)
        {
            Transform3D hand = figure.WeaponPlace;
            Follow(hand.Origin, hand.Basis.Y.Normalized(), step);
        }

        Draw();
    }

    /// <summary>Remembers where the blade is now.</summary>
    /// <param name="hand">Where the hand is.</param>
    /// <param name="way">Which way the blade points.</param>
    /// <param name="step">The seconds since the last time.</param>
    public void Follow(Vector3 hand, Vector3 way, float step)
    {
        Vector3 go = past.Count > 0 ? Tip(hand, way) - Tip(past[^1].Hand, past[^1].Way) : Vector3.Zero;

        if (past.Count > 1 && go.Length() < 0.02f)
        {
            // While a blow holds the world still, the blade hardly moves.
            past.RemoveAt(past.Count - 1);
        }
        else if (past.Count < 3 && go.Length() < slowest * step)
        {
            // It is still being drawn back.
            past.Clear();
        }
        else if (past.Count > 1 && go.Dot(Tip(past[^1].Hand, past[^1].Way) - Tip(past[^2].Hand, past[^2].Way)) < 0)
        {
            // Where it turns from being drawn back to being swung, a new trail begins, or there would be a kink.
            past.RemoveRange(0, past.Count - 1);
        }

        past.Add((hand, way, 0));
    }

    private Vector3 Tip(Vector3 hand, Vector3 way)
        => hand + (way * figure.WeaponLength);

    private void Draw()
    {
        band.ClearSurfaces();

        if (past.Count < 3)
        {
            return;
        }

        List<(Vector3 Hand, Vector3 Way, float Age)> line = Smooth();

        // In several rows, or the streaks would be torn where one end of the blade goes much farther than the other.
        for (int row = 0; row < rows; row++)
        {
            band.SurfaceBegin(Mesh.PrimitiveType.TriangleStrip);

            foreach ((Vector3 hand, Vector3 way, float age) in line)
            {
                Add(hand, way, age, row / (float)rows);
                Add(hand, way, age, (row + 1) / (float)rows);
            }

            band.SurfaceEnd();
        }
    }

    // A blade goes in curves, however few moments of it were seen. The trail also runs out toward its beginning.
    private List<(Vector3 Hand, Vector3 Way, float Age)> Smooth()
    {
        List<(Vector3 Hand, Vector3 Way, float Age)> line = [];
        int last = past.Count - 1;

        for (int part = 0; part <= last * parts; part++)
        {
            int index = Math.Min(part / parts, last - 1);
            float share = (part / (float)parts) - index;
            float age = Mathf.Lerp(past[index].Age, past[index + 1].Age, share) / life;
            line.Add((Between(index, share, at => past[at].Hand), Between(index, share, at => past[at].Way).Normalized(), MathF.Max(age, 1 - (part / (float)(last * parts)))));
        }

        return line;
    }

    // At both ends of the trail the blade is taken to have turned there as it did next to it.
    private Vector3 Between(int index, float share, Func<int, Vector3> at)
    {
        Vector3 from = at(index);
        Vector3 to = at(index + 1);
        Vector3 before = index > 0 ? at(index - 1) : (from * 3) - (to * 3) + at(index + 2);
        Vector3 after = index + 2 < past.Count ? at(index + 2) : (to * 3) - (from * 3) + at(index - 1);
        return from.CubicInterpolate(to, before, after, share);
    }

    private void Add(Vector3 hand, Vector3 way, float age, float along)
    {
        band.SurfaceSetUV(new Vector2(age, along));
        band.SurfaceAddVertex(hand + (way * figure.WeaponLength * Mathf.Lerp(0.22f, 1.02f, along)));
    }
}
