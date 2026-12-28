namespace Markwardt.KingdomAction;

/// <summary>The walls and floors of the temple, or of a few parts of it, in one of its two states. Parts that cannot be seen from where the hero is are not drawn.</summary>
internal sealed partial class VaultShell : Node3D
{
    /// <summary>Puts the parts up.</summary>
    /// <param name="scenery">The models.</param>
    /// <param name="areas">Which parts.</param>
    public VaultShell(ISceneryStore scenery, IEnumerable<VaultArea> areas)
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

            foreach (Node3D mark in model.FindChildren("*", nameof(Node3D), true, false).OfType<Node3D>().Where(node => node.GetType() == typeof(Node3D) && node.GetParent() is { } parent && parent != model && parent.GetParent() == model))
            {
                string state = mark.GetParent().Name;
                marks.Add(new VaultMark(mark.Name, area, state == "Before" ? VaultState.Before : state == "After" ? VaultState.After : null, mark.Transform));
            }
        }
    }

    private readonly Dictionary<VaultArea, Node3D> parts = [];
    private readonly List<VaultMark> marks = [];
    private readonly Dictionary<VaultArea, VaultArea[]> near = new()
    {
        [VaultArea.Outside] = [VaultArea.Gatehall],
        [VaultArea.Gatehall] = [VaultArea.Outside, VaultArea.Carvings],
        [VaultArea.Carvings] = [VaultArea.Gatehall, VaultArea.GreatStair],
        [VaultArea.GreatStair] = [VaultArea.Carvings, VaultArea.Causeway],
        [VaultArea.Causeway] = [VaultArea.GreatStair, VaultArea.Undercroft],
        [VaultArea.Undercroft] = [VaultArea.Causeway, VaultArea.RelicChamber],
        [VaultArea.RelicChamber] = [VaultArea.Undercroft]
    };

    /// <summary>The state the temple is in.</summary>
    public VaultState State { get; private set; }

    /// <summary>The parts that are there.</summary>
    public IEnumerable<VaultArea> Areas => parts.Keys;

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

        foreach (Node3D part in parts.Values)
        {
            foreach (VaultState each in Enum.GetValues<VaultState>())
            {
                if (part.GetNodeOrNull<Node3D>(each.ToString()) is not { } own)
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

    /// <summary>Shows only what can be seen from a part of the temple.</summary>
    /// <param name="area">The part.</param>
    public void Show(VaultArea area)
    {
        foreach ((VaultArea each, Node3D part) in parts)
        {
            part.Visible = each == area || near[area].Contains(each);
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
        => place.Z > -0.6f ? VaultArea.Outside
            : place.Z > -34 ? VaultArea.Gatehall
            : place.Z > -81 ? VaultArea.Carvings
            : place.Z > -113 ? VaultArea.GreatStair
            : place.Z > -190 ? VaultArea.Causeway
            : place.Z > -269 ? VaultArea.Undercroft
            : VaultArea.RelicChamber;
}
