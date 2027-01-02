namespace Markwardt.MaximumMight;

/// <summary>A slab that trembles when somebody steps on it, breaks away, and is back after a while.</summary>
internal sealed partial class Slab : Node3D, IFixture, IPeril
{
    /// <summary>Lays it down.</summary>
    /// <param name="world">The world.</param>
    /// <param name="mark">Where its top lies.</param>
    public Slab(World world, Transform3D mark)
    {
        this.world = world;
        home = mark;
        Transform = mark;
        whole = world.Kit.Scenery.Make(world.Kit.Scenery.PathOf("CrumbleSlab"));
        ground = new AnimatableBody3D { CollisionLayer = 1, CollisionMask = 0, SyncToPhysics = false };
        AddChild(ground);
        ground.AddChild(new CollisionShape3D { Shape = new BoxShape3D { Size = new Vector3(3, 0.5f, 3) }, Position = new Vector3(0, -0.25f, 0) });

        if (whole is not null)
        {
            // The body the model brings along would stay behind when the slab breaks away.
            whole.FindChildren("*", nameof(StaticBody3D), true, false).ToList().ForEach(body => body.Free());
            AddChild(whole);
        }
    }

    private readonly World world;
    private readonly Transform3D home;
    private readonly Node3D? whole;
    private readonly AnimatableBody3D ground;
    private readonly List<(Node3D Chunk, Vector3 Speed, Vector3 Spin)> chunks = [];
    private float trodden = -1;
    private float gone = -1;
    private float risen;
    private bool isRising;

    /// <summary>Whether somebody can stand on it.</summary>
    public bool IsThere => gone < 0;

    /// <inheritdoc />
    public bool Threatens(Vector3 place)
        => (place - home.Origin).Length() < 2.4f;

    /// <inheritdoc />
    public void Advance(float step)
    {
        if (gone >= 0)
        {
            Fall(step);
            return;
        }

        Vector3 off = world.Hero.GlobalPosition - home.Origin;
        bool isOn = world.Hero.IsOnFloor() && MathF.Abs(off.X) < 1.7f && MathF.Abs(off.Z) < 1.7f && MathF.Abs(off.Y) < 0.4f;

        if (isOn && trodden < 0)
        {
            trodden = 0;
            world.Kit.Sounds.Play(Noise.Crumble, GlobalPosition, -5);
            world.Effects.Dust(home.Origin + new Vector3(0, -0.5f, 0), 1);
        }

        if (trodden < 0 || whole is null)
        {
            return;
        }

        trodden += step;
        float shake = trodden * 0.035f;
        whole.Position = new Vector3(MathF.Sin(trodden * 70) * shake, MathF.Sin(trodden * 53) * shake * 0.6f, MathF.Sin(trodden * 61) * shake);

        if (trodden > 0.85f)
        {
            Break();
        }
    }

    private void Break()
    {
        gone = 0;
        ground.CollisionLayer = 0;
        whole!.Visible = false;
        world.Kit.Sounds.Play(Noise.Crumble, GlobalPosition);
        world.Effects.Dust(home.Origin, 1.8f);
        world.Effects.Play(Burst.Chips, home.Origin, Vector3.Up, null, 1.4f);

        if (world.Kit.Scenery.Make(world.Kit.Scenery.PathOf("CrumbleSlabBroken")) is not { } broken)
        {
            return;
        }

        AddChild(broken);

        foreach (Node3D chunk in broken.GetChildren().OfType<Node3D>())
        {
            Vector3 way = chunk.Position with { Y = 0 };
            chunks.Add((chunk, (way * 0.5f) + new Vector3(0, -world.Dice.NextSingle() * 1.5f, 0), new Vector3(world.Dice.NextSingle() - 0.5f, world.Dice.NextSingle() - 0.5f, world.Dice.NextSingle() - 0.5f) * 5));
        }
    }

    private void Fall(float step)
    {
        gone += step;

        for (int index = 0; index < chunks.Count; index++)
        {
            (Node3D chunk, Vector3 speed, Vector3 spin) = chunks[index];
            speed += Vector3.Down * 20 * step;
            chunk.Position += speed * step;
            chunk.Rotation += spin * step;
            chunks[index] = (chunk, speed, spin);
        }

        if (gone > 2.2f && chunks.Count > 0)
        {
            chunks[0].Chunk.GetParent().QueueFree();
            chunks.Clear();
        }

        // The Vault puts itself back together, slowly. It was made to last.
        Vector3 off = world.Hero.GlobalPosition - home.Origin;
        isRising |= gone > 3.4f && off.Length() > 2.6f;

        if (isRising)
        {
            risen += step;
            float rise = Math.Clamp(risen / 0.7f, 0, 1);
            whole!.Visible = true;
            whole.Position = new Vector3(0, -2.2f * (1 - rise) * (1 - rise), 0);

            // It bears him as soon as it looks as if it did, unless he is falling past it at that moment.
            bool isInside = MathF.Abs(off.X) < 1.9f && MathF.Abs(off.Z) < 1.9f && off.Y is > -2.3f and < -0.05f;

            if (rise > 0.6f && !isInside)
            {
                ground.CollisionLayer = 1;
            }

            if (rise >= 1 && ground.CollisionLayer == 1)
            {
                whole.Position = Vector3.Zero;
                isRising = false;
                risen = 0;
                trodden = -1;
                gone = -1;
            }
        }
    }
}
