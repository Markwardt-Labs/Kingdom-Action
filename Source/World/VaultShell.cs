namespace Markwardt.MaximumMight;

/// <summary>The walls and floors of the temple, or of a few parts of it, in one of its two states. Parts that cannot be seen from where the hero is are not drawn.</summary>
internal sealed partial class VaultShell : Node3D
{
    /// <summary>Puts the parts up.</summary>
    /// <param name="scenery">The models.</param>
    /// <param name="graphics">How the player wants the picture.</param>
    /// <param name="areas">Which parts.</param>
    public VaultShell(ISceneryStore scenery, IGraphics graphics, IEnumerable<VaultArea> areas)
    {
        Name = "Vault";

        foreach (VaultArea area in areas)
        {
            if (scenery.Make(scenery.PathOf(area)) is not { } model)
            {
                continue;
            }

            AddChild(model);
            parts.Add(area, model);

            if (Meadow.IsIn(model))
            {
                Meadow meadow = new(model, graphics);
                model.AddChild(meadow);
                meadows.Add(meadow);
            }

            foreach (Node3D mark in model.FindChildren("*", nameof(Node3D), true, false).OfType<Node3D>().Where(node => node.GetType() == typeof(Node3D) && node.GetParent() is { } parent && parent != model && parent.GetParent() == model))
            {
                string state = mark.GetParent().Name;
                marks.Add(new VaultMark(mark.Name, area, state == "Before" ? VaultState.Before : state == "After" ? VaultState.After : null, mark.Transform));
            }
        }
    }

    private readonly Dictionary<VaultArea, Node3D> parts = [];
    private readonly List<Meadow> meadows = [];
    private readonly List<VaultMark> marks = [];
    private readonly Dictionary<VaultArea, VaultState> states = [];
    private readonly Aabb cistern = new(new Vector3(-13, -34.5f, -246), new Vector3(26, 0.62f, 22));

    // The doors of the way in stand in one line, so that one looks through a room into the one after it.
    private readonly Dictionary<VaultArea, VaultArea[]> near = new()
    {
        [VaultArea.Outside] = [VaultArea.Gatehall, VaultArea.Carvings, VaultArea.MasonsGallery],
        [VaultArea.Gatehall] = [VaultArea.Outside, VaultArea.Carvings, VaultArea.GreatStair],
        [VaultArea.Carvings] = [VaultArea.Outside, VaultArea.Gatehall, VaultArea.GreatStair],
        [VaultArea.GreatStair] = [VaultArea.Gatehall, VaultArea.Carvings, VaultArea.Causeway, VaultArea.Undercroft],
        [VaultArea.Causeway] = [VaultArea.GreatStair, VaultArea.Undercroft],
        [VaultArea.Undercroft] = [VaultArea.GreatStair, VaultArea.Causeway, VaultArea.RelicChamber],
        [VaultArea.RelicChamber] = [VaultArea.Undercroft, VaultArea.MasonsStair],
        [VaultArea.MasonsStair] = [VaultArea.RelicChamber, VaultArea.MasonsGallery],
        [VaultArea.MasonsGallery] = [VaultArea.MasonsStair, VaultArea.Outside]
    };

    /// <summary>A part has been put into one of the states.</summary>
    public event Action? Changed;

    /// <summary>The state the temple is in.</summary>
    public VaultState State { get; private set; }

    /// <summary>The marked places of the state the temple is in.</summary>
    public IEnumerable<VaultMark> Marks => marks.Where(mark => mark.State is null || mark.State == State);

    /// <summary>Finds the model of a part of the temple.</summary>
    /// <param name="area">Which part.</param>
    /// <returns>The model, or null when it is not there.</returns>
    public Node3D? PartOf(VaultArea area)
        => parts.GetValueOrDefault(area);

    /// <summary>Finds a marked place.</summary>
    /// <param name="name">Its name.</param>
    /// <returns>The place.</returns>
    public Transform3D Mark(string name)
        => marks.First(mark => mark.Name == name).Place;

