namespace Markwardt.MaximumMight;

/// <summary>The gate in the doorway between the great stair and the bridge. It hangs hidden in the masonry until it is let fall.</summary>
internal sealed partial class Portcullis : Node3D, IFixture
{
    /// <summary>Puts up the gate.</summary>
    /// <param name="world">The world.</param>
    /// <param name="place">The middle of its foot when it is down. It bars the way along Z.</param>
    public Portcullis(World world, Vector3 place)
    {
        this.world = world;
        Position = place;
        bars = world.Kit.Scenery.Make(world.Kit.Scenery.PathOf("Portcullis"));

        if (bars is not null)
        {
            bars.FindChildren("*", nameof(StaticBody3D), true, false).ToList().ForEach(each => each.Free());
            bars.Position = new Vector3(0, raised, 0);
            AddChild(bars);
        }

        body = new StaticBody3D { CollisionLayer = 0, CollisionMask = 0 };
        body.AddChild(new CollisionShape3D { Shape = new BoxShape3D { Size = new Vector3(5.2f, 6.4f, 0.25f) }, Position = new Vector3(0, 3.2f, 0) });
        AddChild(body);
    }

    private readonly World world;
    private readonly float raised = 5.8f;
    private readonly Node3D? bars;
    private readonly StaticBody3D body;
    private float speed;
    private float shake;
    private bool isFalling;

    /// <summary>Whether it is down and bars the way.</summary>
    public bool IsShut { get; private set; }

    /// <summary>Lets it fall.</summary>
    public void Drop()
        => isFalling = !IsShut;

    /// <summary>Has it down at once.</summary>
    public void Shut()
    {
        IsShut = true;
        isFalling = false;
        body.CollisionLayer = 1;

        if (bars is not null)
        {
            bars.Position = Vector3.Zero;
        }
    }

    /// <summary>Shakes it under a blow.</summary>
    public void Jolt()
    {
        shake = 0.35f;
        Vector3 struck = GlobalPosition + new Vector3((world.Dice.NextSingle() - 0.5f) * 2, 1.4f + (world.Dice.NextSingle() * 1.4f), 0.3f);
        world.Show(HitResult.Blocked, struck, Vector3.Back, true);
        world.Kit.Sounds.Play(Noise.Grate, GlobalPosition, -3, 0.8f);
        world.Effects.Dust(GlobalPosition + new Vector3(0, 0.2f, 0), 1.2f);

        if (world.Hero.GlobalPosition.DistanceTo(GlobalPosition) < 16)
        {
            world.Camera.Shake(0.22f);
        }
    }

    /// <inheritdoc />
    public void Advance(float step)
    {
        if (isFalling)
        {
            Fall(step);
        }

        if (bars is not null && IsShut)
        {
            shake = MathF.Max(0, shake - step);
            bars.Position = new Vector3(0, 0, MathF.Sin(shake * 80) * shake * 0.2f);
        }
    }

    private void Fall(float step)
    {
        if (bars is null)
        {
            Shut();
            return;
        }

        speed += 30 * step;
        bars.Position = new Vector3(0, MathF.Max(0, bars.Position.Y - (speed * step)), 0);

        if (bars.Position.Y > 0)
        {
            return;
        }

        Shut();
        shake = 0.25f;
        world.Kit.Sounds.Play(Noise.DoorSlam, GlobalPosition, 2);
        world.Effects.Dust(GlobalPosition, 2);
        world.Camera.Shake(0.55f);
    }
}
