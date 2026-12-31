namespace Markwardt.MaximumMight;

/// <summary>The one picture of the hero at the campfire, taken by a camera that stands quite still: he faces it, with the burning capital behind him. It is what is seen behind the main menu and while he is made, and where his story begins.</summary>
internal sealed class Portrait
{
    // The way the capital lies from the fire, and to the left of that.
    private readonly Vector3 view = new(MathF.Cos(Mathf.DegToRad(Capital.View)), 0, MathF.Sin(Mathf.DegToRad(Capital.View)));
    private readonly Vector3 aside = new(MathF.Sin(Mathf.DegToRad(Capital.View)), 0, -MathF.Cos(Mathf.DegToRad(Capital.View)));

    // From the camera to him, a little to the right of the way to the capital.
    private readonly Vector3 toward = new(MathF.Cos(Mathf.DegToRad(Capital.View + 5)), 0, MathF.Sin(Mathf.DegToRad(Capital.View + 5)));

    private readonly float far = 3.0f;
    private readonly float fov = 42;

    /// <summary>The picture itself.</summary>
    /// <param name="seat">Where he sits.</param>
    /// <returns>A picture in which nothing of the camera moves.</returns>
    public Shot Still(Vector3 seat)
    {
        Vector3 from = seat - (toward * far) + new Vector3(0, 1.6f, 0);

        // He stands to the right of the middle, since what the player chooses from is on the left.
        Vector3 at = (from + (toward.Rotated(Vector3.Up, 0.23f) * far)) with { Y = seat.Y + 1.05f };
        return new Shot(from, at) { Fov = fov, Sway = 0 };
    }

    /// <summary>Goes forward past his shoulder until the capital is all there is ahead.</summary>
    /// <param name="seat">Where he sits.</param>
    /// <param name="seconds">How long it takes.</param>
    /// <returns>The way there.</returns>
    public Shot Past(Vector3 seat, float seconds)
    {
        Shot beyond = Beyond(seat);
        return Still(seat) with { To = beyond.From, AtEnd = beyond.At, Seconds = seconds };
    }

    /// <summary>Comes back past his shoulder, without ever turning around.</summary>
    /// <param name="seat">Where he sits.</param>
    /// <param name="seconds">How long it takes.</param>
    /// <returns>The way back.</returns>
    public Shot Back(Vector3 seat, float seconds)
    {
        Shot still = Still(seat);
        return Beyond(seat) with { To = still.From, AtEnd = still.At, Seconds = seconds };
    }

    /// <summary>The picture from just past him, of what is behind his back.</summary>
    /// <param name="seat">Where he sits.</param>
    /// <returns>A picture that stays.</returns>
    public Shot Beyond(Vector3 seat)
        => new(seat + (view * 2.5f) + (aside * 1.2f) + new Vector3(0, 1.9f, 0), seat + (view * 12) + new Vector3(0, 1.0f, 0)) { Fov = fov };
}
