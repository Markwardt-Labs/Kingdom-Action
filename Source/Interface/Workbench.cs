namespace Markwardt.MaximumMight;

/// <summary>Makes the parts that menus are put together from, all of which sound alike.</summary>
/// <param name="ui">The fonts and colors.</param>
/// <param name="sounds">Where the sounds go.</param>
internal sealed class Workbench(IUiKit ui, ISounds sounds)
{
    /// <summary>The fonts and colors.</summary>
    public IUiKit Ui => ui;

    /// <summary>Where the sounds go.</summary>
    public ISounds Sounds => sounds;

    /// <summary>Makes a line of a large menu.</summary>
    /// <param name="text">What it says.</param>
    /// <param name="chosen">What it does.</param>
    /// <param name="size">The size of its letters.</param>
    /// <param name="isDrawn">Whether the cursor comes to it when the mouse passes over it.</param>
    /// <returns>The line.</returns>
    public MenuLine Line(string text, Action chosen, int size = 44, bool isDrawn = true)
    {
        MenuLine line = new(ui, text, size);
        Voice(line, isDrawn);
        line.Pressed += chosen;
        return line;
    }

    /// <summary>Makes a plate to press.</summary>
    /// <param name="text">What it says.</param>
    /// <param name="chosen">What it does.</param>
    /// <param name="width">How wide it is at least.</param>
    /// <param name="height">How tall it is at least.</param>
    /// <returns>The plate.</returns>
    public Button Plate(string text, Action chosen, float width = 220, float height = 56)
    {
        Button plate = new() { Text = text, CustomMinimumSize = new Vector2(width, height) };
        Voice(plate);
        plate.Pressed += chosen;
        return plate;
    }

    /// <summary>Makes a picture of the logo, as tall as its shape asks at a width.</summary>
    /// <param name="name">The name of the picture.</param>
    /// <param name="width">How wide it is.</param>
    /// <returns>The picture.</returns>
    public TextureRect Emblem(string name, float width)
    {
        Texture2D picture = ui.Logo(name);
        Vector2 size = new(width, width * picture.GetHeight() / picture.GetWidth());
        return new TextureRect
        {
            Texture = picture,
            ExpandMode = TextureRect.ExpandModeEnum.IgnoreSize,
            StretchMode = TextureRect.StretchModeEnum.KeepAspectCentered,
            TextureFilter = CanvasItem.TextureFilterEnum.LinearWithMipmaps,
            CustomMinimumSize = size,
            Size = size,
            MouseFilter = Control.MouseFilterEnum.Ignore
        };
    }

    /// <summary>Makes a heading.</summary>
    /// <param name="text">What it says.</param>
    /// <param name="size">The size of its letters.</param>
    /// <returns>The heading.</returns>
    public Label Heading(string text, int size = 40)
        => Words(text, ui.Title, size, ui.Gold, 9);

    /// <summary>Makes a line of text.</summary>
    /// <param name="text">What it says.</param>
    /// <param name="size">The size of its letters.</param>
    /// <param name="color">Its color, or null for the usual one.</param>
    /// <param name="isBold">Whether it should stand out.</param>
    /// <returns>The text.</returns>
    public Label Text(string text, int size = 22, Color? color = null, bool isBold = false)
        => Words(text, isBold ? ui.Bold : ui.Text, size, color ?? ui.Bone, 5);

    /// <summary>Makes a text of several lines.</summary>
    /// <param name="text">What it says.</param>
    /// <param name="width">How wide it is.</param>
    /// <param name="size">The size of its letters.</param>
    /// <param name="color">Its color, or null for the usual one.</param>
    /// <returns>The text.</returns>
    public Label Passage(string text, float width, int size = 22, Color? color = null)
    {
        Label passage = Text(text, size, color);
        passage.AutowrapMode = TextServer.AutowrapMode.WordSmart;
        passage.CustomMinimumSize = new Vector2(width, 0);
        return passage;
    }

    /// <summary>Lets something that can be chosen be heard.</summary>
    /// <param name="button">What.</param>
    /// <param name="isDrawn">Whether the cursor comes to it when the mouse passes over it.</param>
    public void Voice(BaseButton button, bool isDrawn = true)
    {
        button.FocusEntered += () => sounds.Play(Noise.UiMove);

        if (isDrawn)
        {
            // The mouse may still rest on what the keys have left.
            button.FocusEntered += () => button.AddThemeColorOverride("font_hover_color", button.GetThemeColor("font_focus_color"));
            button.FocusExited += () => button.AddThemeColorOverride("font_hover_color", button.GetThemeColor("font_color"));
        }

        button.MouseEntered += () =>
        {
            // The mouse moves the same cursor as the keys, so that never two things look chosen.
            if (isDrawn && !button.Disabled && button.FocusMode != Control.FocusModeEnum.None)
            {
                button.GrabFocus();
            }
        };
        button.Pressed += () => sounds.Play(Noise.UiAccept);
    }

    /// <summary>Empties a node.</summary>
    /// <param name="node">The node.</param>
    public void Clear(Node node)
    {
        foreach (Node child in node.GetChildren())
        {
            node.RemoveChild(child);
            child.QueueFree();
        }
    }

    private Label Words(string text, Font font, int size, Color color, int outline)
    {
        Label label = new() { Text = text };
        label.AddThemeFontOverride("font", font);
        label.AddThemeFontSizeOverride("font_size", size);
        label.AddThemeColorOverride("font_color", color);
        label.AddThemeConstantOverride("outline_size", outline);
        return label;
    }
}
