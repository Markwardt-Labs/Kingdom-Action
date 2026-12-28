namespace Markwardt.KingdomAction;

/// <summary>The sword of an ordinary soldier without a hand around it. Its point is at the origin and its hilt above.</summary>
internal sealed partial class SwordModel : Node3D
{
    /// <summary>Takes the sword out of somebody's hand.</summary>
    /// <param name="holder">Who holds one.</param>
    public SwordModel(Figure holder)
    {
        if (holder.Skeleton.GetChildren().Concat(holder.FindChildren("*", nameof(MeshInstance3D), true, false)).OfType<MeshInstance3D>().FirstOrDefault(mesh => mesh.Name == "Weapon") is not { } held)
        {
            return;
        }

        // It was modelled in the hand, so it is turned back by how the hand was held then.
        Transform3D upright = new Transform3D(new Basis(Vector3.Right, MathF.PI), new Vector3(0, holder.WeaponLength, 0)) * holder.Grip.AffineInverse();
        MeshInstance3D blade = new() { Mesh = held.Mesh, Transform = upright };

        for (int surface = 0; surface < held.Mesh.GetSurfaceCount(); surface++)
        {
            blade.SetSurfaceOverrideMaterial(surface, held.GetSurfaceOverrideMaterial(surface));
        }

        AddChild(blade);
    }
}
