namespace Markwardt.MaximumMight;

/// <summary>Every part of the story, for a developer to go straight to.</summary>
internal sealed partial class SkipPanel : SheetPanel
{
    /// <summary>Builds the panel.</summary>
    /// <param name="kit">Everything the screens share.</param>
    /// <param name="now">The part that is played now.</param>
    /// <param name="picked">What to do when the player picks a part.</param>
    /// <param name="left">What to do when the player goes back.</param>
    public SkipPanel(GameKit kit, StoryPoint now, Action<StoryPoint> picked, Action left)
        : base(kit, "Skip to Part", left, 860)
    {
        this.now = now;
        Label note = kit.Bench.Passage("From then on the campaign is not saved, so it stays as it is now.", 860, 22, kit.Ui.Ash);
        note.HorizontalAlignment = HorizontalAlignment.Center;
        Body.AddChild(note);
        GridContainer grid = new() { Columns = 2 };
        grid.AddThemeConstantOverride("h_separation", 16);
        grid.AddThemeConstantOverride("v_separation", 6);
        Body.AddChild(grid);
        StoryPoint[] points = Enum.GetValues<StoryPoint>();

        for (int index = 0; index < points.Length; index++)
        {
            StoryPoint point = points[index];
            Button plate = kit.Bench.Plate($"{index + 1}. {kit.Places[point]}", () => picked(point), 422, 48);
            grid.AddChild(plate);
            plates.Add(point, plate);
        }

        Exit();
    }

    private readonly StoryPoint now;
    private readonly Dictionary<StoryPoint, Button> plates = [];

    /// <inheritdoc />
    public override void _Ready()
        => plates[now].GrabFocus();

    /// <summary>Picks a part.</summary>
    /// <param name="point">The safe point it begins with.</param>
    public void Choose(StoryPoint point)
        => plates[point].EmitSignal(BaseButton.SignalName.Pressed);
}
