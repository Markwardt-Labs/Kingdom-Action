namespace Markwardt.MaximumMight;

/// <summary>What grows close on the ground of an area. Its model holds every kind of plant once and a point for each place where one stands.</summary>
internal sealed partial class Meadow : Node3D
{
    /// <summary>Lets everything grow that is marked in a model.</summary>
    /// <param name="model">The model of the area. The marks are taken out of it.</param>
    /// <param name="graphics">How the player wants the picture.</param>
    public Meadow(Node3D model, IGraphics graphics)
    {
        this.graphics = graphics;
        Name = "Meadow";
        MeshInstance3D[] kinds = [.. Find(model, "Kind_*")];
        Dictionary<string, Mesh> plants = kinds.ToDictionary(kind => kind.Name.ToString().Split('_')[^1], kind => kind.Mesh);

        foreach (MeshInstance3D sown in Find(model, "Sown_*"))
        {
            // Its cards are too few to leave any out in the distance, and grass that throws shadows costs more than it shows.
            MultiMeshInstance3D patch = new()
            {
                Name = sown.Name,
                Multimesh = Grow(plants[sown.Name.ToString().Split('_')[^1]], sown.Mesh),
                CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
                LodBias = 100,
                ExtraCullMargin = 0.5f
            };
            patches.Add(patch);
            AddChild(patch);
            sown.Free();
        }

        material = plants.Values.Select(plant => plant.SurfaceGetMaterial(0)).OfType<ShaderMaterial>().FirstOrDefault();
        kinds.ToList().ForEach(kind => kind.Free());
    }

    private readonly IGraphics graphics;
    private readonly ShaderMaterial? material;
    private readonly List<MultiMeshInstance3D> patches = [];
    private readonly int most = 16;

    /// <summary>Whether anything grows in a model.</summary>
    /// <param name="model">The model.</param>
    /// <returns>Whether plants are marked in it.</returns>
    public static bool IsIn(Node3D model)
        => model.FindChild("Sown_*", true, false) is not null;

    /// <summary>How many plants there are.</summary>
    public int Count => patches.Sum(patch => patch.Multimesh.InstanceCount);

    /// <summary>How many of them are drawn.</summary>
    public int Shown => patches.Sum(patch => patch.Multimesh.VisibleInstanceCount);

    /// <summary>Bends the grass aside where somebody stands.</summary>
    /// <param name="who">Where their feet are, and how wide a gap they make.</param>
    public void Tread(IEnumerable<Vector4> who)
    {
        Vector4[] feet = [.. who.Take(most)];
        material?.With("feet", feet).With("feet_count", feet.Length);
    }

    /// <inheritdoc />
    public override void _EnterTree()
    {
        graphics.Changed += Thin;
        Thin();
        Tread([]);
    }

    /// <inheritdoc />
    public override void _ExitTree()
        => graphics.Changed -= Thin;

    // The plants of a patch come in no order, so that any share of them covers it evenly.
    private void Thin()
    {
        float share = graphics.Effect switch { Detail.Low => 0.45f, Detail.Medium => 0.75f, _ => 1 };
        patches.ForEach(patch => patch.Multimesh.VisibleInstanceCount = (int)MathF.Ceiling(patch.Multimesh.InstanceCount * share));
    }

    private IEnumerable<MeshInstance3D> Find(Node3D model, string pattern)
        => model.FindChildren(pattern, nameof(MeshInstance3D), true, false).OfType<MeshInstance3D>();

    // UV is the turn of a plant and its size, UV2 how the ground rises along X and Z, and the color its light, its chance and half its height.
    private MultiMesh Grow(Mesh plant, Mesh sown)
    {
        Godot.Collections.Array points = sown.SurfaceGetArrays(0);
        Vector3[] places = points[(int)Mesh.ArrayType.Vertex].AsVector3Array();
        Vector2[] turns = points[(int)Mesh.ArrayType.TexUV].AsVector2Array();
        Vector2[] slopes = points[(int)Mesh.ArrayType.TexUV2].AsVector2Array();
        Color[] colors = points[(int)Mesh.ArrayType.Color].AsColorArray();
        MultiMesh all = new() { TransformFormat = MultiMesh.TransformFormatEnum.Transform3D, UseCustomData = true, Mesh = plant, InstanceCount = places.Length };
        all.Buffer = [.. Enumerable.Range(0, places.Length).SelectMany(index => Numbers(places[index], turns[index], slopes[index], colors[index]))];
        return all;
    }

    // Its foot follows the slope while it grows straight up, or one side of it would hang in the air.
    private float[] Numbers(Vector3 place, Vector2 turn, Vector2 slope, Color own)
    {
        (float sine, float cosine) = MathF.SinCos(turn.X);
        Vector3 along = new Vector3(cosine, (cosine * slope.X) - (sine * slope.Y), -sine) * turn.Y;
        Vector3 across = new Vector3(sine, (sine * slope.X) + (cosine * slope.Y), cosine) * turn.Y;
        return [along.X, 0, across.X, place.X, along.Y, turn.Y * own.B * 2, across.Y, place.Y, along.Z, 0, across.Z, place.Z, own.R, own.G, own.B, own.A];
    }
}
