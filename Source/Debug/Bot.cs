#if DEBUG
namespace Markwardt.KingdomAction;

/// <summary>Plays by itself: goes from place to place, and fights whoever is in the way.</summary>
internal sealed class Bot : IPilot
{
    private readonly Queue<Vector3> goals = [];
    private double strikeAt;
    private int count;

    /// <summary>Whether it fights.</summary>
    public bool IsFighting { get; set; } = true;

    /// <summary>Sends it to more places.</summary>
    /// <param name="places">The places, in their order.</param>
    public void Go(params Vector3[] places)
        => places.ToList().ForEach(goals.Enqueue);

    /// <inheritdoc />
    public Intent Read(World world)
    {
        Hero hero = world.Hero;
        Foe? foe = IsFighting ? world.Foes.Where(foe => foe.IsAlive && foe.State != FoeState.Idle).MinBy(foe => foe.WayTo(hero.GlobalPosition).Length()) : null;

        if (foe is not null)
        {
            Vector3 way = hero.WayTo(foe.GlobalPosition);
            bool isNear = way.Length() < 2.4f;
            bool isThreat = foe.State == FoeState.Attack && way.Length() < 3 && !hero.IsChampion;
            bool isTime = isNear && !isThreat && world.Clock.Now > strikeAt;

            if (isTime)
            {
                strikeAt = world.Clock.Now + (hero.IsChampion ? 0.12 : 0.6);
                count++;
            }

            return new Intent { Move = isNear ? Vector3.Zero : way.Normalized(), Light = isTime && count % 4 != 0, Heavy = isTime && count % 4 == 0, IsBlock = isThreat, Dodge = false };
        }

        if (goals.TryPeek(out Vector3 goal))
        {
            Vector3 way = hero.WayTo(goal);

            if (way.Length() < 0.7f)
            {
                goals.Dequeue();
            }

            return new Intent { Move = way.Normalized() };
        }

        return default;
    }

    /// <inheritdoc />
    public void Look(World world, float delta)
    {
    }
}
#endif
