namespace Markwardt.MaximumMight;

/// <summary>The old wooden door through which those who built the temple once left. It takes more than an ordinary man to get through it.</summary>
internal sealed partial class MasonsDoor : Node3D, IFixture
{
    /// <summary>Hangs it.</summary>
    /// <param name="world">The world.</param>
    /// <param name="place">The middle of its foot, turned so that +Z looks into the chamber.</param>
    public MasonsDoor(World world, Transform3D place)
    {
        this.world = world;
        Transform = place;
        whole = world.Kit.Scenery.Make(world.Kit.Scenery.PathOf("DoorWood"));

        if (whole is not null)
        {
            whole.FindChildren("*", nameof(StaticBody3D), true, false).ToList().ForEach(body => body.Free());
            AddChild(whole);
        }

        bar = new StaticBody3D { CollisionLayer = 1, CollisionMask = 0 };
        bar.AddChild(new CollisionShape3D { Shape = new BoxShape3D { Size = new Vector3(3, 3.9f, 0.3f) }, Position = new Vector3(0, 1.95f, 0) });
        AddChild(bar);
    }

    private readonly World world;
    private readonly StaticBody3D bar;
    private Node3D? whole;
    private float shake;

    /// <summary>Whether the way through it is free.</summary>
    public bool IsBroken { get; private set; }

    /// <summary>Which way it looks into the chamber.</summary>
    public Vector3 Inward => GlobalBasis.Z.Normalized();

    /// <summary>Shakes it under a blow that it still bears.</summary>
    public void Jolt()
    {
        shake = 0.35f;
        Vector3 struck = GlobalPosition + (Inward * 0.2f) + new Vector3(0, 1.5f, 0);
        world.Effects.Play(Burst.Chips, struck, Inward, new Color(0.42f, 0.28f, 0.17f), 1.4f);
        world.Effects.Dust(struck, 1.6f);
        world.Kit.Sounds.Play(Noise.DoorBreak, GlobalPosition, -2, 0.8f);
        world.Camera.Shake(0.5f);
    }

    /// <summary>Breaks it to pieces.</summary>
    /// <param name="isHidden">Whether nobody sees it, so that the pieces just lie there.</param>
    public void Smash(bool isHidden = false)
    {
        if (IsBroken)
        {
            return;
        }

        IsBroken = true;
        whole?.QueueFree();
        whole = null;
        bar.QueueFree();

        if (world.Kit.Scenery.Make(world.Kit.Scenery.PathOf("DoorWoodBroken")) is { } broken)
        {
            Vector3 way = -Inward;
            Vector3 aside = new(way.Z, 0, -way.X);
            Shards shards = new(world, broken, _ => ((way * (4 + (world.Dice.NextSingle() * 8))) + (aside * (world.Dice.NextSingle() - 0.5f) * 4) + new Vector3(0, 1 + (world.Dice.NextSingle() * 4), 0), 0), GlobalPosition.Y);
            shards.Transform = Transform;
            world.Add(shards, VaultArea.MasonsStair);

            if (isHidden)
            {
                shards.Settle();
            }
        }

        if (isHidden)
        {
            return;
        }

        for (int index = 0; index < 4; index++)
        {
            Vector3 place = GlobalPosition + new Vector3(0, 0.6f + (index * 0.8f), 0);
            world.Effects.Play(Burst.Chips, place, -Inward, new Color(0.42f, 0.28f, 0.17f), 2);
            world.Effects.Dust(place, 2.4f);
        }

        world.Kit.Sounds.Play(Noise.DoorBreak, GlobalPosition, 4, 0.9f);
        world.Camera.Shake(1.1f);
        world.Hold(0.09f);
    }

    /// <inheritdoc />
    public void Advance(float step)
    {
        if (whole is not null)
        {
            shake = MathF.Max(0, shake - step);
            whole.Position = new Vector3(0, 0, MathF.Sin(shake * 85) * shake * 0.14f);
        }
    }
}
