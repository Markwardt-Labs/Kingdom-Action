namespace Markwardt.MaximumMight;

/// <summary>A panel in the middle of a darkened screen, with a heading and a way back.</summary>
internal partial class SheetPanel : Control
{
    /// <summary>Builds the panel.</summary>
    /// <param name="kit">Everything the screens share.</param>
    /// <param name="heading">What stands above it.</param>
    /// <param name="left">What to do when the player goes back.</param>
    /// <param name="wide">How wide its inside is.</param>
    public SheetPanel(GameKit kit, string heading, Action left, float wide)
    {
        Kit = kit;
        this.left = left;
        SetAnchorsAndOffsetsPreset(LayoutPreset.FullRect);
        Theme = kit.Ui.Theme;
        ColorRect dark = new() { Color = new Color(0.02f, 0.01f, 0.02f, 0.62f) };
        AddChild(dark);
        dark.SetAnchorsAndOffsetsPreset(LayoutPreset.FullRect);
        CenterContainer middle = new() { MouseFilter = MouseFilterEnum.Ignore };
        AddChild(middle);
        middle.SetAnchorsAndOffsetsPreset(LayoutPreset.FullRect);
        frame = new PanelContainer();
        middle.AddChild(frame);
        Body = new VBoxContainer { CustomMinimumSize = new Vector2(wide, 0) };
        Body.AddThemeConstantOverride("separation", 14);
        frame.AddChild(Body);
        Label head = kit.Bench.Heading(heading, 46);
        head.HorizontalAlignment = HorizontalAlignment.Center;
        Body.AddChild(head);
    }

    private readonly Action left;
    private readonly PanelContainer frame;

    /// <summary>Everything the screens share.</summary>
    protected GameKit Kit { get; }

    /// <summary>What the parts of the panel are put into.</summary>
    protected VBoxContainer Body { get; }

    /// <summary>Whether the player can go back now.</summary>
    protected virtual bool CanLeave => true;

    /// <inheritdoc />
    public override void _UnhandledInput(InputEvent @event)
    {
        if (CanLeave && @event.IsActionPressed("ui_cancel"))
        {
            GetViewport().SetInputAsHandled();
            Leave();
        }
    }

    /// <summary>Hides what is in the panel while another one lies over it, or the cursor could wander off to what is behind.</summary>
    /// <param name="isCovered">Whether another one lies over it.</param>
    protected void Cover(bool isCovered)
        => frame.Visible = !isCovered;

    /// <summary>Goes back.</summary>
    protected void Leave()
    {
        Kit.Sounds.Play(Noise.UiBack);
        left();
    }

    /// <summary>Adds the plate that leads back.</summary>
    /// <param name="text">What it says.</param>
    /// <returns>The plate.</returns>
    protected Button Exit(string text = "Back")
    {
        Button plate = Kit.Bench.Plate(text, left, 240);
        plate.SizeFlagsHorizontal = SizeFlags.ShrinkCenter;
        Body.AddChild(plate);
        return plate;
    }
}
