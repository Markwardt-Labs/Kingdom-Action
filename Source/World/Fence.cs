namespace Markwardt.KingdomAction;

/// <summary>A border the hero does not cross for now, because of others who are still busy.</summary>
internal sealed partial class Fence : StaticBody3D
{
    /// <summary>Puts it up.</summary>
    /// <param name="place">The middle of its foot.</param>
    /// <param name="size">How large it is.</param>
    public Fence(Vector3 place, Vector3 size)
    {
        Position = place + new Vector3(0, size.Y * 0.5f, 0);
        CollisionLayer = 16;
        CollisionMask = 0;
        box = new Aabb(size * -0.5f, size);
        AddChild(new CollisionShape3D { Shape = new BoxShape3D { Size = size } });
    }

    private readonly Aabb box;

    /// <summary>Whether somebody stands right before it.</summary>
    /// <param name="who">Who.</param>
    /// <returns>Whether they do.</returns>
    public bool Stops(Actor who)
        => box.Grow(who.Radius + 0.15f).HasPoint(who.Middle - Position);
}
