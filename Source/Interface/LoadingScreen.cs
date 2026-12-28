namespace Markwardt.KingdomAction;

/// <summary>What is seen while models are loaded: the title, a bar and a few words.</summary>
internal sealed partial class LoadingScreen : Control
{
    /// <summary>Builds the screen.</summary>
    /// <param name="ui">The fonts and colors.</param>
    /// <param name="progress">Tells how much has been loaded, from zero to one.</param>
    /// <param name="words">What is written under the bar.</param>
    public LoadingScreen(IUiKit ui, Func<float> progress, string words)
    {
        this.ui = ui;
        this.progress = progress;
        this.words = words;
        SetAnchorsAndOffsetsPreset(LayoutPreset.FullRect);
        logo = ResourceLoader.Load<Texture2D>("res://Assets/Interface/Logo.png");
    }

    private readonly IUiKit ui;
    private readonly Func<float> progress;
    private readonly string words;
    private readonly Texture2D logo;
    private float shown;
    private bool isDone;

    /// <summary>Everything has been loaded.</summary>
    public event Action? Loaded;

    /// <inheritdoc />
    public override void _Process(double delta)
    {
        float now = progress();
        shown = Mathf.MoveToward(shown, now, (float)delta * 1.8f);
        QueueRedraw();

        if (!isDone && now >= 1 && shown >= 1)
        {
            isDone = true;
            Loaded?.Invoke();
        }
    }

    /// <inheritdoc />
    public override void _Draw()
    {
        DrawRect(new Rect2(Vector2.Zero, Size), new Color(0.012f, 0.008f, 0.012f));
        float wide = MathF.Min(Size.X * 0.46f, 760);
        float tall = wide * logo.GetHeight() / logo.GetWidth();
        Vector2 middle = Size * 0.5f;
        DrawTextureRect(logo, new Rect2(middle - new Vector2(wide * 0.5f, (tall * 0.5f) + 60), new Vector2(wide, tall)), false);
        Rect2 bar = new(middle + new Vector2(-230, 210), new Vector2(460, 14));
        DrawRect(bar, new Color(0.07f, 0.045f, 0.05f));
        DrawRect(new Rect2(bar.Position + new Vector2(2, 2), new Vector2((bar.Size.X - 4) * shown, bar.Size.Y - 4)), ui.Ember);
        DrawRect(bar, new Color(0.6f, 0.58f, 0.64f), false, 2);
        ui.Write(this, ui.Text, middle + new Vector2(-600, 266), words, 24, ui.Ash, HorizontalAlignment.Center, 1200);
    }
}
