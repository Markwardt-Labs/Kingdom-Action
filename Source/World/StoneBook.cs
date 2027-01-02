namespace Markwardt.MaximumMight;

/// <summary>The shapes of small broken stones.</summary>
internal sealed class StoneBook
{
    private readonly Dictionary<int, Mesh> shapes = [];

    /// <summary>How many different ones there are.</summary>
    public int Count { get; } = 4;

    /// <summary>Gets a stone about two meters across: a ball whose corners have been moved about, with flat faces.</summary>
    /// <param name="kind">Which, from zero on.</param>
    public Mesh this[int kind] => shapes.TryGetValue(kind, out Mesh? known) ? known : shapes[kind] = Break(kind);

    private Mesh Break(int kind)
    {
        Random dice = new(kind + 3);
        Dictionary<Vector3I, Vector3> corners = [];
        using SphereMesh ball = new() { Radius = 1, Height = 1.7f, RadialSegments = 6, Rings = 2 };
        SurfaceTool tool = new();
        tool.Begin(Mesh.PrimitiveType.Triangles);
        tool.SetSmoothGroup(uint.MaxValue);

        foreach (Vector3 corner in ball.GetFaces())
        {
            Vector3I key = (Vector3I)(corner * 100).Round();

            if (!corners.TryGetValue(key, out Vector3 moved))
            {
                moved = corner * (0.72f + (dice.NextSingle() * 0.56f));
                corners.Add(key, moved);
            }

            tool.AddVertex(moved);
        }

        tool.GenerateNormals();
        ArrayMesh stone = tool.Commit();

        // The paint of the rock is blue, which the walls lose under the dust that their shader lays on them.
        stone.SurfaceSetMaterial(0, new StandardMaterial3D
        {
            AlbedoColor = new Color(1, 0.84f, 0.62f),
            AlbedoTexture = ResourceLoader.Load<Texture2D>("res://Assets/Vault/Textures/Rock.jpg"),
            Uv1Triplanar = true,
            Uv1Scale = Vector3.One * 0.4f,
            Roughness = 0.95f
        });
        return stone;
    }
}
