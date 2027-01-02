namespace Markwardt.MaximumMight;

/// <summary>What is shown at the campfire, where the story ends for now.</summary>
internal sealed partial class EndPanel : Control
{
    /// <summary>Builds the panel.</summary>
    /// <param name="kit">Everything the screens share.</param>
    /// <param name="campaign">The campaign.</param>
    /// <param name="isKept">Whether the campaign is being saved.</param>
    /// <param name="stayed">What to do when the player stays at the camp.</param>
    /// <param name="left">What to do when the player goes back to the main menu.</param>
    public EndPanel(GameKit kit, Campaign campaign, bool isKept, Action stayed, Action left)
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

        // Clear of the bar that a scene draws along the bottom, which is a share of the picture's height.
        logo.SetAnchor(Godot.Side.Top, 0.895f, true);
        logo.SetAnchor(Godot.Side.Bottom, 0.895f, true);
        logo.OffsetTop += 22;
        logo.OffsetBottom += 22;
        VBoxContainer list = new();
        AddChild(list);
        list.SetAnchorsAndOffsetsPreset(LayoutPreset.CenterRight);
        list.OffsetLeft = -640;
        list.OffsetRight = -70;
        list.OffsetTop = -270;
        list.AddThemeConstantOverride("separation", 10);
        Label head = kit.Bench.Heading("The Way Is Open", 66);
        list.AddChild(head);
        list.AddChild(kit.Bench.Passage($"Six soldiers went into the Founder's Vault. Only {campaign.Name} came out. Highcrown is still under siege, and the Chain King has no idea what's coming for him.", 560, 25));
        list.AddChild(new Control { CustomMinimumSize = new Vector2(0, 8) });
        string falls = campaign.Falls switch { 0 => "Never fell", 1 => "Fell once", 2 => "Fell twice", _ => $"Fell {campaign.Falls} times" };
        list.AddChild(kit.Bench.Text($"{new SpanText().Long(campaign.Seconds)}     {falls}     {kit.Levels[campaign.Difficulty].Name}", 24, kit.Ui.Gold, true));
        string kept = isKept ? "Your campaign is saved, and will go on from this fire." : "Nothing is being saved now, so your campaign stays as it is.";
        list.AddChild(kit.Bench.Passage($"This is as far as the story goes for now. {kept}", 560, 22));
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
