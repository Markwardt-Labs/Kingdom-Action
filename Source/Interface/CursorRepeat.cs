namespace Markwardt.MaximumMight;

/// <summary>Lets the cursor of a menu go on up or down while the button or stick of a gamepad is held, as it does with a key.</summary>
/// <param name="keys">Tells whether a gamepad is used.</param>
internal sealed partial class CursorRepeat(IInputBindings keys) : Node
{
    private readonly double patience = 0.45;
    private readonly double pace = 0.1;
    private readonly StringName up = "ui_up";
    private readonly StringName down = "ui_down";
    private StringName? held;
    private double wait;

    /// <inheritdoc />
    public override void _Ready()
        => ProcessMode = ProcessModeEnum.Always;

    /// <inheritdoc />
    public override void _Process(double delta)
    {
        StringName? now = !keys.IsPad || GetViewport().GuiGetFocusOwner() is null ? null : Input.IsActionPressed(down) ? down : Input.IsActionPressed(up) ? up : null;

        if (now is null || now != held)
        {
            held = now;
            wait = patience;
            return;
        }

        wait -= delta;

        if (wait <= 0)
        {
            wait = pace;
            GetViewport().PushInput(new InputEventAction { Action = now, Pressed = true });
        }
    }
}
