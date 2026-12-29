namespace Markwardt.MaximumMight;

/// <summary>The Heartquake: glows as long as there is something in it.</summary>
internal sealed partial class Relic : Node3D, IFixture
{
    /// <summary>Puts it on its altar.</summary>
    /// <param name="world">The world.</param>
    /// <param name="isDrained">Whether it is empty already.</param>
    public Relic(World world, bool isDrained)
    {
        this.world = world;
        Position = world.Shell.Mark("Heartquake").Origin;
        model = world.Kit.Scenery.Make(world.Kit.Scenery.PathOf(isDrained ? "HeartquakeDrained" : "Heartquake"));

        if (model is not null)
        {
            AddChild(model);
        }

        lamp = new OmniLight3D { LightColor = violet, OmniRange = 16, OmniAttenuation = 1.1f, LightEnergy = 0, LightVolumetricFogEnergy = 2.5f, ShadowEnabled = true };
        AddChild(lamp);
        motes = new GpuParticles3D
        {
            Amount = 46,
            Lifetime = 4,
            Emitting = !isDrained,
            ProcessMaterial = new ParticleProcessMaterial
            {
                EmissionShape = ParticleProcessMaterial.EmissionShapeEnum.Ring,
                EmissionRingAxis = Vector3.Up,
                EmissionRingHeight = 1.4f,
                EmissionRingRadius = 2.6f,
                EmissionRingInnerRadius = 0.7f,
                Direction = Vector3.Up,
                Spread = 20,
                InitialVelocityMin = 0.1f,
                InitialVelocityMax = 0.4f,
                Gravity = Vector3.Zero,
                OrbitVelocityMin = 0.03f,
                OrbitVelocityMax = 0.08f,
                RadialAccelMin = -0.25f,
                RadialAccelMax = -0.1f,
                ScaleMin = 0.4f,
                ScaleMax = 1.2f,
                Color = new Color(0.72f, 0.52f, 1)
            },
            DrawPass1 = world.Fires.Dot(0.07f, 4),
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off
        };
        AddChild(motes);
        hum = world.Kit.Sounds.Loop(Noise.RelicLoop, 30);
        AddChild(hum);
        Power = isDrained ? 0 : 1;
    }

    private readonly World world;
    private readonly Color violet = new(0.66f, 0.42f, 1);
    private readonly OmniLight3D lamp;
    private readonly GpuParticles3D motes;
    private readonly AudioStreamPlayer3D hum;
    private Node3D? model;
    private Actor? holder;
    private Actor? below;
    private float clock;
    private float turned;

    /// <summary>How much is left in it, where one is what it has at rest.</summary>
    public float Power { get; set; }

    /// <summary>Puts it into somebody's arms.</summary>
    /// <param name="who">Whose, or null to leave it where it is.</param>
    public void Give(Actor? who)
        => (holder, below) = (who, null);

    /// <summary>Lets it rise out of his hands and float above somebody's head.</summary>
    /// <param name="who">Above whose.</param>
    public void Hover(Actor who)
        => (holder, below) = (null, who);

    /// <summary>Lets it be empty from now on.</summary>
    public void Drain()
    {
        Power = 0;
        motes.Emitting = false;
        model?.QueueFree();
        model = world.Kit.Scenery.Make(world.Kit.Scenery.PathOf("HeartquakeDrained"));

        if (model is not null)
        {
            AddChild(model);
        }
    }

    /// <summary>Puts it down somewhere.</summary>
    /// <param name="place">Where.</param>
    /// <param name="turn">How it lies.</param>
    public void Lay(Vector3 place, Vector3 turn)
    {
        holder = below = null;
        GlobalPosition = place;
        Rotation = turn;
    }

    /// <inheritdoc />
    public void Advance(float step)
    {
        clock += step;

        if (holder is { } who)
        {
            // Between both hands, in front of the chest.
            Vector3 left = who.Figure.Joint("LeftHand").Origin;
            Vector3 chest = who.Figure.Joint("UpperChest").Origin + (who.Ahead * 0.26f);
            GlobalPosition = left.Lerp(chest, 0.45f);
            Rotation = new Vector3(0.2f, who.Yaw, 0.35f);
        }
        else if (below is { } man)
        {
            Vector3 goal = man.Figure.GlobalPosition + new Vector3(0, 2.75f + (0.08f * MathF.Sin(clock * 1.7f)), 0);
            GlobalPosition = GlobalPosition.Lerp(goal, 1 - MathF.Exp(-2.6f * step));
            Rotation = Rotation.Lerp(Vector3.Zero, 1 - MathF.Exp(-3 * step));
        }

        if (holder is null && Power > 0 && model is not null)
        {
            // The more there is on its way out of it, the faster it spins.
            turned += step * (below is null ? 0.25f : 1.5f + (Power * 2.2f));
            model.Rotation = new Vector3(0, turned, 0);
        }

        lamp.LightEnergy = Power * 4.5f * (1 + (0.12f * MathF.Sin(clock * 2.1f)) + (0.05f * MathF.Sin(clock * 7.7f)));
        lamp.Visible = Power > 0.01f;
        hum.VolumeDb = Power > 0.01f ? Mathf.LinearToDb(MathF.Min(Power, 1.6f)) - 4 : -80;
    }
}
