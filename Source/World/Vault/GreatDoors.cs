namespace Markwardt.KingdomAction;

/// <summary>The two leaves of the temple's gate.</summary>
internal sealed partial class GreatDoors : Node3D, IFixture
{
    /// <summary>Hangs them.</summary>
    /// <param name="world">The world.</param>
    /// <param name="openness">How far they are open at first, from zero to one.</param>
    public GreatDoors(World world, float openness)
    {
        this.world = world;
        now = goal = openness;

        foreach ((float side, float turn) in new[] { (-3f, 1f), (3f, -1f) })
        {
            AnimatableBody3D leaf = new() { Position = new Vector3(side, 0, -0.6f), CollisionLayer = 1, CollisionMask = 0, SyncToPhysics = false };
            AddChild(leaf);
            Node3D holder = new() { RotationDegrees = new Vector3(0, side < 0 ? 0 : 180, 0) };
            leaf.AddChild(holder);

            if (world.Kit.Scenery.Make(world.Kit.Scenery.PathOf("DoorGreat")) is { } model)
            {
                model.FindChildren("*", nameof(StaticBody3D), true, false).ToList().ForEach(body => body.Free());
                holder.AddChild(model);
            }

            leaf.AddChild(new CollisionShape3D { Shape = new BoxShape3D { Size = new Vector3(3, 8, 0.44f) }, Position = new Vector3(side < 0 ? 1.5f : -1.5f, 4, 0) });
            leaves.Add((leaf, turn));
        }

        Lay();
    }

    private readonly World world;
    private readonly List<(AnimatableBody3D Leaf, float Turn)> leaves = [];
    private float now;
    private float goal;
    private float speed = 0.3f;

    /// <summary>Whether they are where they were to go.</summary>
    public bool IsStill => MathF.Abs(now - goal) < 0.001f;

    /// <summary>Opens or closes them.</summary>
    /// <param name="openness">How far open they are to be, from zero to one.</param>
    /// <param name="seconds">How long it takes.</param>
    public void Swing(float openness, float seconds)
    {
        speed = MathF.Abs(openness - now) / MathF.Max(seconds, 0.01f);
        goal = openness;

        if (!IsStill)
        {
            world.Kit.Sounds.Play(Noise.DoorStone, GlobalPosition + new Vector3(0, 3, 0));
        }
    }

    /// <inheritdoc />
    public void Advance(float step)
    {
        if (!IsStill)
        {
            now = Mathf.MoveToward(now, goal, speed * step);
            Lay();
        }
    }

    private void Lay()
    {
        float open = now * now * (3 - (2 * now));

        foreach ((AnimatableBody3D leaf, float turn) in leaves)
        {
            leaf.Rotation = new Vector3(0, Mathf.DegToRad(86) * open * turn, 0);
        }
    }
}
