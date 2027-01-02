namespace Markwardt.MaximumMight;

/// <summary>Everything in the temple that moves or burns, put up for one of its two states.</summary>
/// <param name="world">The world the temple stands in.</param>
internal sealed class Dressing(World world)
{
    private readonly List<Node3D> put = [];
    private Capital? capital;

    /// <summary>What burns, drips and crumbles.</summary>
    public VaultLife Life { get; private set; } = null!;

    /// <summary>The gate.</summary>
    public GreatDoors Doors { get; private set; } = null!;

    /// <summary>What closes the temple behind the hero for good, when it comes down.</summary>
    public Rockfall Gate { get; private set; } = null!;

    /// <summary>The wooden door of the masons in the chamber of the relic.</summary>
    public MasonsDoor Door { get; private set; } = null!;

    /// <summary>What closes the corridor by which one enters the chamber of the relic, when it comes down.</summary>
    public Rockfall Entrance { get; private set; } = null!;

    /// <summary>The gate between the great stair and the bridge.</summary>
    public Portcullis StairGate { get; private set; } = null!;

    /// <summary>The grates around the chamber of the relic.</summary>
    public IReadOnlyList<PassageGrate> Grates { get; private set; } = [];

    /// <summary>The Heartquake.</summary>
    public Relic Relic { get; private set; } = null!;

    /// <summary>The camp of the pilgrims.</summary>
    public Camp Camp { get; private set; } = null!;

    /// <summary>The slabs that break away.</summary>
    public IReadOnlyList<Slab> Slabs { get; private set; } = [];

    /// <summary>The blades that swing.</summary>
    public IReadOnlyList<Blade> Blades { get; private set; } = [];

    /// <summary>The mouths that spit darts.</summary>
    public IReadOnlyList<DartMouth> Darts { get; private set; } = [];

    /// <summary>What is worth a look for whoever has nothing else to do, and from how far away.</summary>
    public IEnumerable<(Vector3 Place, float Far)> Sights =>
    [
        (Doors.GlobalPosition + new Vector3(0, 3.4f, 0), 26),
        (Relic.GlobalPosition, 26),
        (Door.GlobalPosition + new Vector3(0, 1.8f, 0), 16),
        (StairGate.GlobalPosition + new Vector3(0, 1.8f, 0), 16),
        (Camp.Hearth + new Vector3(0, 0.4f, 0), 12),
        (capital!.GlobalPosition, 4000)
    ];

    /// <summary>Puts everything up.</summary>
    /// <param name="state">The state of the temple.</param>
    public void Put(VaultState state)
    {
        put.ForEach(world.Remove);
        put.Clear();
        world.Shell.Enter(state);
        bool isAfter = state == VaultState.After;
        VaultMark[] marks = [.. world.Shell.Marks];
        Life ??= world.Add(new VaultLife(world));
        Life.Enter();
        Doors = Keep(new GreatDoors(world, 0), null);
        Gate = Keep(new Rockfall(world, new Transform3D(Basis.Identity, new Vector3(0, 0, 0.6f)), new Vector3(8.4f, 7.4f, 4), 17), null);
        Relic = Keep(new Relic(world, isAfter), VaultArea.RelicChamber);
        Camp = Keep(new Camp(world, false), VaultArea.Outside);
        StairGate = Keep(new Portcullis(world, new Vector3(0, -30, -113)), VaultArea.GreatStair);
        Door = Keep(new MasonsDoor(world, world.Shell.Mark("MasonsDoor")), VaultArea.RelicChamber);
        Entrance = Keep(new Rockfall(world, new Transform3D(new Basis(Vector3.Up, MathF.PI), new Vector3(34, -36, -270.8f)), new Vector3(6.9f, 6.7f, 4), 7), VaultArea.RelicChamber);
        Grates = [.. marks.Where(mark => mark.Kind == "Grate").Select(mark => Keep(new PassageGrate(world, mark.Place), mark.Area))];
        Slabs = [.. marks.Where(mark => mark.Name.StartsWith("Crumble", StringComparison.Ordinal)).Select(mark => Keep(new Slab(world, mark.Place), mark.Area))];
        Blades = [.. marks.Where(mark => mark.Kind == "Blade").Select((mark, index) => Keep(new Blade(world, mark.Place, index * 0.37f), mark.Area))];
        Darts = [.. marks.Where(mark => mark.Kind == "Dart").Select((mark, index) => Keep(new DartMouth(world, mark.Place, 1 + (index / 2 * 0.85f)), mark.Area))];
        Hang("Chandelier", marks.First(mark => mark.Name == "Chandelier"));
        capital ??= world.Add(new Capital(world.Kit.Scenery), VaultArea.Outside);
        capital.IsMorning = isAfter;
    }

    private void Hang(string prop, VaultMark mark)
    {
        if (world.Kit.Scenery.Make(world.Kit.Scenery.PathOf(prop)) is { } model)
        {
            model.Transform = mark.Place;

            foreach (Node3D wick in model.FindChildren("Candle_*", nameof(Node3D), true, false).OfType<Node3D>())
            {
                wick.AddChild(world.Fires.Light(FireKind.Candle));
            }

            model.AddChild(new OmniLight3D { LightColor = new Color(1, 0.6f, 0.28f), LightEnergy = 9, OmniRange = 30, OmniAttenuation = 1.25f, LightVolumetricFogEnergy = 0.6f, Position = new Vector3(0, 0.6f, 0) });
            Keep(model, mark.Area);
        }
    }

    private T Keep<T>(T node, VaultArea? home)
        where T : Node3D
    {
        put.Add(node);
        return world.Add(node, home);
    }
}
