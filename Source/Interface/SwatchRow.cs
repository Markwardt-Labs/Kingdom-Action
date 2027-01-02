namespace Markwardt.MaximumMight;

/// <summary>A row of colors, one of which is worn. The keys move along it.</summary>
internal sealed partial class SwatchRow : Control
{
    /// <summary>Builds the row.</summary>
    /// <param name="bench">Makes the parts of menus.</param>
    /// <param name="swatches">The colors.</param>
    /// <param name="chosen">Which of them is worn at first.</param>
    public SwatchRow(Workbench bench, IReadOnlyList<Swatch> swatches, int chosen)
    {
        this.bench = bench;
        this.swatches = swatches;
        Chosen = chosen;
        FocusMode = FocusModeEnum.All;
        CustomMinimumSize = new Vector2((swatches.Count * step) + 8, 54);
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
    }

    private readonly Workbench bench;
    private readonly StickPush push = new();
    private readonly IReadOnlyList<Swatch> swatches;
    private readonly float step = 50;

    /// <summary>Another color has been chosen.</summary>
    public event Action<int>? Picked;

    /// <summary>Which color is worn.</summary>
    public int Chosen { get; private set; }

    /// <summary>Chooses a color.</summary>
    /// <param name="index">Which one.</param>
    public void Pick(int index)
    {
        if (index != Chosen)
        {
            Chosen = index;
            Picked?.Invoke(index);
            QueueRedraw();
        }
    }

    /// <inheritdoc />
    public override void _GuiInput(InputEvent @event)
    {
        if (push.IsHeld(@event))
        {
            AcceptEvent();
            return;
        }

        int way = @event.IsActionPressed("ui_right", true) ? 1 : @event.IsActionPressed("ui_left", true) ? -1 : 0;

        if (way != 0)
        {
            bench.Sounds.Play(Noise.UiMove);
            Pick(Mathf.PosMod(Chosen + way, swatches.Count));
            AcceptEvent();
        }
        else if (@event is InputEventMouseButton { Pressed: true, ButtonIndex: MouseButton.Left } click)
        {
            int index = (int)(click.Position.X / step);

            if (index >= 0 && index < swatches.Count)
            {
                GrabFocus();
                bench.Sounds.Play(Noise.UiAccept);
                Pick(index);
                AcceptEvent();
            }
        }
    }

    /// <inheritdoc />
    public override void _Draw()
    {
        for (int index = 0; index < swatches.Count; index++)
        {
            Vector2 middle = new((index * step) + (step * 0.5f), Size.Y * 0.5f);
            bool isChosen = index == Chosen;
            float radius = isChosen ? 20 : 16;
            Color color = swatches[index].Color;
            DrawCircle(middle + new Vector2(0, 2), radius + 4, new Color(0, 0, 0, 0.55f), true, -1, true);
            DrawCircle(middle, radius + 3, isChosen ? HasFocus() ? bench.Ui.Ember : bench.Ui.Gold : new Color(0.5f, 0.49f, 0.55f), true, -1, true);
            DrawCircle(middle, radius, color, true, -1, true);
            DrawCircle(middle - new Vector2(radius * 0.32f, radius * 0.36f), radius * 0.28f, color.Lightened(0.45f) with { A = 0.7f }, true, -1, true);
        }
    }
}
