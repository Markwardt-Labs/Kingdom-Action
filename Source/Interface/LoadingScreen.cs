namespace Markwardt.MaximumMight;

/// <summary>What is seen while models are loaded: the logo, a bar and a few words.</summary>
internal sealed partial class LoadingScreen : Control
{
    /// <summary>Builds the screen.</summary>
    /// <param name="bench">What the parts of menus are made with.</param>
    /// <param name="progress">Tells how much has been loaded, from zero to one.</param>
    /// <param name="words">What is written under the bar.</param>
    public LoadingScreen(Workbench bench, Func<float> progress, string words)
    {
        ui = bench.Ui;
        this.progress = progress;
        this.words = words;
        SetAnchorsAndOffsetsPreset(LayoutPreset.FullRect);
        TextureRect logo = bench.Emblem("TitleSword", 900);
        AddChild(logo);
        logo.SetAnchorsAndOffsetsPreset(LayoutPreset.Center, LayoutPresetMode.KeepSize);
        logo.OffsetTop -= 20;
        logo.OffsetBottom -= 20;
    }

    private readonly IUiKit ui;
    private readonly Func<float> progress;
    private readonly string words;
    private float shown;
    private bool isDone;

    /// <summary>Everything has been loaded.</summary>
    public event Action? Loaded;

    /// <summary>What still has to be done once everything is loaded, or null: how much of that is done, from zero to one. It gets the last quarter of the bar, for a full bar that goes on waiting looks like a crash.</summary>
    public Func<float>? Rest { get; set; }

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
        Vector2 middle = Size * 0.5f;
        Rect2 bar = new(middle + new Vector2(-230, 210), new Vector2(460, 14));
        DrawRect(bar, new Color(0.07f, 0.045f, 0.05f));
        float full = Rest is { } rest ? (shown * 0.75f) + (rest() * 0.25f) : shown;
        DrawRect(new Rect2(bar.Position + new Vector2(2, 2), new Vector2((bar.Size.X - 4) * full, bar.Size.Y - 4)), ui.Ember);
        DrawRect(bar, new Color(0.6f, 0.58f, 0.64f), false, 2);
        ui.Write(this, ui.Text, middle + new Vector2(-600, 266), words, 24, ui.Ash, HorizontalAlignment.Center, 1200);
    }
}
