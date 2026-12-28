namespace Markwardt.KingdomAction;

/// <summary>Brings a minion back to its prey when it has lost sight of it and gets nowhere, such as behind the wall of a stair it has backed down from.</summary>
/// <param name="world">The world it is in.</param>
internal sealed class Scent(World world)
{
    private Vector3? home;
    private Vector3 seenFrom;
    private float lookIn;
    private float blindFor;
    private float stillFor;
    private bool isReturning;

    /// <summary>Finds out whether it has to go somewhere else than straight to its prey.</summary>
    /// <param name="foe">The minion.</param>
    /// <param name="prey">Whom it hunts.</param>
    /// <param name="step">The seconds that pass.</param>
    /// <returns>Where it has to go first, or null.</returns>
    public Vector3? Follow(Foe foe, Actor prey, float step)
    {
        if (home is null)
        {
            home = foe.GlobalPosition;
            seenFrom = foe.GlobalPosition;
        }

        lookIn -= step;
        blindFor += step;
        stillFor = foe.Pace < 0.5f ? stillFor + step : 0;

        if (lookIn <= 0)
        {
            lookIn = 0.25f;

            if (world.Sees(foe, prey))
            {
                seenFrom = foe.GlobalPosition;
                blindFor = 0;
                isReturning = false;
                return null;
            }
        }

        // A fight can wait for its death, so it must never stay where nobody finds it.
        if (blindFor > 10 && prey.GlobalPosition.DistanceTo(home.Value) > 5 && !world.IsShown(foe.Middle) && !world.IsShown(home.Value + Vector3.Up))
        {
            foe.Put(home.Value, foe.Yaw);
            seenFrom = home.Value;
            blindFor = 0;
            isReturning = false;
            return null;
        }

        isReturning = isReturning ? foe.WayTo(seenFrom).Length() > 0.5f : blindFor > 1.5f && stillFor > 0.8f;
        return isReturning ? seenFrom : null;
    }
}
