namespace Markwardt.KingdomAction;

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
    private readonly List<(Vector3 Low, Vector3 High, float Age)> past = [];
    private readonly float life = 0.16f;

    /// <summary>Whether the blade is being swung.</summary>
    public bool IsOn { get; set; }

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
            Vector3 way = hand.Basis.Y.Normalized();
            past.Add((hand.Origin + (way * figure.WeaponLength * 0.22f), hand.Origin + (way * figure.WeaponLength * 1.02f), 0));
        }

        Draw();
    }

    private void Draw()
    {
        band.ClearSurfaces();

        if (past.Count < 3)
        {
            return;
        }

        band.SurfaceBegin(Mesh.PrimitiveType.TriangleStrip);

        for (int index = 0; index < past.Count - 1; index++)
        {
            (Vector3 Low, Vector3 High, float Age) before = past[Math.Max(index - 1, 0)];
            (Vector3 Low, Vector3 High, float Age) from = past[index];
            (Vector3 Low, Vector3 High, float Age) to = past[index + 1];
            (Vector3 Low, Vector3 High, float Age) after = past[Math.Min(index + 2, past.Count - 1)];

            // A blade goes in curves, however few moments of it were seen.
            for (int part = 0; part < 4; part++)
            {
                float share = part / 4f;
                float age = Mathf.Lerp(from.Age, to.Age, share) / life;
                Add(from.Low.CubicInterpolate(to.Low, before.Low, after.Low, share), age, 0);
                Add(from.High.CubicInterpolate(to.High, before.High, after.High, share), age, 1);
            }
        }

        Add(past[^1].Low, past[^1].Age / life, 0);
        Add(past[^1].High, past[^1].Age / life, 1);
        band.SurfaceEnd();
    }

    private void Add(Vector3 place, float age, float along)
    {
        band.SurfaceSetUV(new Vector2(age, along));
        band.SurfaceAddVertex(place);
    }
}
