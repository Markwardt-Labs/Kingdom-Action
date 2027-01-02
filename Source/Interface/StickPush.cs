namespace Markwardt.MaximumMight;

/// <summary>Tells one push of a stick to the side from the many events it comes in.</summary>
internal sealed class StickPush
{
    private int side;

    /// <summary>Hears what happens, and tells whether it is nothing but a push that goes on.</summary>
    /// <param name="input">What happens.</param>
    /// <returns>Whether the stick is only held where it was, so that nothing is to follow.</returns>
    public bool IsHeld(InputEvent input)
    {
        if (input is not InputEventJoypadMotion { Axis: JoyAxis.LeftX })
        {
            return false;
        }

        int now = input.IsActionPressed("ui_right") ? 1 : input.IsActionPressed("ui_left") ? -1 : 0;
        bool isSame = now == side;
        side = now;
        return isSame;
    }

    /// <summary>Forgets where the stick was.</summary>
    public void Forget()
        => side = 0;
}
