namespace Markwardt.KingdomAction;

/// <summary>A black sheet over everything, for going from one screen to another.</summary>
internal sealed partial class Veil : CanvasLayer
{
    /// <summary>Hangs the sheet up, closed.</summary>
    public Veil()
    {
        Layer = 100;
        ProcessMode = ProcessModeEnum.Always;
        sheet = new ColorRect { Color = Colors.Black, MouseFilter = Control.MouseFilterEnum.Ignore };
        AddChild(sheet);
        sheet.SetAnchorsAndOffsetsPreset(Control.LayoutPreset.FullRect);
    }

    private readonly ColorRect sheet;
    private Action? closed;
    private float speed = 2.5f;
    private bool isClosing;

    /// <summary>How much of what lies behind it can be seen, from zero to one.</summary>
    public float Openness { get; private set; }

    /// <summary>Whether the sheet is being drawn over the screen, so that nothing else should be chosen.</summary>
    public bool IsClosing => isClosing;

    /// <summary>Draws the sheet over the screen.</summary>
    /// <param name="done">What to do once nothing can be seen any more.</param>
    /// <param name="seconds">How long it takes.</param>
    public void Close(Action done, float seconds = 0.4f)
    {
        closed = done;
        isClosing = true;
        speed = 1 / seconds;
    }

    /// <summary>Draws the sheet away.</summary>
    /// <param name="seconds">How long it takes.</param>
    public void Open(float seconds = 0.6f)
    {
        isClosing = false;
        speed = 1 / seconds;
    }

    /// <inheritdoc />
    public override void _Process(double delta)
    {
        // What was loaded a moment ago makes the first picture late, which is no reason to skip the way there.
        Openness = Mathf.MoveToward(Openness, isClosing ? 0 : 1, MathF.Min((float)delta, 0.05f) * speed);
        sheet.Color = new Color(0, 0, 0, 1 - (Openness * Openness * (3 - (2 * Openness))));
        sheet.Visible = Openness < 1;

        if (isClosing && Openness <= 0 && closed is { } done)
        {
            closed = null;
            done();
        }
    }
}
