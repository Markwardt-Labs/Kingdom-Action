namespace Markwardt.KingdomAction;

/// <summary>The beam that bars the gate from inside, once the vault begins to come down.</summary>
internal sealed partial class Beam : Node3D, IFixture
{
    /// <summary>Lays it across the gate.</summary>
    /// <param name="world">The world.</param>
    public Beam(World world)
    {
        this.world = world;
        Transform = world.Shell.Mark("DoorBeam");

        if (world.Kit.Scenery.Make(world.Kit.Scenery.PathOf("DoorBeam")) is { } model)
        {
            AddChild(model);
        }
    }

    private readonly World world;
    private Vector3 speed;
    private float spin;
    private bool isThrown;
    private bool isDown;

    /// <summary>Follows the hands that lift it.</summary>
    /// <param name="height">How high it is now.</param>
    /// <param name="tilt">How crooked it is held.</param>
    public void Carry(float height, float tilt)
    {
        Position = Position with { Y = height };
        Rotation = Rotation with { Z = tilt };
    }

    /// <summary>Throws it aside.</summary>
    public void Throw()
    {
        isThrown = true;
        speed = new Vector3(-6.5f, 4.5f, -5);
        spin = 1.6f;
        FindChildren("*", nameof(StaticBody3D), true, false).OfType<StaticBody3D>().ToList().ForEach(body => body.CollisionLayer = 0);
        world.Kit.Sounds.Play(Noise.Beam, GlobalPosition);
    }

    /// <inheritdoc />
    public void Advance(float step)
    {
        if (!isThrown || isDown)
        {
            return;
        }

        speed += Vector3.Down * 18 * step;
        Position += speed * step;
        Rotation += new Vector3(0, spin * step, -0.5f * step);

        if (Position.Y < 0.35f)
        {
            isDown = true;
            Position = Position with { Y = 0.32f };
            Rotation = Rotation with { Z = 0.03f };
            world.Camera.Shake(0.9f);
            world.Kit.Sounds.Play(Noise.LandHeavy, GlobalPosition);
            world.Kit.Sounds.Play(Noise.Beam, GlobalPosition);
            world.Effects.Dust(GlobalPosition, 2.4f);
        }
    }
}
