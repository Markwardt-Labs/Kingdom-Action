namespace Markwardt.MaximumMight;

/// <summary>Burning Highcrown with the armies of the Overlords around it, and the land below the temple, as they are seen from the camp. One unit of the model is four meters.</summary>
internal sealed partial class Capital : Node3D
{
    /// <summary>Builds the capital where it lies.</summary>
    /// <param name="scenery">Loads its model.</param>
    public Capital(ISceneryStore scenery)
    {
        Name = "Capital";
        Transform = Site;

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
            materials.UnionWith(Enumerable.Range(0, mesh.GetSurfaceCount()).Select(mesh.SurfaceGetMaterial).OfType<ShaderMaterial>());

            // All of it lies beyond the shadows of the moon and the sun, but would be drawn for them.
            part.CastShadow = GeometryInstance3D.ShadowCastingSetting.Off;
        }

        foreach (ShaderMaterial material in materials)
        {
            material.With("home", Site.Origin).With("unit", unit).With("turn", Site.Basis.Orthonormalized().Inverse());
        }

        IsMorning = false;
    }

    // Where the fire of the camp burns, in the world and as a place of the model.
    private static readonly Vector3 camp = new(-18, -8, 62);
    private static readonly Vector3 lookout = new(-40, 44, 370);
    private static readonly float unit = 4;

    private readonly HashSet<ShaderMaterial> materials = [];

    /// <summary>The place of its model in the project.</summary>
    public static string ModelPath => "res://Assets/Capital/Highcrown.glb";

    /// <summary>Where the middle of the city lies and which way it is turned: its gate looks up at the camp of the pilgrims, from across the river.</summary>
    public static Transform3D Site
    {
        get
        {
            Basis turned = new Basis(Vector3.Up, MathF.Atan2(-lookout.Z, -lookout.X) - Mathf.DegToRad(View)) * Basis.FromScale(Vector3.One * unit);
            return new Transform3D(turned, camp - (turned * lookout));
        }
    }

    /// <summary>Which way the city lies from the camp, from +X toward +Z in degrees.</summary>
    public static float View => 42;

    /// <summary>Whether the first light lies over it instead of the night of the storm.</summary>
    public bool IsMorning
    {
        get;
        set
        {
            field = value;

            foreach (ShaderMaterial material in materials)
            {
                material.With("morning", value ? 1 : 0);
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
