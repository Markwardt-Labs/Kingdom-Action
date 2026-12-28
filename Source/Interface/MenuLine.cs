namespace Markwardt.KingdomAction;

/// <summary>A line of a large menu, in plain letters that catch fire when they are chosen, with a sword that points at them.</summary>
internal sealed partial class MenuLine : Button
{
    /// <summary>Makes the line.</summary>
    /// <param name="ui">The fonts and colors.</param>
    /// <param name="text">What it says.</param>
    /// <param name="size">The size of its letters.</param>
    public MenuLine(IUiKit ui, string text, int size)
    {
        Text = text;
        this.ui = ui;
        Alignment = HorizontalAlignment.Left;
        SizeFlagsHorizontal = SizeFlags.ShrinkBegin;
        AddThemeFontOverride("font", ui.Title);
        AddThemeFontSizeOverride("font_size", size);
        AddThemeConstantOverride("outline_size", 12);
        AddThemeColorOverride("font_color", new Color(0.84f, 0.82f, 0.86f));

        foreach (string state in new[] { "font_hover_color", "font_focus_color", "font_pressed_color", "font_hover_pressed_color" })
        {
            AddThemeColorOverride(state, ui.Ember);
        }

        foreach (string state in new[] { "normal", "hover", "focus", "pressed", "hover_pressed", "disabled" })
        {
            AddThemeStyleboxOverride(state, new StyleBoxEmpty { ContentMarginLeft = size * 2.2f, ContentMarginRight = 20, ContentMarginTop = 2, ContentMarginBottom = 2 });
        }
    }

    private readonly IUiKit ui;
    private float heat;
    private float clock;

    /// <inheritdoc />
    public override void _Process(double delta)
    {
        clock += (float)delta;
        float goal = HasFocus() ? 1 : 0;

        if (heat > 0 || goal > 0)
        {
            heat = Mathf.MoveToward(heat, goal, (float)delta * 6);
            QueueRedraw();
        }
    }

    /// <inheritdoc />
    public override void _Draw()
    {
        if (heat <= 0)
        {
            return;
        }

        Texture2D sword = ui.Frame("Pointer");
        float tall = Size.Y * 0.62f;
        Vector2 size = new(tall * sword.GetWidth() / sword.GetHeight(), tall);
        float slide = (1 - heat) * -34;
        DrawTextureRect(sword, new Rect2(new Vector2(slide + (MathF.Sin(clock * 5) * 3) - (size.X * 0.28f), (Size.Y - tall) * 0.5f), size), false, new Color(1, 1, 1, heat));
    }
}
