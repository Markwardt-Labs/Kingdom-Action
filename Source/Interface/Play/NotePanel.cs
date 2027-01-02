namespace Markwardt.MaximumMight;

/// <summary>Names the place the hero has come to, and tells when the game has been saved.</summary>
/// <param name="kit">Everything the screens share.</param>
internal sealed partial class NotePanel(GameKit kit) : Control
{
    private readonly float length = 4.6f;
    private string title = "";
    private float titled = -1;
    private float saved = -1;
    private float clock;
    private bool isKept = true;

    /// <summary>Whether anything may be shown. What has hardly been told when it ends is told again from the beginning afterwards.</summary>
    public bool IsOn { get; set; } = true;

    /// <summary>The name that is being shown, or null.</summary>
    public string? Shown => titled >= 0 ? title : null;

    /// <summary>Where the name is shown, or null if there is none.</summary>
    public Rect2? Place => Shown is null || !IsOn ? null : new Rect2(new Vector2((Size.X - Wide) * 0.5f, (Size.Y * 0.2f) - 52), new Vector2(Wide, 88));

    /// <summary>What is told about the saving of the game, or null.</summary>
    public string? Told => saved < 0 ? null : isKept ? "Game saved" : "Could not save. Is the disk full?";

    private float Wide => kit.Ui.Title.GetStringSize(title, HorizontalAlignment.Left, -1, 58).X + 20;

    /// <summary>Names a place.</summary>
    /// <param name="name">Its name.</param>
    public void Title(string name)
    {
        title = name;
        titled = 0;
    }

    /// <summary>Tells that the game has been saved, or that it could not be.</summary>
    /// <param name="isKept">Whether it has been saved.</param>
    public void Save(bool isKept)
    {
        saved = 0;
        this.isKept = isKept;
    }

    /// <summary>Lets time pass.</summary>
    /// <param name="delta">The seconds.</param>
    public void Advance(float delta)
    {
        clock += delta;
        Visible = IsOn;

        if (!IsOn)
        {
            titled = titled > 0.7f ? -1 : MathF.Min(titled, 0);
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

        if (Told is { } told)
        {
            float alpha = Math.Clamp(MathF.Min(saved * 4, (3 - saved) * 1.6f), 0, 1);
            int letters = (int)MathF.Round(23 * kit.Settings.TextSize);
            Vector2 at = new(Size.X - kit.Ui.Text.GetStringSize(told, HorizontalAlignment.Left, -1, letters).X - 76, 44);

            // A small flame, since fires are where the game is saved later on.
            for (int layer = 0; layer < 2; layer++)
            {
                float size = layer == 0 ? 13 : 7;
                Color color = layer == 0 ? kit.Ui.Ember : kit.Ui.Gold;
                float bend = MathF.Sin((clock * 9) + layer) * 2;
                DrawPolygon([at + new Vector2(-size * 0.62f, size * 0.55f), at + new Vector2(-size * 0.5f, -size * 0.25f), at + new Vector2(bend, -size * 1.35f), at + new Vector2(size * 0.5f, -size * 0.25f), at + new Vector2(size * 0.62f, size * 0.55f), at + new Vector2(0, size)], [color with { A = alpha }]);
            }

            kit.Ui.Write(this, kit.Ui.Text, at + new Vector2(24, letters * 0.35f), told, letters, kit.Ui.Bone with { A = alpha });
        }
    }
}
