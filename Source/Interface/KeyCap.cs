namespace Markwardt.KingdomAction;

/// <summary>Draws keys and buttons the way they look on what the player holds.</summary>
/// <param name="ui">The fonts and colors.</param>
internal sealed class KeyCap(IUiKit ui)
{
    private readonly Dictionary<string, Color> buttons = new()
    {
        ["A"] = new Color(0.36f, 0.68f, 0.3f),
        ["B"] = new Color(0.78f, 0.24f, 0.2f),
        ["X"] = new Color(0.24f, 0.45f, 0.82f),
        ["Y"] = new Color(0.86f, 0.66f, 0.2f)
    };

    /// <summary>Measures a key.</summary>
    /// <param name="name">What is written on it.</param>
    /// <param name="tall">How tall it is.</param>
    /// <returns>How wide it is.</returns>
    public float WidthOf(string name, float tall)
        => MathF.Max(tall, ui.Bold.GetStringSize(name, HorizontalAlignment.Left, -1, (int)(tall * 0.62f)).X + (tall * 0.6f));

    /// <summary>Draws a key.</summary>
    /// <param name="on">What to draw on.</param>
    /// <param name="at">Its upper left corner.</param>
    /// <param name="name">What is written on it.</param>
    /// <param name="tall">How tall it is.</param>
    /// <param name="isPad">Whether it is a button of a gamepad.</param>
    /// <param name="alpha">How much of it is to be seen.</param>
    /// <returns>How wide it is.</returns>
    public float Draw(CanvasItem on, Vector2 at, string name, float tall, bool isPad = false, float alpha = 1)
    {
        float wide = WidthOf(name, tall);
        int size = (int)(tall * 0.62f);

        if (isPad && buttons.TryGetValue(name, out Color color))
        {
            Vector2 middle = at + (Vector2.One * tall * 0.5f);
            on.DrawCircle(middle + new Vector2(0, 2), tall * 0.5f, new Color(0, 0, 0, 0.6f * alpha), true, -1, true);
            on.DrawCircle(middle, tall * 0.5f, new Color(0.13f, 0.12f, 0.14f, alpha), true, -1, true);
            on.DrawCircle(middle, tall * 0.42f, color with { A = alpha }, true, -1, true);
            ui.Write(on, ui.Bold, new Vector2(at.X, at.Y + (tall * 0.72f)), name, size, Colors.White with { A = alpha }, HorizontalAlignment.Center, tall, 4);
            return tall;
        }

        StyleBoxFlat box = new() { BgColor = new Color(0.86f, 0.84f, 0.82f, alpha), BorderColor = new Color(0.4f, 0.37f, 0.38f, alpha), BorderWidthBottom = 4, BorderWidthLeft = 1, BorderWidthRight = 1, BorderWidthTop = 1, ShadowColor = new Color(0, 0, 0, 0.5f * alpha), ShadowSize = 3 };
        box.SetCornerRadiusAll((int)(tall * 0.2f));
        on.DrawStyleBox(box, new Rect2(at, new Vector2(wide, tall)));
        ui.Write(on, ui.Bold, new Vector2(at.X, at.Y + (tall * 0.66f)), name, size, new Color(0.1f, 0.07f, 0.08f, alpha), HorizontalAlignment.Center, wide, 0);
        return wide;
    }
}
