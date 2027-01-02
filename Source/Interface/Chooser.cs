namespace Markwardt.MaximumMight;

/// <summary>One of a few words, changed with the arrows at its sides or with left and right.</summary>
internal sealed partial class Chooser : Control
{
    /// <summary>Builds it.</summary>
    /// <param name="bench">Makes the parts of menus.</param>
    /// <param name="choices">The words.</param>
    /// <param name="now">Which of them is chosen at first.</param>
    /// <param name="set">What to do when another one is chosen.</param>
    public Chooser(Workbench bench, IReadOnlyList<string> choices, int now, Action<int> set)
    {
        this.bench = bench;
        this.choices = choices;
        this.set = set;
        chosen = now;
        FocusMode = FocusModeEnum.All;
        FocusEntered += () =>
        {
            bench.Sounds.Play(Noise.UiMove);
            QueueRedraw();
        };
        FocusExited += () =>
        {
            push.Forget();
            QueueRedraw();
        };
        MouseEntered += () => GrabFocus();
    }

    private readonly Workbench bench;
    private readonly StickPush push = new();
    private readonly IReadOnlyList<string> choices;
    private readonly Action<int> set;
    private int chosen;

    /// <inheritdoc />
    public override void _GuiInput(InputEvent @event)
    {
        if (push.IsHeld(@event))
        {
            AcceptEvent();
            return;
        }

        int way = @event switch
        {
            _ when @event.IsActionPressed("ui_right", true) || @event.IsActionPressed("ui_accept") => 1,
            _ when @event.IsActionPressed("ui_left", true) => -1,
            InputEventMouseButton { Pressed: true, ButtonIndex: MouseButton.Left } click => click.Position.X < Size.X * 0.5f ? -1 : 1,
            _ => 0
        };

        if (way != 0)
        {
            chosen = Mathf.PosMod(chosen + way, choices.Count);
            set(chosen);
            bench.Sounds.Play(Noise.UiAccept);
            QueueRedraw();
            AcceptEvent();
        }
    }

    /// <inheritdoc />
    public override void _Draw()
    {
        IUiKit ui = bench.Ui;
        bool isHot = HasFocus();
        DrawStyleBox(ui.Box("Field", new Vector2(24, 24), Vector2.Zero), new Rect2(Vector2.Zero, Size));
        Color arrow = isHot ? ui.Ember : ui.Ash;
        float middle = Size.Y * 0.5f;
        DrawColoredPolygon([new(16, middle), new(28, middle - 10), new(28, middle + 10)], arrow);
        DrawColoredPolygon([new(Size.X - 16, middle), new(Size.X - 28, middle - 10), new(Size.X - 28, middle + 10)], arrow);
        ui.Write(this, ui.Bold, new Vector2(0, middle + 8), choices[chosen], 22, isHot ? Colors.White : ui.Bone, HorizontalAlignment.Center, Size.X);
    }
}
