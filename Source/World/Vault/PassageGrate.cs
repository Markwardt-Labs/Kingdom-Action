namespace Markwardt.KingdomAction;

/// <summary>A grate before one of the passages around the chamber of the Wellstone.</summary>
internal sealed partial class PassageGrate : Node3D, IFixture
{
    /// <summary>Sets it in place.</summary>
    /// <param name="world">The world.</param>
    /// <param name="mark">Where it stands. The local +Z looks into the chamber.</param>
    /// <param name="isBroken">Whether it lies on the floor already.</param>
    public PassageGrate(World world, Transform3D mark, bool isBroken)
    {
        this.world = world;
        Transform = mark;

        if (isBroken)
        {
            return;
        }

        whole = world.Kit.Scenery.Make(world.Kit.Scenery.PathOf("Grate"));

        if (whole is not null)
        {
            AddChild(whole);
        }
    }

    private readonly World world;
    private readonly List<(Node3D Chunk, Vector3 Speed, Vector3 Spin)> chunks = [];
    private Node3D? whole;
    private float shake;
    private float age;

    /// <summary>Which way it looks into the chamber.</summary>
    public Vector3 Inward => GlobalBasis.Z.Normalized();

    /// <summary>Lets somebody beat against it from behind.</summary>
    public void Rattle()
    {
        shake = 0.3f;
        world.Kit.Sounds.Play(Noise.Grate, GlobalPosition, -5, 1.2f);
        world.Effects.Dust(GlobalPosition + new Vector3(0, 4, 0), 1);
    }

    /// <summary>Breaks it.</summary>
    public void Break()
    {
        if (whole is null)
        {
            return;
        }

        whole.QueueFree();
        whole = null;
        world.Kit.Sounds.Play(Noise.Grate, GlobalPosition);
        world.Camera.Shake(0.6f);
        world.Effects.Dust(GlobalPosition + new Vector3(0, 1.5f, 0), 2.2f);

        if (world.Kit.Scenery.Make(world.Kit.Scenery.PathOf("GrateBroken")) is not { } broken)
        {
            return;
        }

        AddChild(broken);

        foreach (Node3D chunk in broken.GetChildren().OfType<Node3D>())
        {
            chunks.Add((chunk, new Vector3((world.Dice.NextSingle() - 0.5f) * 3, 1 + (world.Dice.NextSingle() * 2.5f), 4 + (world.Dice.NextSingle() * 4)), new Vector3(3 + (world.Dice.NextSingle() * 4), 0, world.Dice.NextSingle() * 3)));
        }
    }

    /// <inheritdoc />
    public void Advance(float step)
    {
        if (whole is not null)
        {
            shake = MathF.Max(0, shake - step);
            whole.Position = new Vector3(0, 0, MathF.Sin(shake * 90) * shake * 0.12f);
        }

        if (chunks.Count == 0)
        {
            return;
        }

        age += step;

        for (int index = 0; index < chunks.Count; index++)
        {
            (Node3D chunk, Vector3 speed, Vector3 spin) = chunks[index];

            if (chunk.Position.Y > 0.2f || speed.Y > 0)
            {
                speed += Vector3.Down * 16 * step;
                chunk.Position += speed * step;
                chunk.Rotation += spin * step;
            }
            else if (speed != Vector3.Zero)
            {
                chunk.Position = chunk.Position with { Y = 0.16f };
                chunk.Rotation = new Vector3(MathF.PI * 0.5f, chunk.Rotation.Y, chunk.Rotation.Z);
                speed = Vector3.Zero;
            }

            chunks[index] = (chunk, speed, spin);
        }
    }
}
