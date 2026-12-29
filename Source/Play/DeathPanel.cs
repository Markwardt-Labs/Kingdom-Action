namespace Markwardt.MaximumMight;

/// <summary>What is shown when the hero has fallen.</summary>
internal sealed partial class DeathPanel : Control
{
    /// <summary>Builds the panel.</summary>
    /// <param name="kit">Everything the screens share.</param>
    /// <param name="risen">What to do when the player tries again.</param>
    /// <param name="left">What to do when the player goes back to the main menu.</param>
    public DeathPanel(GameKit kit, Action risen, Action left)
    {
        Theme = kit.Ui.Theme;
        SetAnchorsAndOffsetsPreset(LayoutPreset.FullRect);
        ColorRect dark = new() { Color = new Color(0.1f, 0.005f, 0.01f, 0.72f) };
        AddChild(dark);
        dark.SetAnchorsAndOffsetsPreset(LayoutPreset.FullRect);
        CenterContainer middle = new();
        AddChild(middle);
        middle.SetAnchorsAndOffsetsPreset(LayoutPreset.FullRect);
        VBoxContainer list = new();
        list.AddThemeConstantOverride("separation", 10);
        middle.AddChild(list);
        TextureRect skull = kit.Bench.Emblem("Icon", 210);
        skull.SizeFlagsHorizontal = SizeFlags.ShrinkCenter;
        list.AddChild(skull);
        Label head = kit.Bench.Heading("You Have Fallen", 92);
        head.HorizontalAlignment = HorizontalAlignment.Center;
        list.AddChild(head);
        Label words = kit.Bench.Text(sayings[Random.Shared.Next(sayings.Length)], 26, kit.Ui.Bone);
        words.HorizontalAlignment = HorizontalAlignment.Center;
        list.AddChild(words);
        list.AddChild(new Control { CustomMinimumSize = new Vector2(0, 30) });
        again = kit.Bench.Plate("Rise again", risen, 380, 64);
        Button back = kit.Bench.Plate("Main menu", left, 380, 64);

        foreach (Button plate in new[] { again, back })
        {
            plate.SizeFlagsHorizontal = SizeFlags.ShrinkCenter;
            list.AddChild(plate);
        }

        Modulate = Colors.Transparent;
    }

    private readonly string[] sayings =
    [
        "The mountain has seen worse. Not often.",
        "Nine hundred years of patience, and then this.",
        "The Chain has one more collar to give away.",
        "Old Wat would have blocked that.",
        "Hob would have had something to say about it."
    ];
    private readonly Button again;

    /// <inheritdoc />
    public override void _Ready()
        => again.GrabFocus();

    /// <inheritdoc />
    public override void _Process(double delta)
        => Modulate = Modulate.Lerp(Colors.White, 1 - MathF.Exp(-4 * (float)delta));
}
