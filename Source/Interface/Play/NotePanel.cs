namespace Markwardt.KingdomAction;

/// <summary>Names the place the hero has come to, and tells when the game has been saved.</summary>
/// <param name="kit">Everything the screens share.</param>
internal sealed partial class NotePanel(GameKit kit) : Control
{
    private readonly float length = 4.6f;
    private string title = "";
    private float titled = -1;
    private float saved = -1;
    private float clock;

    /// <summary>Whether anything may be shown. What is to be told waits until then.</summary>
    public bool IsOn { get; set; } = true;

    /// <summary>Names a place.</summary>
    /// <param name="name">Its name.</param>
    public void Title(string name)
    {
        title = name;
        titled = 0;
    }

    /// <summary>Tells that the game has been saved.</summary>
    public void Save()
        => saved = 0;

    /// <summary>Lets time pass.</summary>
    /// <param name="delta">The seconds.</param>
    public void Advance(float delta)
    {
        clock += delta;
        Visible = IsOn;

        if (!IsOn)
        {
            return;
        }

        titled = titled < 0 || titled > length ? -1 : titled + delta;
        saved = saved < 0 || saved > 3 ? -1 : saved + delta;
        QueueRedraw();
    }

    /// <inheritdoc />
    public override void _Ready()
        => MouseFilter = MouseFilterEnum.Ignore;

    /// <inheritdoc />
    public override void _Draw()
    {
        if (titled >= 0)
        {
            float alpha = Math.Clamp(MathF.Min(titled * 1.6f, (length - titled) * 1.4f), 0, 1);
            float half = 190 + (alpha * 90);
            Vector2 middle = new(Size.X * 0.5f, Size.Y * 0.2f);
            kit.Ui.Write(this, kit.Ui.Title, middle + new Vector2(-500, 0), title, 58, kit.Ui.Bone with { A = alpha }, HorizontalAlignment.Center, 1000, 14);
            Color line = kit.Ui.Ember with { A = alpha };
            Color none = line with { A = 0 };

            foreach (float side in new[] { -1f, 1 })
            {
                Vector2 near = middle + new Vector2(side * 14, 24);
                Vector2 far = middle + new Vector2(side * half, 24);
                DrawPolygon([near - new Vector2(0, 1.5f), far - new Vector2(0, 1.5f), far + new Vector2(0, 1.5f), near + new Vector2(0, 1.5f)], [line, none, none, line]);
            }

            Vector2 point = middle + new Vector2(0, 24);
            DrawPolygon([point - new Vector2(8, 0), point - new Vector2(0, 8), point + new Vector2(8, 0), point + new Vector2(0, 8)], [line]);
        }

        if (saved >= 0)
        {
            float alpha = Math.Clamp(MathF.Min(saved * 4, (3 - saved) * 1.6f), 0, 1);
            Vector2 at = new(Size.X - 188, 44);

            // A small flame, since fires are where the game is saved later on.
            for (int layer = 0; layer < 2; layer++)
            {
                float size = layer == 0 ? 13 : 7;
                Color color = layer == 0 ? kit.Ui.Ember : kit.Ui.Gold;
                float bend = MathF.Sin((clock * 9) + layer) * 2;
                DrawPolygon([at + new Vector2(-size * 0.62f, size * 0.55f), at + new Vector2(-size * 0.5f, -size * 0.25f), at + new Vector2(bend, -size * 1.35f), at + new Vector2(size * 0.5f, -size * 0.25f), at + new Vector2(size * 0.62f, size * 0.55f), at + new Vector2(0, size)], [color with { A = alpha }]);
            }

            kit.Ui.Write(this, kit.Ui.Text, at + new Vector2(24, 8), "Game saved", 23, kit.Ui.Bone with { A = alpha });
        }
    }
}
