namespace Markwardt.MaximumMight;

/// <summary>What can be done while the game stands still.</summary>
internal sealed partial class PausePanel : Control
{
    /// <summary>Builds the panel.</summary>
    /// <param name="kit">Everything the screens share.</param>
    /// <param name="campaign">The campaign.</param>
    /// <param name="isKept">Whether the campaign is being saved.</param>
    /// <param name="resumed">What to do when the player goes on.</param>
    /// <param name="restarted">What to do when the player wants to begin again at the last safe point.</param>
    /// <param name="eased">What to do when the player picks another difficulty.</param>
    /// <param name="skipped">What to do when a developer wants to go to another part of the story.</param>
    /// <param name="left">What to do when the player wants to go back to the main menu.</param>
    public PausePanel(GameKit kit, Campaign campaign, bool isKept, Action resumed, Action restarted, Action<Difficulty> eased, Action<StoryPoint> skipped, Action left)
    {
        this.kit = kit;
        this.resumed = resumed;
        level = campaign.Difficulty;
        Theme = kit.Ui.Theme;
        ColorRect dark = new() { Color = new Color(0.02f, 0.01f, 0.02f, 0.45f) };
        AddChild(dark);
        dark.SetAnchorsAndOffsetsPreset(LayoutPreset.FullRect);
        Shade shade = new(false);
        AddChild(shade);
        shade.SetAnchorsAndOffsetsPreset(LayoutPreset.LeftWide);
        shade.OffsetRight = 860;
        front = new VBoxContainer();
        AddChild(front);
        front.SetAnchorsAndOffsetsPreset(LayoutPreset.CenterLeft);
        front.OffsetLeft = 70;
        front.OffsetTop = -310;
        front.AddThemeConstantOverride("separation", 2);
        HBoxContainer top = new();
        top.AddThemeConstantOverride("separation", 18);
        top.AddChild(kit.Bench.Emblem("Icon", 100));
        top.AddChild(kit.Bench.Heading("Paused", 74));
        front.AddChild(top);
        front.AddChild(kit.Bench.Text($"{campaign.Name}, {kit.Places[campaign.Point]}, {new SpanText().Long(campaign.Seconds)}{(isKept ? "" : ", not saved")}", 23, kit.Ui.Ash));
        front.AddChild(new Control { CustomMinimumSize = new Vector2(0, 26) });
        string leaving = isKept ? "Leave the game? You go on from the last safe point the next time." : "Leave the game? Nothing is being saved now, so your campaign stays as it is.";
        skip = kit.Bench.Line("Skip to Part", () => Open(new SkipPanel(kit, campaign.Point, skipped, Close)));
        skip.Visible = kit.Settings.IsDeveloper;
        lines =
        [
            kit.Bench.Line("Resume", resumed),
            kit.Bench.Line("Restart from Safe Point", () => Open(new AskPanel(kit, "Restart", "Go back to the last safe point? Nothing you have found is lost.", "Restart", restarted, Close))),
            skip,
            kit.Bench.Line("Difficulty", () => Open(new DifficultyPanel(kit, level, picked =>
            {
                level = picked;
                eased(picked);
            }, Close))),
            kit.Bench.Line("Settings", () => Open(new SettingsPanel(kit, Close))),
            kit.Bench.Line("Main Menu", () => Open(new AskPanel(kit, "Main Menu", leaving, "Leave", left, Close)))
        ];
        lines.ForEach(line => front.AddChild(line));
        SetAnchorsAndOffsetsPreset(LayoutPreset.FullRect);
    }

    private readonly GameKit kit;
    private readonly Action resumed;
    private readonly VBoxContainer front;
    private readonly List<MenuLine> lines;
    private readonly MenuLine skip;
    private Difficulty level;
    private Control? panel;
    private MenuLine? before;

    /// <summary>The panel that is open, or null.</summary>
    public Control? Panel => panel;

    /// <summary>Chooses a line of the menu.</summary>
    /// <param name="text">What it says.</param>
    public void Choose(string text)
        => lines.First(line => line.Text == text && line.Visible).EmitSignal(BaseButton.SignalName.Pressed);

    /// <inheritdoc />
    public override void _Ready()
        => lines[0].GrabFocus();

    /// <inheritdoc />
    public override void _UnhandledInput(InputEvent @event)
    {
        if (panel is null && (@event.IsActionPressed("ui_cancel") || @event.IsActionPressed(kit.Keys.Pause)))
        {
            GetViewport().SetInputAsHandled();
            resumed();
        }
    }

    private void Open(Control next)
    {
        before = lines.Find(line => line.HasFocus());
        front.Visible = false;
        panel = next;
        AddChild(next);
        kit.Sounds.Play(Noise.UiOpen);
    }

    private void Close()
    {
        panel?.QueueFree();
        panel = null;
        front.Visible = true;
        skip.Visible = kit.Settings.IsDeveloper; // It may have just been switched in the settings.
        (before ?? lines[0]).GrabFocus();
        kit.Sounds.Play(Noise.UiClose);
    }
}
