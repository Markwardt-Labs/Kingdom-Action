namespace Markwardt.MaximumMight;

/// <summary>The camp the pilgrims once slept in: a fire, two logs, and the stones that stand around them in the end.</summary>
internal sealed partial class Camp : Node3D
{
    /// <summary>Builds the camp.</summary>
    /// <param name="world">The world.</param>
    /// <param name="isLit">Whether the fire burns.</param>
    public Camp(World world, bool isLit)
    {
        this.world = world;
        Transform3D hearth = world.Shell.Mark("Campfire");
        Hearth = hearth.Origin;
        Put("Campfire", hearth);

        foreach (string log in new[] { "Log_1", "Log_2" })
        {
            Put("Log", world.Shell.Mark(log));
        }

        Fire = world.Fires.Light(FireKind.Campfire);
        Fire.HasShadow = true;
        Fire.Position = hearth.Origin + new Vector3(0, 0.12f, 0);
        AddChild(Fire);
        Fire.Strength = isLit ? 1 : 0;

        if (world.Shell.State == VaultState.Before)
        {
            AddChild(Embers());
        }
    }

    private readonly World world;
    private readonly List<CastId> named = [];

    /// <summary>The fire.</summary>
    public Fire Fire { get; }

    /// <summary>Where the fire is.</summary>
    public Vector3 Hearth { get; }

    /// <summary>The names whose stones stand already.</summary>
    public IReadOnlyList<CastId> Named => named;

    /// <summary>Where the stone of a comrade stands: in a half circle behind the fire, with its face to it.</summary>
    /// <param name="index">Which of the five.</param>
    /// <returns>The place on the ground, with the stone a little crooked.</returns>
    public Transform3D Grave(int index)
    {
        float turn = Mathf.DegToRad(-62 + (index * 31));
        Vector3 place = Hearth + new Vector3(MathF.Sin(turn) * 4.6f, 0, -MathF.Cos(turn) * 4.6f);
        Vector3 ground = world.Ray(place + new Vector3(0, 3, 0), place - new Vector3(0, 3, 0)) is { } found ? found.Place : place;
        Basis lean = new Basis(Vector3.Up, -turn) * new Basis(Vector3.Forward, 0.05f * ((index % 3) - 1)) * new Basis(Vector3.Right, -0.05f);
        return new Transform3D(lean, ground);
    }

    /// <summary>Sets up the stone of a comrade.</summary>
    /// <param name="who">Whose.</param>
    /// <param name="index">Which of the five places.</param>
    public void Remember(CastId who, int index)
    {
        named.Add(who);
        Put(StoneOf(who), Grave(index));
    }

    /// <summary>Which way somebody faces who sits on a log: square to it, and toward the fire.</summary>
    /// <param name="log">The name of the log's place.</param>
    /// <returns>A direction along the ground.</returns>
    public Vector3 Front(string log)
    {
        Transform3D mark = world.Shell.Mark(log);
        Vector3 across = (mark.Basis.Z with { Y = 0 }).Normalized();
        return across.Dot(Hearth - mark.Origin) < 0 ? -across : across;
    }

    /// <summary>Finds the stone of a comrade: the one with the sign that stands for who they were, such as a gate for the knight.</summary>
    /// <param name="who">Whose.</param>
    /// <returns>The name of the prop.</returns>
    public string StoneOf(CastId who)
        => who switch
        {
            CastId.Fenn => "NameStone_1",
            CastId.Wat => "NameStone_2",
            CastId.Hob => "NameStone_3",
            CastId.Jory => "NameStone_4",
            _ => "NameStone_5"
        };

    // What the wind carries up from the fires in the valley.
    private GpuParticles3D Embers()
        => new()
        {
            Amount = 110,
            Lifetime = 9,
            Preprocess = 9,
            Position = Hearth + new Vector3(4, 1.5f, 4),
            VisibilityAabb = new Aabb(new Vector3(-20, -8, -20), new Vector3(40, 22, 40)),
            DrawPass1 = world.Fires.Dot(0.04f, 5),
            ProcessMaterial = new ParticleProcessMaterial
            {
                EmissionShape = ParticleProcessMaterial.EmissionShapeEnum.Box,
                EmissionBoxExtents = new Vector3(10, 3, 10),
                Direction = new Vector3(-0.7f, 0.5f, -0.6f),
                Spread = 18,
                InitialVelocityMin = 0.4f,
                InitialVelocityMax = 1.4f,
                Gravity = new Vector3(0, 0.05f, 0),
                TurbulenceEnabled = true,
                TurbulenceNoiseStrength = 1.6f,
                TurbulenceNoiseScale = 2.4f,
                ScaleMin = 0.4f,
                ScaleMax = 1.3f,
                Color = new Color(1, 0.42f, 0.12f)
            }
        };

    private void Put(string prop, Transform3D place)
    {
        if (world.Kit.Scenery.Make(world.Kit.Scenery.PathOf(prop)) is { } model)
        {
            model.Transform = place;
            AddChild(model);
        }
    }
}
