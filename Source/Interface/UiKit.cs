namespace Markwardt.MaximumMight;

/// <summary>The fonts, pictures and colors that everything on the screen shares.</summary>
internal interface IUiKit
{
    /// <summary>The font of titles and menus.</summary>
    Font Title { get; }

    /// <summary>The font of text.</summary>
    Font Text { get; }

    /// <summary>The font of what should stand out.</summary>
    Font Bold { get; }

    /// <summary>The look of buttons, fields and panels.</summary>
    Theme Theme { get; }

    /// <summary>Nearly black, with a touch of red.</summary>
    Color Ink { get; }

    /// <summary>The color of letters.</summary>
    Color Bone { get; }

    /// <summary>The color of what is chosen or matters.</summary>
    Color Ember { get; }

    /// <summary>The color of headings.</summary>
    Color Gold { get; }

    /// <summary>The color of letters that matter less.</summary>
    Color Ash { get; }

    /// <summary>Gets one of the pictures that things are framed in.</summary>
    /// <param name="name">The name of the picture.</param>
    /// <returns>The picture.</returns>
    Texture2D Frame(string name);

    /// <summary>Gets one of the pictures of the logo.</summary>
    /// <param name="name">The name of the picture.</param>
    /// <returns>The picture.</returns>
    Texture2D Logo(string name);

    /// <summary>Makes a frame out of a picture whose middle is stretched.</summary>
    /// <param name="name">The name of the picture.</param>
    /// <param name="edge">How much of its edge is not stretched, sideways and up and down.</param>
    /// <param name="margin">The room left free inside of it, sideways and up and down.</param>
    /// <returns>The frame.</returns>
    StyleBoxTexture Box(string name, Vector2 edge, Vector2 margin);

    /// <summary>Writes outlined text.</summary>
    /// <param name="on">What to draw on.</param>
    /// <param name="font">The font.</param>
    /// <param name="at">Where the baseline starts.</param>
    /// <param name="text">The text.</param>
    /// <param name="size">The size of the letters.</param>
    /// <param name="color">The color.</param>
    /// <param name="align">How the text sits within the width.</param>
    /// <param name="width">The width the text is aligned in, or less than zero for none.</param>
    /// <param name="outline">The width of the outline.</param>
    void Write(CanvasItem on, Font font, Vector2 at, string text, int size, Color color, HorizontalAlignment align = HorizontalAlignment.Left, float width = -1, int outline = 6);
}

/// <inheritdoc cref="IUiKit" />
internal sealed class UiKit : IUiKit
{
    /// <summary>Loads the fonts and builds the theme.</summary>
    public UiKit()
    {
        Title = ResourceLoader.Load<Font>("res://Assets/Interface/Fonts/NewRocker.ttf");
        Text = ResourceLoader.Load<Font>("res://Assets/Interface/Fonts/AlegreyaSans-Medium.ttf");
        Bold = ResourceLoader.Load<Font>("res://Assets/Interface/Fonts/AlegreyaSans-Bold.ttf");
        Theme = Build();
    }

    private readonly Dictionary<string, Texture2D> pictures = [];

    /// <inheritdoc />
    public Font Title { get; }

    /// <inheritdoc />
    public Font Text { get; }

    /// <inheritdoc />
    public Font Bold { get; }

    /// <inheritdoc />
    public Theme Theme { get; }

    /// <inheritdoc />
    public Color Ink { get; } = new(0.055f, 0.03f, 0.04f);

    /// <inheritdoc />
    public Color Bone { get; } = new(0.95f, 0.91f, 0.83f);

    /// <inheritdoc />
    public Color Ember { get; } = new(1, 0.56f, 0.2f);

    /// <inheritdoc />
    public Color Gold { get; } = new(1, 0.79f, 0.4f);

    /// <inheritdoc />
    public Color Ash { get; } = new(0.68f, 0.63f, 0.62f);

    /// <inheritdoc />
    public Texture2D Frame(string name)
        => Load($"res://Assets/Interface/Frames/{name}.png");

    /// <inheritdoc />
    public Texture2D Logo(string name)
        => Load($"res://Assets/Interface/Logo/{name}.png");

    /// <inheritdoc />
    public StyleBoxTexture Box(string name, Vector2 edge, Vector2 margin)
        => new()
        {
            Texture = Frame(name),
            TextureMarginLeft = edge.X,
            TextureMarginRight = edge.X,
            TextureMarginTop = edge.Y,
            TextureMarginBottom = edge.Y,
            ContentMarginLeft = margin.X,
            ContentMarginRight = margin.X,
            ContentMarginTop = margin.Y,
            ContentMarginBottom = margin.Y
        };

    /// <inheritdoc />
    public void Write(CanvasItem on, Font font, Vector2 at, string text, int size, Color color, HorizontalAlignment align = HorizontalAlignment.Left, float width = -1, int outline = 6)
    {
        if (outline > 0)
        {
            on.DrawStringOutline(font, at, text, align, width, size, outline, Ink with { A = color.A });
        }

        on.DrawString(font, at, text, align, width, size, color);
    }

