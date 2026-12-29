namespace Markwardt.MaximumMight;

/// <summary>Highcrown and the land around it as they are seen from far away, in peace or under siege. One unit of it is four meters.</summary>
internal sealed partial class Capital : Node3D
{
    /// <summary>Builds the capital.</summary>
    /// <param name="scenery">Loads its model.</param>
    public Capital(ISceneryStore scenery)
    {
        Name = "Capital";
        Position = Site;

        if (scenery.Make(ModelPath) is not { } model)
        {
            return;
        }

        AddChild(model);
        Node kit = model.GetNode("Kit");
        Dictionary<string, Mesh> things = kit.GetChildren().OfType<MeshInstance3D>().ToDictionary(thing => thing.Name.ToString(), thing => thing.Mesh);

        foreach (MeshInstance3D set in model.FindChildren("Set_*", nameof(MeshInstance3D), true, false).OfType<MeshInstance3D>())
        {
            string thing = set.Name.ToString().Split('_')[^1];
            set.GetParent().AddChild(new MultiMeshInstance3D { Name = thing, Multimesh = Repeat(things[thing], set.Mesh), ExtraCullMargin = 250 });
            set.Free();
        }

        kit.Free();

        foreach (GeometryInstance3D part in model.FindChildren("*", nameof(GeometryInstance3D), true, false).OfType<GeometryInstance3D>())
        {
            Mesh mesh = part is MultiMeshInstance3D many ? many.Multimesh.Mesh : ((MeshInstance3D)part).Mesh;
            ShaderMaterial[] own = [.. Enumerable.Range(0, mesh.GetSurfaceCount()).Select(mesh.SurfaceGetMaterial).OfType<ShaderMaterial>()];
            materials.UnionWith(own);

            if (part.Name.ToString().StartsWith("Far_", StringComparison.Ordinal) || own.Any(material => shadeless.Contains(material.ResourcePath.GetFile().GetBaseName())))
            {
                part.CastShadow = GeometryInstance3D.ShadowCastingSetting.Off;
            }
        }

        peace = model.GetNode<Node3D>("Peace");
        siege = model.GetNode<Node3D>("Siege");
        IsBesieged = false;
    }

    private readonly string[] shadeless = ["Heaven", "Water", "Bird", "Blaze", "Torch", "Shot", "Smoke"];
    private readonly HashSet<ShaderMaterial> materials = [];
    private readonly Node3D? peace;
    private readonly Node3D? siege;

    /// <summary>The place of its model in the project.</summary>
    public static string ModelPath => "res://Assets/Capital/Highcrown.glb";

    /// <summary>Where the middle of the city lies: so far from the temple that neither is ever seen from the other.</summary>
    public static Vector3 Site => new(0, 0, -12000);

    /// <summary>Whether the armies of the Overlords are at its walls.</summary>
    public bool IsBesieged
    {
        get;
        set
        {
            field = value;
            peace?.Visible = !value;
            siege?.Visible = value;

            foreach (ShaderMaterial material in materials)
            {
                material.With("war", value ? 1 : 0).With("home", Site);
            }
        }
    }

    // Every point of a set stands for one more of the thing: UV is its turn and its size, and the color is for its shader.
    private MultiMesh Repeat(Mesh thing, Mesh set)
    {
        Godot.Collections.Array points = set.SurfaceGetArrays(0);
        Vector3[] places = points[(int)Mesh.ArrayType.Vertex].AsVector3Array();
        Vector2[] turns = points[(int)Mesh.ArrayType.TexUV].AsVector2Array();
        Color[] colors = points[(int)Mesh.ArrayType.Color].AsColorArray();
        MultiMesh all = new() { TransformFormat = MultiMesh.TransformFormatEnum.Transform3D, UseCustomData = true, Mesh = thing, InstanceCount = places.Length };
        all.Buffer = [.. places.Zip(turns, colors).SelectMany(each => Numbers(new Basis(Vector3.Up, each.Second.X).Scaled(Vector3.One * each.Second.Y), each.First, each.Third))];
        return all;
    }

    private float[] Numbers(Basis turn, Vector3 place, Color own)
        => [turn.X.X, turn.Y.X, turn.Z.X, place.X, turn.X.Y, turn.Y.Y, turn.Z.Y, place.Y, turn.X.Z, turn.Y.Z, turn.Z.Z, place.Z, own.R, own.G, own.B, own.A];
}
