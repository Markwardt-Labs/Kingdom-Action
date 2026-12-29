namespace Markwardt.MaximumMight;

/// <summary>What is shown at the campfire, where the story ends for now.</summary>
internal sealed partial class EndPanel : Control
{
    /// <summary>Builds the panel.</summary>
    /// <param name="kit">Everything the screens share.</param>
    /// <param name="campaign">The campaign.</param>
    /// <param name="stayed">What to do when the player stays at the camp.</param>
    /// <param name="left">What to do when the player goes back to the main menu.</param>
    public EndPanel(GameKit kit, Campaign campaign, Action stayed, Action left)
    {
        Theme = kit.Ui.Theme;
        SetAnchorsAndOffsetsPreset(LayoutPreset.FullRect);
        Shade shade = new(true);
        AddChild(shade);
        shade.SetAnchorsAndOffsetsPreset(LayoutPreset.RightWide);
        shade.OffsetLeft = -1240;
        TextureRect logo = kit.Bench.Emblem("Title", 420);
        AddChild(logo);
        logo.SetAnchorsAndOffsetsPreset(LayoutPreset.BottomLeft, LayoutPresetMode.KeepSize, 48);
        logo.OffsetTop -= 72; // Clear of the bar that a scene draws along the bottom.
        logo.OffsetBottom -= 72;
        VBoxContainer list = new();
        AddChild(list);
        list.SetAnchorsAndOffsetsPreset(LayoutPreset.CenterRight);
        list.OffsetLeft = -640;
        list.OffsetRight = -70;
        list.OffsetTop = -270;
        list.AddThemeConstantOverride("separation", 10);
        Label head = kit.Bench.Heading("The Way Is Open", 66);
        list.AddChild(head);
        list.AddChild(kit.Bench.Passage($"Six went into the Founder's Vault. {campaign.Name} came out of it. Below the mountain, Highcrown is still burning, and somewhere in the smoke a Chain King is asking what that noise was.", 560, 25));
        list.AddChild(new Control { CustomMinimumSize = new Vector2(0, 8) });
        string falls = campaign.Falls switch { 0 => "Never fell", 1 => "Fell once", 2 => "Fell twice", _ => $"Fell {campaign.Falls} times" };
        list.AddChild(kit.Bench.Text($"{new SpanText().Long(campaign.Seconds)}     {falls}     {kit.Levels[campaign.Difficulty].Name}", 24, kit.Ui.Gold, true));
        list.AddChild(kit.Bench.Passage("This is as far as the story goes for now. Your campaign is saved, and will go on from this fire.", 560, 22));
        list.AddChild(new Control { CustomMinimumSize = new Vector2(0, 14) });
        HBoxContainer row = new();
        row.AddThemeConstantOverride("separation", 18);
        list.AddChild(row);
        stay = kit.Bench.Plate("Stay a while", stayed, 260, 60);
        row.AddChild(stay);
        row.AddChild(kit.Bench.Plate("Main menu", left, 260, 60));
        Modulate = Colors.Transparent;
    }

    private readonly Button stay;

    /// <inheritdoc />
    public override void _Ready()
        => stay.GrabFocus();

    /// <inheritdoc />
    public override void _Process(double delta)
        => Modulate = Modulate.Lerp(Colors.White, 1 - MathF.Exp(-2.5f * (float)delta));
}
