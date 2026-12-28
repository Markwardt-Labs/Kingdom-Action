namespace Markwardt.KingdomAction;

/// <summary>Steers the hero by whatever a test wants at the moment.</summary>
internal sealed class ScriptedPilot : IPilot
{
    private Intent next = new();

    /// <summary>What the hero does all the time.</summary>
    public Intent Held { get; set; } = new();

    /// <summary>Lets the hero do something once.</summary>
    /// <param name="what">What.</param>
    public void Tap(Intent what)
        => next = what;

    /// <inheritdoc />
    public Intent Read(World world)
    {
        Intent now = next == new Intent() ? Held : next;
        next = new Intent();
        return now;
    }

    /// <inheritdoc />
    public void Look(World world, float delta)
    {
    }
}
