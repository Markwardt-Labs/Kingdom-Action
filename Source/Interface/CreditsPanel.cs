namespace Markwardt.MaximumMight;

/// <summary>Who made the game, and what it is made with.</summary>
internal sealed partial class CreditsPanel : SheetPanel
{
    /// <summary>Builds the panel.</summary>
    /// <param name="kit">Everything the screens share.</param>
    /// <param name="left">What to do when the player goes back.</param>
    public CreditsPanel(GameKit kit, Action left)
        : base(kit, "Credits", left, 860)
    {
        scroll = new ScrollContainer { CustomMinimumSize = new Vector2(850, 500), HorizontalScrollMode = ScrollContainer.ScrollMode.Disabled };
        Body.AddChild(scroll);
        VBoxContainer list = new() { SizeFlagsHorizontal = SizeFlags.ExpandFill };
        list.AddThemeConstantOverride("separation", 4);
        scroll.AddChild(list);

        TextureRect logo = kit.Bench.Emblem("Title", 420);
        logo.SizeFlagsHorizontal = SizeFlags.ShrinkCenter;
        list.AddChild(logo);

        foreach ((string part, string[] lines) in new CreditsBook().Parts)
        {
            if (part.Length > 0)
            {
                Label head = kit.Bench.Text(part, 25, kit.Ui.Ember, true);
                head.HorizontalAlignment = HorizontalAlignment.Center;
                head.CustomMinimumSize = new Vector2(0, 50);
                head.VerticalAlignment = VerticalAlignment.Bottom;
                list.AddChild(head);
            }

            foreach (string line in lines)
            {
                Label text = kit.Bench.Passage(line, 800, 21);
                text.HorizontalAlignment = HorizontalAlignment.Center;
                list.AddChild(text);
            }
        }

        back = Exit();
    }

    private readonly ScrollContainer scroll;
    private readonly Button back;
    private float at;

    /// <inheritdoc />
    public override void _Ready()
        => back.GrabFocus();

    /// <inheritdoc />
    public override void _Process(double delta)
    {
        at += Input.GetAxis("ui_up", "ui_down") * (float)delta * 420;
        int step = (int)at;
        at -= step;
        scroll.ScrollVertical += step;
    }
}
