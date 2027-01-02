namespace Markwardt.MaximumMight;

/// <summary>The levels of difficulty, to change over to another one in the middle of a campaign.</summary>
internal sealed partial class DifficultyPanel : SheetPanel
{
    /// <summary>Builds the panel.</summary>
    /// <param name="kit">Everything the screens share.</param>
    /// <param name="now">The level that is played now.</param>
    /// <param name="picked">What to do when the player picks a level.</param>
    /// <param name="left">What to do when the player goes back.</param>
    public DifficultyPanel(GameKit kit, Difficulty now, Action<Difficulty> picked, Action left)
        : base(kit, "Difficulty", left, 760)
    {
        this.picked = picked;
        chosen = now;

        foreach (Difficulty level in Enum.GetValues<Difficulty>())
        {
            VBoxContainer entry = new();
            entry.AddThemeConstantOverride("separation", 2);
            Body.AddChild(entry);
            Button plate = kit.Bench.Plate(kit.Levels[level].Name, () => Set(level), 320, 56);
            plate.ToggleMode = true;
            plate.SizeFlagsHorizontal = SizeFlags.ShrinkCenter;
            entry.AddChild(plate);
            plates.Add(level, plate);
            Label about = kit.Bench.Passage(kit.Levels[level].About, 740, 21, kit.Ui.Ash);
            about.HorizontalAlignment = HorizontalAlignment.Center;
            entry.AddChild(about);
        }

        Mark();
        Exit();
    }

    private readonly Action<Difficulty> picked;
    private readonly Dictionary<Difficulty, Button> plates = [];
    private Difficulty chosen;

    /// <inheritdoc />
    public override void _Ready()
        => plates[chosen].GrabFocus();

    /// <summary>Picks a level.</summary>
    /// <param name="level">The level.</param>
    public void Choose(Difficulty level)
        => plates[level].EmitSignal(BaseButton.SignalName.Pressed);

    private void Set(Difficulty level)
    {
        chosen = level;
        picked(level);
        Mark();
    }

    private void Mark()
    {
        foreach ((Difficulty level, Button plate) in plates)
        {
            plate.SetPressedNoSignal(level == chosen);
        }
    }
}
