namespace Markwardt.MaximumMight;

/// <summary>Brings a minion back that has got somewhere no way leads out of. A fight can wait for its death, so it must never stay where nobody finds it.</summary>
/// <param name="world">The world it is in.</param>
internal sealed class Scent(World world)
{
    private Vector3? home;
    private float lookIn;
    private float blindFor;

    /// <summary>Lets a minion that has seen nothing of its prey for long, and gets nowhere, turn up again where its hunt began, unseen.</summary>
    /// <param name="foe">The minion.</param>
    /// <param name="prey">Whom it hunts.</param>
    /// <param name="step">The seconds that pass.</param>
    /// <returns>Whether it has been brought back just now.</returns>
    public bool HasGone(Foe foe, Actor prey, float step)
    {
        home ??= foe.GlobalPosition;
        lookIn -= step;
        blindFor = foe.Pace < 1 ? blindFor + step : MathF.Max(0, blindFor - step);

        if (lookIn <= 0)
        {
            lookIn = 0.25f;
            blindFor = world.Sees(foe, prey) ? 0 : blindFor;
        }

        if (blindFor < 6 || prey.GlobalPosition.DistanceTo(home.Value) < 5 || world.IsWatched(foe.GlobalPosition) || world.IsWatched(home.Value))
        {
            return false;
        }

        foe.Put(home.Value, foe.Yaw);
        blindFor = 0;
        return true;
    }
}
