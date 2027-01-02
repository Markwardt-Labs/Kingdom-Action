namespace Markwardt.MaximumMight;

/// <summary>A line that tells which keys or buttons do what, for whatever the player uses.</summary>
/// <param name="ui">The fonts and colors.</param>
/// <param name="keys">The input actions.</param>
internal sealed partial class KeyHints(IUiKit ui, IInputBindings keys) : Control
{
    private IReadOnlyList<(StringName[] Board, StringName[] Pad, string What)> shown = [];

    /// <summary>Tells something.</summary>
    /// <param name="hints">For each thing: its keys, its buttons, and what they do. Each key is an action, or simply what is written on it.</param>
    public void Show(IReadOnlyList<(StringName[] Board, StringName[] Pad, string What)> hints)
    {
        shown = hints;
        QueueRedraw();
    }

    /// <inheritdoc />
    public override void _EnterTree()
    {
        MouseFilter = MouseFilterEnum.Ignore;
        keys.Switched += QueueRedraw;
    }

    /// <inheritdoc />
    public override void _ExitTree()
        => keys.Switched -= QueueRedraw;

    /// <inheritdoc />
    public override void _Draw()
    {
        float at = 0;
        KeyCap cap = new(ui);

        foreach ((StringName[] board, StringName[] pad, string what) in shown)
        {
            foreach (StringName key in keys.IsPad ? pad : board)
            {
                string name = InputMap.HasAction(key) ? keys.Cap(key) : key.ToString();
                at += cap.Draw(this, new Vector2(at, (Size.Y - 32) * 0.5f), name, 32, keys.IsPad) + 5;
            }

            ui.Write(this, ui.Text, new Vector2(at + 4, (Size.Y * 0.5f) + 8), what, 21, ui.Bone);
            at += ui.Text.GetStringSize(what, HorizontalAlignment.Left, -1, 21).X + 30;
        }
    }
}
