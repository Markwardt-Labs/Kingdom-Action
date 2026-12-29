namespace Markwardt.MaximumMight;

/// <summary>Knows where in the temple one can walk, and finds the way from one place to another around walls, over stairs and past pits. What it knows is worked out beforehand from the walls and floors, once for every state the temple can be in.</summary>
internal sealed partial class WayMap : Node
{
    /// <summary>Prepares it, still empty.</summary>
    public WayMap()
    {
        Name = "Ways";
        map = NavigationServer3D.MapCreate();
        region = NavigationServer3D.RegionCreate();
        NavigationServer3D.MapSetCellSize(map, Grain);
        NavigationServer3D.MapSetCellHeight(map, Step);
        NavigationServer3D.MapSetUseAsyncIterations(map, false);
        NavigationServer3D.RegionSetUseAsyncIterations(region, false);
        NavigationServer3D.MapSetActive(map, true);
        NavigationServer3D.RegionSetMap(region, map);
    }

    private readonly Rid map;
    private readonly Rid region;
    private string? shown;

    /// <summary>How finely the floors are looked at, in meters.</summary>
    public float Grain { get; } = 0.15f;

    /// <summary>How finely heights are told apart, in meters.</summary>
    public float Step { get; } = 0.1f;

    /// <summary>All the states of the temple whose ways are known, each with the parts that lie in ruins in it.</summary>
    public IReadOnlyDictionary<string, IReadOnlyList<VaultArea>> States { get; } = new Dictionary<string, IReadOnlyList<VaultArea>>
    {
        ["Whole"] = [],
        ["Broken"] = [VaultArea.Causeway],
        ["Buried"] = [VaultArea.Causeway, VaultArea.Undercroft],
        ["After"] = Enum.GetValues<VaultArea>()
    };

    /// <summary>The place of what is known about a state in the project.</summary>
    /// <param name="state">The name of the state.</param>
    /// <returns>The path of the file.</returns>
    public string PathOf(string state)
        => $"res://Assets/Vault/Ways/{state}.res";

    /// <summary>Shows it the state the temple is in.</summary>
    /// <param name="shell">The temple.</param>
    public void Learn(VaultShell shell)
    {
        string state = States.First(each => each.Value.Count == States["After"].Count || (shell.State == VaultState.Before && each.Value.Contains(VaultArea.Causeway) == shell.IsRuined(VaultArea.Causeway) && each.Value.Contains(VaultArea.Undercroft) == shell.IsRuined(VaultArea.Undercroft))).Key;

        if (state != shown && ResourceLoader.Exists(PathOf(state)))
        {
            shown = state;
            NavigationServer3D.RegionSetNavigationMesh(region, ResourceLoader.Load<NavigationMesh>(PathOf(state)));
        }
    }

    /// <summary>Finds a way.</summary>
    /// <param name="from">Where it begins.</param>
    /// <param name="to">Where it is to end.</param>
    /// <returns>The bends of it with its beginning and its end, or nothing when one cannot walk there.</returns>
    public Vector3[] Find(Vector3 from, Vector3 to)
    {
        if (shown is null)
        {
            return [];
        }

        Vector3[] way = NavigationServer3D.MapGetPath(map, from, to, true);
        return way.Length > 1 && IsAt(way[0], from) && IsAt(way[^1], to) ? way : [];
    }

    /// <inheritdoc />
    public override void _Notification(int what)
    {
        if (what == NotificationPredelete)
        {
            NavigationServer3D.FreeRid(region);
            NavigationServer3D.FreeRid(map);
        }
    }

    private bool IsAt(Vector3 found, Vector3 wanted)
        => new Vector2(found.X - wanted.X, found.Z - wanted.Z).Length() < 1.3f && MathF.Abs(found.Y - wanted.Y) < 1.8f;
}
