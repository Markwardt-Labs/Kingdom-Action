namespace Markwardt.MaximumMight;

/// <summary>Everything in the temple that moves or burns, put up for one of its two states.</summary>
/// <param name="world">The world the temple stands in.</param>
internal sealed class Dressing(World world)
{
    private readonly List<Node3D> put = [];

    /// <summary>What burns, drips and crumbles.</summary>
    public VaultLife Life { get; private set; } = null!;

    /// <summary>The gate.</summary>
    public GreatDoors Doors { get; private set; } = null!;

    /// <summary>The gate at the head of the stair down from the balcony.</summary>
    public Portcullis StairGate { get; private set; } = null!;

    /// <summary>The beam across the gate, or null as long as there is none.</summary>
    public Beam? Beam { get; private set; }

    /// <summary>The grates around the chamber of the relic.</summary>
    public IReadOnlyList<PassageGrate> Grates { get; private set; } = [];

    /// <summary>The Wellstone.</summary>
    public Relic Relic { get; private set; } = null!;

    /// <summary>The camp of the pilgrims.</summary>
    public Camp Camp { get; private set; } = null!;

    /// <summary>The slabs that break away.</summary>
    public IReadOnlyList<Slab> Slabs { get; private set; } = [];

    /// <summary>The blades that swing.</summary>
    public IReadOnlyList<Blade> Blades { get; private set; } = [];

    /// <summary>The mouths that spit darts.</summary>
    public IReadOnlyList<DartMouth> Darts { get; private set; } = [];

    /// <summary>Puts everything up.</summary>
    /// <param name="state">The state of the temple.</param>
    public void Put(VaultState state)
    {
        put.ForEach(world.Remove);
        put.Clear();
        world.Shell.Enter(state);
        bool isAfter = state == VaultState.After;
        VaultMark[] marks = [.. world.Shell.Marks];
        Life = Keep(new VaultLife(world), null);
        Doors = Keep(new GreatDoors(world, 0), null);
        Relic = Keep(new Relic(world, isAfter), VaultArea.RelicChamber);
        Camp = Keep(new Camp(world, false), VaultArea.Outside);
        Beam = isAfter ? Keep(new Beam(world), VaultArea.Gatehall) : null;
        StairGate = Keep(new Portcullis(world, new Vector3(12.75f, -18, -100.3f), isAfter), VaultArea.GreatStair);
        Grates = [.. marks.Where(mark => mark.Kind == "Grate").Select(mark => Keep(new PassageGrate(world, mark.Place, isAfter), mark.Area))];
        Slabs = [.. marks.Where(mark => mark.Name.StartsWith("Crumble", StringComparison.Ordinal)).Select(mark => Keep(new Slab(world, mark.Place), mark.Area))];
        Blades = [.. marks.Where(mark => mark.Kind == "Blade").Select((mark, index) => Keep(new Blade(world, mark.Place, index * 0.37f), mark.Area))];
        Darts = [.. marks.Where(mark => mark.Kind == "Dart").Select((mark, index) => Keep(new DartMouth(world, mark.Place, 1 + (index / 2 * 0.85f)), mark.Area))];
        Hang("Chandelier", marks.First(mark => mark.Name == "Chandelier"));

        if (world.Kit.Scenery.Make(TitleScene.VistaPath) is { } vista)
        {
            Keep(vista, VaultArea.Outside);
        }

        if (isAfter)
        {
            // The fire of the kneeling smith has gone out, but the way leads over him.
            Keep(new OmniLight3D { Position = new Vector3(8.5f, -21.5f, -141), LightColor = new Color(1, 0.66f, 0.42f), LightEnergy = 5.5f, OmniRange = 30, OmniAttenuation = 1.1f, LightVolumetricFogEnergy = 0.2f }, VaultArea.Causeway);
            Life.IsQuaking = false;
        }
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