    /// <summary>Puts the temple into one of its states.</summary>
    /// <param name="state">The state.</param>
    public void Enter(VaultState state)
    {
        State = state;

        foreach (VaultArea area in parts.Keys)
        {
            Set(area, state);
        }

        Changed?.Invoke();
    }

    /// <summary>Puts a single part of the temple into one of its states, while the rest stays as it is.</summary>
    /// <param name="area">The part.</param>
    /// <param name="state">The state.</param>
    public void Enter(VaultArea area, VaultState state)
    {
        Set(area, state);
        Changed?.Invoke();
    }

    /// <summary>Whether a part lies in ruins now.</summary>
    /// <param name="area">The part.</param>
    /// <returns>Whether it does.</returns>
    public bool IsRuined(VaultArea area)
        => states.GetValueOrDefault(area, State) == VaultState.After;

    /// <summary>Whether a marked place is there now, which it may not be where a single part is in the other state.</summary>
    /// <param name="mark">The place.</param>
    /// <returns>Whether it is.</returns>
    public bool Has(VaultMark mark)
        => mark.State is null || mark.State == states.GetValueOrDefault(mark.Area, State);

    /// <summary>Shows only what can be seen from a part of the temple.</summary>
    /// <param name="area">The part.</param>
    public void Show(VaultArea area)
    {
        foreach ((VaultArea each, Node3D part) in parts)
        {
            part.Visible = IsNear(each, area);
        }
    }

    /// <summary>Lets the grass give way to whoever wades through it.</summary>
    /// <param name="who">Where their feet are, and how wide a gap they make.</param>
    public void Tread(IEnumerable<Vector4> who)
    {
        foreach (Meadow meadow in meadows.Where(meadow => meadow.IsVisibleInTree()))
        {
            meadow.Tread(who);
        }
    }

    /// <summary>Whether a part is drawn when somebody is in another.</summary>
    /// <param name="area">The part.</param>
    /// <param name="from">Where somebody is.</param>
    /// <returns>Whether it is.</returns>
    public bool IsNear(VaultArea area, VaultArea from)
        => area == from || near[from].Contains(area);

    /// <summary>Finds the part of the temple a place is in.</summary>
    /// <param name="place">The place.</param>
    /// <returns>The part.</returns>
    public VaultArea AreaOf(Vector3 place)
        => place.Z < -0.6f && (place.Y > 14 || (place.X > 50 && place.Z > -269)) ? VaultArea.MasonsGallery
            : place.Z > -0.6f ? VaultArea.Outside
            : place.Z > -34 ? VaultArea.Gatehall
            : place.Z > -81 ? VaultArea.Carvings
            : place.Z > -113 ? VaultArea.GreatStair
            : place.Z > -190 ? VaultArea.Causeway
            : place.Z > -269 ? VaultArea.Undercroft
            : place.X > 40 && new Vector2(place.X - 34, place.Z + 290).Length() > 20.9f ? VaultArea.MasonsStair
            : VaultArea.RelicChamber;

    /// <summary>Finds the water somebody stands in.</summary>
    /// <param name="place">Where their feet are.</param>
    /// <returns>The height of its surface, or null where the ground is dry.</returns>
    public float? WaterAt(Vector3 place)
        => parts.ContainsKey(VaultArea.Undercroft) && cistern.HasPoint(place) ? cistern.End.Y : null;

    private void Set(VaultArea area, VaultState state)
    {
        states[area] = state;

        foreach (VaultState each in Enum.GetValues<VaultState>())
        {
            if (parts.GetValueOrDefault(area)?.GetNodeOrNull<Node3D>(each.ToString()) is not { } own)
            {
                continue;
            }

            own.Visible = each == state;

            foreach (StaticBody3D body in own.FindChildren("*", nameof(StaticBody3D), true, false).OfType<StaticBody3D>())
            {
                body.CollisionLayer = each == state ? 1u : 0;
            }
        }
    }
}
