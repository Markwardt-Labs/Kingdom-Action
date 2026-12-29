namespace Markwardt.MaximumMight;

/// <summary>The gate at the head of the stair that leads down from the balcony. It hangs raised until it is let fall, and in the collapsing temple only its frame is left, with what was broken out of it.</summary>
internal sealed partial class Portcullis : Node3D, IFixture
{
    /// <summary>Puts up the gate.</summary>
    /// <param name="world">The world.</param>
    /// <param name="place">The middle of its foot. It bars the way along Z.</param>
    /// <param name="isBroken">Whether it has been broken through.</param>
    public Portcullis(World world, Vector3 place, bool isBroken)
    {
        this.world = world;
        Position = place;
        AddChild(Block(new Vector3(-2.35f, 2.75f, 0), new Vector3(0.6f, 5.5f, 0.8f), "HallBlocks"));
        AddChild(Block(new Vector3(2.35f, 2.75f, 0), new Vector3(0.6f, 5.5f, 0.8f), "HallBlocks"));
        AddChild(Block(new Vector3(0, 5.7f, 0), new Vector3(5.6f, 0.6f, 0.95f), "HallStone"));

        if (isBroken)
        {
            Strew();
        }
        else if (world.Kit.Scenery.Make(world.Kit.Scenery.PathOf("Grate")) is { } model)
        {
            bars = model;
            bars.Scale = new Vector3(1.08f, 1, 1);
            bars.Position = new Vector3(0, raised, 0);
            AddChild(bars);
        }
    }

    private readonly World world;
    private readonly float raised = 4.3f;
    private readonly Node3D? bars;
    private float speed;
    private float shake;
    private float wait;
    private bool isFalling;
    private bool hasStruck;

    /// <summary>Whether it is down and bars the way.</summary>
    public bool IsShut { get; private set; }

    /// <summary>Whoever is trying to break through it, or null.</summary>
    public Foe? Beater { get; set; }

    /// <summary>Lets it fall.</summary>
    public void Drop()
        => isFalling = !IsShut;

    /// <summary>Has it down at once.</summary>
    public void Shut()
    {
        IsShut = true;
        isFalling = false;

        if (bars is not null)
        {
            bars.Position = Vector3.Zero;
        }
    }

    /// <summary>Shakes it under a blow.</summary>
    public void Jolt()
    {
        shake = 0.35f;
        Vector3 struck = GlobalPosition + new Vector3((world.Dice.NextSingle() - 0.5f) * 2, 1 + world.Dice.NextSingle(), -0.3f);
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

        Batter(step);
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

    private void Batter(float step)
    {
        if (Beater is not { } beater || !IsInstanceValid(beater))
        {
            return;
        }

        beater.Gaze = GlobalPosition;
        Blow blow = beater.Kind.First;
        wait -= step;

        if (beater.Figure.Motion.Act != blow.Clip)
        {
            if (wait <= 0)
            {
                wait = 2.3f;
                beater.Figure.Motion.Perform(blow.Clip, 0.15f);
                world.Kit.Sounds.Play(Noise.FoeAttack, beater.GlobalPosition, 0, beater.Kind.Pitch);
                hasStruck = false;
            }
        }
        else if (!hasStruck && beater.Figure.Motion.ActTime >= blow.Impacts[0])
        {
            hasStruck = true;
            Jolt();
        }
    }

    private MeshInstance3D Block(Vector3 place, Vector3 size, string material)
        => new()
        {
            Position = place,
            Mesh = new BoxMesh { Size = size },
            MaterialOverride = ResourceLoader.Load<Material>($"res://Assets/Vault/Materials/{material}.tres")
        };

    // Pieces of the bars lie where the blows that broke them threw them: down the stair.
    private void Strew()
    {
        if (world.Kit.Scenery.Make(world.Kit.Scenery.PathOf("GrateBroken")) is not { } broken)
        {
            return;
        }

        AddChild(broken);
        Node3D[] chunks = [.. broken.GetChildren().OfType<Node3D>()];

        for (int index = 0; index < chunks.Length; index++)
        {
            if (index >= 5)
            {
                chunks[index].QueueFree();
                continue;
            }

            float far = 0.8f + (index * 0.9f);
            chunks[index].Position = new Vector3((index % 3 - 1) * 1.3f, (-far * 0.5f) + 0.14f, far);
            chunks[index].Rotation = new Vector3((MathF.PI * 0.5f) + MathF.Atan(0.5f), index * 1.3f, 0);
        }
    }
}
