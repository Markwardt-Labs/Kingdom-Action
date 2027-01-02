namespace Markwardt.MaximumMight;

/// <summary>Shows everything that turns up in the middle of the story once, while the black sheet still hides it. The graphics card prepares whatever it has never drawn at the moment it is drawn, which would stop a fight for seconds.</summary>
/// <param name="kit">Everything the screens share.</param>
/// <param name="world">A world to show it in.</param>
/// <param name="props">The places of the models in the project that are to be shown.</param>
[ExcludeFromCodeCoverage]
internal sealed partial class Rehearsal(GameKit kit, World world, IReadOnlyList<string> props) : Node3D
{
    private readonly CastId[] cast = [CastId.Champion, CastId.Rusher, CastId.Bearer, CastId.Thrower, CastId.Headsman];
    private readonly Performance.Monitor[] counters = [Performance.Monitor.PipelineCompilationsCanvas, Performance.Monitor.PipelineCompilationsMesh, Performance.Monitor.PipelineCompilationsSurface, Performance.Monitor.PipelineCompilationsDraw, Performance.Monitor.PipelineCompilationsSpecialization];
    private readonly Effects effects = new(world.Fires);
    private readonly List<BladeTrail> trails = [];
    private Figure? armed;
    private RelicStorm? storm;
    private double prepared;
    private double length;
    private int shown;
    private int calm;

    /// <summary>Everything has been shown.</summary>
    public event Action? Done;

    /// <summary>About how much has been shown, from zero to one.</summary>
    public float Progress => Math.Clamp(shown / 10f, 0, 1);

    /// <inheritdoc />
    public override void _Ready()
    {
        Name = "Rehearsal";
        ProcessMode = ProcessModeEnum.Always;
        kit.Sounds.Prepare();
        AddChild(effects);
        Node3D[] models =
        [
            .. cast.Select(who => kit.Figures.Make(who, new HeroLook())),
            .. props.Select(kit.Scenery.Make).OfType<Node3D>(),
            .. Enumerable.Range(0, world.Stones.Count).Select(kind => new MeshInstance3D { Mesh = world.Stones[kind] })
        ];

        for (int index = 0; index < models.Length; index++)
        {
            // In a few rows, so that none hides another.
            models[index].Position = new Vector3(((index % 9) - 4) * 1.1f, (index / 9 * 1.4f) - 3, -index / 9 * 1.5f);
            AddChild(models[index]);
        }

        // Nobody may bump into what is not there.
        FindChildren("*", nameof(StaticBody3D), true, false).ToList().ForEach(body => body.Free());

        foreach (Figure figure in models.OfType<Figure>())
        {
            BladeTrail trail = new(figure, new Color(0.75f, 0.62f, 1)) { IsOn = true };
            trails.Add(trail);
            armed ??= figure;
            AddChild(trail);
        }

        storm = new RelicStorm(world, world.Hero, this) { Goal = 1 };
        AddChild(storm);
        Face();
    }

    /// <inheritdoc />
    public override void _Process(double delta)
    {
        Face();
        shown++;
        length += delta;
        Vector3 place = GlobalPosition;

        if (shown <= 3)
        {
            foreach (Burst kind in Enum.GetValues<Burst>())
            {
                effects.Play(kind, place, Vector3.Up);
            }

            effects.Dust(place, 2);
            effects.Ring(place, 3, Colors.White);
            effects.Ring(place, 3, Colors.White, slope: Vector3.Up);
            effects.Flash(place, Colors.White, 3, 0.5f);
            effects.Glint(armed!, 1);
            storm!.Burst(1);
        }

        trails.ForEach(trail => trail.Advance(0.02f));
        effects.Advance(0.02f);
        storm!.Advance(0.2f);

        // Done as soon as a few pictures in a row needed nothing new, and in any case before it is taken for a crash.
        double now = counters.Sum(counter => Performance.GetMonitor(counter));
        calm = now > prepared ? 0 : calm + 1;
        prepared = now;

        if ((shown >= 7 && calm >= 4) || length > 20)
        {
            QueueFree();
            Done?.Invoke();
        }
    }

    private void Face()
    {
        if (GetViewport().GetCamera3D() is { } camera)
        {
            GlobalTransform = new Transform3D(camera.GlobalBasis.Orthonormalized(), camera.GlobalPosition - (camera.GlobalBasis.Z.Normalized() * 7));
            storm!.GlobalTransform = new Transform3D(Basis.Identity, GlobalPosition - new Vector3(0, 2, 0));
        }
    }
}
