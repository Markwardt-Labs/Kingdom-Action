namespace Markwardt.MaximumMight;

/// <summary>The bars above and below the picture while a scene plays, with the way to leave it and the words of whoever tells the story.</summary>
/// <param name="kit">Everything the screens share.</param>
internal sealed partial class BarsPanel(GameKit kit) : Control
{
    private readonly KeyCap cap = new(kit.Ui);
    private float share;
    private float note;
    private IReadOnlyList<string> caption = [];
    private float told;
    private float left;

    /// <summary>Whether they are there.</summary>
    public bool IsClosed { get; set; }

    /// <summary>How long the button that leaves the scene has been held, from zero to one.</summary>
    public float Held { get; set; }

    /// <summary>Whether what is told has been there for long enough.</summary>
    public bool IsTold => left <= 0;

    /// <summary>What is told now, one line after the other, or nothing.</summary>
    public IReadOnlyList<string> Told => caption;

    /// <summary>How far they have closed, from zero to one.</summary>
    public float Share => share * share * (3 - (2 * share));

    /// <summary>How the told text is broken into lines. Two of them always have room in the lower bar.</summary>
    public TextFlow Flow => new(kit.Ui.Bold, TextSize, 1100 + ((TextSize - 28) * 22));

    /// <summary>How tall each of them is now. A wide window needs less of them, or none, for the same picture.</summary>
    public float Tall => Size.Y * Math.Clamp((1 - (Size.X / Size.Y * 0.79f * 9 / 16)) * 0.5f, 0, 0.105f) * Share;

    private int TextSize => (int)MathF.Round(28 * MathF.Min(kit.Settings.TextSize, 1.3f));

    /// <summary>Lets the way to leave the scene be seen for a while.</summary>
    public void Remind()
        => note = 2.4f;

    /// <summary>Writes into the lower bar what the teller says.</summary>
    /// <param name="lines">The lines, at most two, or none to say nothing.</param>
    /// <param name="seconds">For how long.</param>
    public void Tell(IReadOnlyList<string> lines, float seconds)
    {
        caption = lines;
        told = 0;
        left = seconds;
    }

    /// <summary>Goes on from what is told, once it has been there long enough to be seen.</summary>
    public void Hasten()
        => left = told > 0.8f ? 0 : left;

    /// <summary>Has them there or gone at once.</summary>
    public void Settle()
        => share = IsClosed ? 1 : 0;

    /// <summary>Lets time pass.</summary>
    /// <param name="delta">The seconds.</param>
    public void Advance(float delta)
    {
        share = Mathf.MoveToward(share, IsClosed ? 1 : 0, delta * 2.2f);
        note = Held > 0 ? 1 : MathF.Max(0, note - delta);
        told += delta;
        left -= delta;
        QueueRedraw();
    }

    /// <inheritdoc />
    public override void _Ready()
        => MouseFilter = MouseFilterEnum.Ignore;

    /// <inheritdoc />
    public override void _Draw()
    {
        if (share <= 0)
        {
            return;
        }

        DrawRect(new Rect2(0, 0, Size.X, Tall), Colors.Black);
        DrawRect(new Rect2(0, Size.Y - Tall, Size.X, Tall), Colors.Black);
        float heard = caption.Count == 0 ? 0 : Math.Clamp(told * 2, 0, 1) * Math.Clamp(left * 2.5f, 0, 1) * share;
        float alpha = Math.Clamp(note * 2.5f, 0, 1) * share;
        float foot = MathF.Max(Tall, Size.Y * 0.105f);

        // Where the bar has no room for words, they stand on the picture itself.
        if (Tall < foot * 0.95f)
        {
            Color dark = Colors.Black with { A = MathF.Max(heard, alpha) * 0.8f };
            Color clear = Colors.Transparent;
            DrawPolygon([new(0, Size.Y - (foot * 1.8f)), new(Size.X, Size.Y - (foot * 1.8f)), new(Size.X, Size.Y - Tall), new(0, Size.Y - Tall)], [clear, clear, dark, dark]);
        }

        for (int line = 0; line < caption.Count; line++)
        {
            kit.Ui.Write(this, kit.Ui.Bold, new Vector2(0, Size.Y - (foot * 0.5f) + ((line - ((caption.Count - 1) * 0.5f)) * TextSize * 1.29f) + (TextSize * 0.36f)), caption[line], TextSize, kit.Ui.Bone with { A = heard }, HorizontalAlignment.Center, Size.X);
        }

        if (alpha <= 0)
        {
            return;
        }

        string what = "Hold to skip";
        string key = kit.Keys.Cap(kit.Keys.Next);
        float tall = 30;
        float words = kit.Ui.Text.GetStringSize(what, HorizontalAlignment.Left, -1, 21).X;
        float wide = cap.WidthOf(key, tall) + 10 + words;
        Vector2 at = new(Size.X - wide - 40, Size.Y - (foot * 0.5f) - (tall * 0.5f));

        // Long lines reach as far as this, and it goes above them.
        if (heard > 0 && (Size.X + caption.Max(Flow.WidthOf)) * 0.5f > at.X - 20)
        {
            at.Y = Size.Y - foot - tall - 16;
        }

        float key1 = cap.Draw(this, at, key, tall, kit.Keys.IsPad, alpha);
        kit.Ui.Write(this, kit.Ui.Text, at + new Vector2(key1 + 10, 22), what, 21, kit.Ui.Bone with { A = alpha });

        if (Held > 0)
        {
            DrawRect(new Rect2(at + new Vector2(0, tall + 5), new Vector2(wide * Held, 3)), kit.Ui.Ember);
        }
    }
}
