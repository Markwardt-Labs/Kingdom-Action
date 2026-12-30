namespace Markwardt.MaximumMight;

/// <summary>Tests how the skin around the shoulders follows the arms.</summary>
/// <param name="testScene">The scene the tests run in.</param>
internal sealed class JointSkinTests(Node testScene) : TestClass(testScene)
{
    private readonly float tolerance = 0.001f;

    /// <summary>The bone in between turns half as far as the arm, from where it rests.</summary>
    [Test]
    public void TurnsHalfAsFar()
    {
        Skeleton3D skeleton = Build();
        int half = skeleton.FindBone("Half_LeftUpperArm");
        Quaternion lowered = new(Vector3.Back, -0.8f);
        skeleton.SetBoneRest(half, new Transform3D(new Basis(lowered), Vector3.Zero));
        skeleton.SetBonePoseRotation(skeleton.FindBone("LeftUpperArm"), new Quaternion(Vector3.Back, 1.2f));

        new JointSkin(skeleton, null).Follow();

        skeleton.GetBonePoseRotation(half).AngleTo(new Quaternion(Vector3.Back, 0.2f)).ShouldBeLessThan(tolerance);
        skeleton.Free();
    }

    /// <summary>The shapes of the chest come and go with where the arm points: none while it hangs or reaches ahead.</summary>
    [Test]
    public void ShapesTheChestByTheArm()
    {
        Skeleton3D skeleton = Build();
        MeshInstance3D shoulders = Dress();
        skeleton.AddChild(shoulders);
        TestScene.AddChild(skeleton);
        JointSkin joints = new(skeleton, shoulders);

        Point(new Vector3(0.2f, -1, 0)).ShouldBe((0, 0));
        Point(Vector3.Right).ShouldBe((1, 0));
        Point(new Vector3(0.3f, 1, 0)).ShouldBe((0, 1));
        Point(Vector3.Back).ShouldBe((0, 0));
        skeleton.Free();

        (float Spread, float Raised) Point(Vector3 way)
        {
            skeleton.SetBonePoseRotation(skeleton.FindBone("LeftUpperArm"), new Quaternion(Vector3.Up, way.Normalized()));
            joints.Follow();
            return (Value("LeftSpread"), Value("LeftRaised"));
        }

        float Value(string shape)
            => MathF.Round(shoulders.GetBlendShapeValue(shoulders.FindBlendShapeByName(shape)), 3);
    }

    // A chest with two arms, all of whose bones point upward at rest.
    private Skeleton3D Build()
    {
        Skeleton3D skeleton = new();
        Add("UpperChest", null);

        foreach (string side in new[] { "Left", "Right" })
        {
            Add($"{side}Shoulder", "UpperChest");
            Add($"{side}UpperArm", $"{side}Shoulder");
            Add($"Half_{side}UpperArm", $"{side}Shoulder");
        }

        return skeleton;

        void Add(string name, string? parent)
        {
            int bone = skeleton.AddBone(name);
            skeleton.SetBoneParent(bone, parent is null ? -1 : skeleton.FindBone(parent));
        }
    }

    private MeshInstance3D Dress()
    {
        string[] shapes = ["LeftSpread", "RightSpread", "LeftRaised", "RightRaised"];
        ArrayMesh mesh = new();
        shapes.ToList().ForEach(shape => mesh.AddBlendShape(shape));
        Godot.Collections.Array form = [];
        form.Resize((int)Mesh.ArrayType.Max);
        form[(int)Mesh.ArrayType.Vertex] = new[] { Vector3.Zero, Vector3.Right, Vector3.Up };
        Godot.Collections.Array moved = [];
        moved.Resize(3);
        moved[(int)Mesh.ArrayType.Vertex] = new[] { Vector3.Up, Vector3.Right, Vector3.Up };
        mesh.AddSurfaceFromArrays(Mesh.PrimitiveType.Triangles, form, [.. shapes.Select(_ => moved)]);
        return new MeshInstance3D() { Mesh = mesh };
    }
}
