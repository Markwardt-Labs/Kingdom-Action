namespace Markwardt.KingdomAction;

/// <summary>The bars above and below the picture while a scene plays, with the way to leave it.</summary>
/// <param name="kit">Everything the screens share.</param>
internal sealed partial class BarsPanel(GameKit kit) : Control
{
    private readonly KeyCap cap = new(kit.Ui);
    private float share;
    private float note;

    /// <summary>Whether they are there.</summary>
    public bool IsClosed { get; set; }

    /// <summary>How long the button that leaves the scene has been held, from zero to one.</summary>
    public float Held { get; set; }

    /// <summary>How tall each of them is now.</summary>
    public float Tall => Size.Y * 0.105f * share * share * (3 - (2 * share));

    /// <summary>Lets the way to leave the scene be seen for a while.</summary>
    public void Remind()
        => note = 2.4f;

    /// <summary>Has them there or gone at once.</summary>
    public void Settle()
        => share = IsClosed ? 1 : 0;

    /// <summary>Lets time pass.</summary>
    /// <param name="delta">The seconds.</param>
    public void Advance(float delta)
    {
        share = Mathf.MoveToward(share, IsClosed ? 1 : 0, delta * 2.2f);
        note = Held > 0 ? 1 : MathF.Max(0, note - delta);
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
        float alpha = Math.Clamp(note * 2.5f, 0, 1) * share;

        if (alpha <= 0)
        {
            return;
        }

        string what = "Hold to skip";
        string key = kit.Keys.Cap(kit.Keys.Next);
        float tall = 30;
        float words = kit.Ui.Text.GetStringSize(what, HorizontalAlignment.Left, -1, 21).X;
        float wide = cap.WidthOf(key, tall) + 10 + words;
        Vector2 at = new(Size.X - wide - 40, Size.Y - (Tall * 0.5f) - (tall * 0.5f));
        float key1 = cap.Draw(this, at, key, tall, kit.Keys.IsPad, alpha);
        kit.Ui.Write(this, kit.Ui.Text, at + new Vector2(key1 + 10, 22), what, 21, kit.Ui.Bone with { A = alpha });

        if (Held > 0)
        {
            DrawRect(new Rect2(at + new Vector2(0, tall + 5), new Vector2(wide * Held, 3)), kit.Ui.Ember);
        }
    }
}
