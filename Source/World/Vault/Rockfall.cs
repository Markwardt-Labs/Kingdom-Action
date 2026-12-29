namespace Markwardt.MaximumMight;

/// <summary>A ceiling that comes down and closes a passage for good: boulders one after the other, and a pile of rocks when the dust clears.</summary>
internal sealed partial class Rockfall : Node3D, IFixture
{
    /// <summary>Prepares it. Nothing is seen of it before it is let fall.</summary>
    /// <param name="world">The world.</param>
    /// <param name="place">The middle of the foot of what is closed, turned so that +Z looks to where it is seen from.</param>
    /// <param name="size">How wide, high and deep the pile is.</param>
    /// <param name="height">How far above the ground the boulders come loose.</param>
    public Rockfall(World world, Transform3D place, Vector3 size, float height)
    {
        this.world = world;
        this.size = size;
        this.height = height;
        Transform = place;
    }

    private readonly World world;
    private readonly Vector3 size;
    private readonly float height;
    private readonly int count = 18;
    private readonly List<(Node3D Boulder, Vector3 Goal, float Delay, float Speed, Vector3 Spin)> falling = [];
    private float age = -1;

    /// <summary>Whether the passage is closed.</summary>
    public bool IsShut { get; private set; }

    /// <summary>Lets it all come down.</summary>
    public void Drop()
    {
        if (age >= 0 || IsShut)
        {
            return;
        }

        age = 0;
        world.Kit.Sounds.Play(Noise.RockFall, GlobalPosition, 5);

        for (int index = 0; index < count; index++)
        {
            float share = index / (float)count;
            Vector3 goal = new((world.Dice.NextSingle() - 0.5f) * size.X * 0.85f, share * size.Y * 0.7f, (world.Dice.NextSingle() - 0.3f) * size.Z * (1 - (share * 0.6f)));

            if (Make($"Boulder_{1 + (index % 4)}") is { } boulder)
            {
                boulder.Position = goal with { Y = height + (world.Dice.NextSingle() * 2) };
                boulder.Rotation = new Vector3(Chance(), Chance(), Chance()) * 3;
                boulder.Visible = false;
                falling.Add((boulder, goal, share * 1.1f, 0, new Vector3(Chance(), Chance(), Chance()) * 3));
            }
        }
    }

    /// <summary>Has it closed at once.</summary>
    public void Shut()
    {
        if (IsShut)
        {
            return;
        }

        IsShut = true;
        falling.ForEach(each => each.Boulder.QueueFree());
        falling.Clear();

        if (Make("RockPile") is { } pile)
        {
            pile.Scale = new Vector3(size.X / 6.4f, size.Y / 6.4f, size.Z / 4);
        }

        StaticBody3D body = new() { CollisionLayer = 1, CollisionMask = 0 };
        body.AddChild(new CollisionShape3D { Shape = new BoxShape3D { Size = size with { Z = size.Z * 0.6f } }, Position = new Vector3(0, size.Y * 0.5f, 0) });
        AddChild(body);
    }

    /// <inheritdoc />
    public void Advance(float step)
    {
        if (age < 0 || IsShut)
        {
            return;
        }

        age += step;

        for (int index = 0; index < falling.Count; index++)
        {
            (Node3D boulder, Vector3 goal, float delay, float speed, Vector3 spin) = falling[index];

            if (age < delay || boulder.Position == goal)
            {
                continue;
            }

            boulder.Visible = true;
            speed += 22 * step;
            boulder.Position += Vector3.Down * speed * step;
            boulder.Rotation += spin * step;

            if (boulder.Position.Y <= goal.Y)
            {
                boulder.Position = goal;
                world.Pound(ToGlobal(goal), 0.9f);
                world.Effects.Dust(ToGlobal(goal + new Vector3(0, 0.5f, size.Z * 0.3f)), 3.4f);
            }

            falling[index] = (boulder, goal, delay, speed, spin);
        }

        // By now nobody sees what lies behind the dust.
        if (age > 2.1f)
        {
            for (int index = 0; index < 5; index++)
            {
                world.Effects.Dust(ToGlobal(new Vector3((index - 2) * size.X * 0.22f, 1 + (index % 2 * 1.8f), size.Z * 0.5f)), 3.6f);
            }

            Shut();
        }
    }

    private Node3D? Make(string prop)
    {
        Node3D? model = world.Kit.Scenery.Make(world.Kit.Scenery.PathOf(prop));

        if (model is not null)
        {
            model.FindChildren("*", nameof(StaticBody3D), true, false).ToList().ForEach(body => body.Free());
            AddChild(model);
        }

        return model;
    }

    private float Chance()
        => (world.Dice.NextSingle() - 0.5f) * 2;
}