    private Texture2D Load(string path)
    {
        if (!pictures.TryGetValue(path, out Texture2D? picture))
        {
            picture = ResourceLoader.Load<Texture2D>(path);
            pictures.Add(path, picture);
        }

        return picture;
    }

    private Theme Build()
    {
        Theme theme = new() { DefaultFont = Text, DefaultFontSize = 24 };
        Vector2 edge = new(27, 23);
        Vector2 margin = new(34, 6);

        foreach (string kind in new[] { "Button", "OptionButton" })
        {
            StyleBoxTexture calm = Box("Plate", edge, margin);
            calm.ModulateColor = new Color(0.62f, 0.6f, 0.66f);
            StyleBoxTexture dead = Box("Plate", edge, margin);
            dead.ModulateColor = new Color(0.4f, 0.38f, 0.42f, 0.55f);
            StyleBoxTexture pressed = Box("PlateHot", edge, margin);
            pressed.ModulateColor = new Color(1.25f, 1.1f, 1);
            theme.SetStylebox("normal", kind, calm);

            // The cursor comes to whatever the mouse passes over, and lights it up. What the keys have left again is calm, even if the mouse still rests on it.
            theme.SetStylebox("hover", kind, calm);
            theme.SetStylebox("focus", kind, Box("PlateHot", edge, margin));
            theme.SetStylebox("pressed", kind, pressed);
            theme.SetStylebox("hover_pressed", kind, pressed);
            theme.SetStylebox("disabled", kind, dead);
            theme.SetFont("font", kind, Bold);
            theme.SetFontSize("font_size", kind, 24);
            theme.SetColor("font_color", kind, Bone);
            theme.SetColor("font_hover_color", kind, Colors.White);
            theme.SetColor("font_focus_color", kind, Colors.White);
            theme.SetColor("font_pressed_color", kind, Colors.White);
            theme.SetColor("font_hover_pressed_color", kind, Colors.White);
            theme.SetColor("font_disabled_color", kind, Ash with { A = 0.5f });
            theme.SetColor("font_outline_color", kind, Ink);
            theme.SetConstant("outline_size", kind, 6);
        }

        theme.SetStylebox("panel", "PanelContainer", Box("Panel", new Vector2(64, 64), new Vector2(46, 42)));
        theme.SetStylebox("panel", "PopupMenu", Flat(Ink with { A = 0.98f }, Ember with { A = 0.7f }, 10));
        theme.SetStylebox("hover", "PopupMenu", Flat(new Color(0.42f, 0.12f, 0.05f), Ember, 4));
        theme.SetFontSize("font_size", "PopupMenu", 22);
        theme.SetColor("font_color", "PopupMenu", Bone);
        theme.SetColor("font_hover_color", "PopupMenu", Colors.White);
        StyleBoxTexture field = Box("Field", new Vector2(24, 24), new Vector2(20, 8));
        theme.SetStylebox("normal", "LineEdit", field);
        theme.SetStylebox("focus", "LineEdit", Line(Ember));
        theme.SetColor("font_color", "LineEdit", Bone);
        theme.SetColor("font_placeholder_color", "LineEdit", Ash with { A = 0.55f });
        theme.SetColor("caret_color", "LineEdit", Ember);
        theme.SetFontSize("font_size", "LineEdit", 28);
        theme.SetColor("font_color", "Label", Bone);
        theme.SetColor("font_outline_color", "Label", Ink);
        theme.SetConstant("outline_size", "Label", 5);
        theme.SetStylebox("slider", "HSlider", Flat(new Color(0.02f, 0.012f, 0.016f), new Color(0.45f, 0.44f, 0.5f), 5, 2));
        theme.SetStylebox("grabber_area", "HSlider", Flat(new Color(0.75f, 0.24f, 0.07f), new Color(0.95f, 0.55f, 0.2f), 5, 2));
        theme.SetStylebox("grabber_area_highlight", "HSlider", Flat(new Color(0.95f, 0.36f, 0.1f), new Color(1, 0.75f, 0.35f), 5, 2));
        theme.SetStylebox("focus", "HSlider", Line(Ember));
        return theme;
    }

    private StyleBoxFlat Flat(Color fill, Color border, int margin, int width = 2)
    {
        StyleBoxFlat box = new() { BgColor = fill, BorderColor = border };
        box.SetBorderWidthAll(width);
        box.SetCornerRadiusAll(4);
        box.SetContentMarginAll(margin);
        return box;
    }

    private StyleBoxFlat Line(Color color)
    {
        StyleBoxFlat box = new() { DrawCenter = false, BorderColor = color, ExpandMarginLeft = 4, ExpandMarginRight = 4, ExpandMarginTop = 3, ExpandMarginBottom = 3 };
        box.SetBorderWidthAll(2);
        box.SetCornerRadiusAll(6);
        return box;
    }
}
