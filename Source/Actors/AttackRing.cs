namespace Markwardt.MaximumMight;

/// <summary>Sees to it that only a few of a crowd strike at the same time.</summary>
/// <param name="most">How many may strike at once.</param>
internal sealed class AttackRing(int most)
{
    private readonly Dictionary<Actor, double> turns = [];
    private double last = -10;

    /// <summary>How many may strike at once.</summary>
    public int Most { get; set; } = most;

    /// <summary>The seconds that lie at least between the beginnings of two blows, or nobody could answer both.</summary>
    public double Apart { get; set; } = 0.35;

    /// <summary>Asks to strike.</summary>
    /// <param name="who">Who asks.</param>
    /// <param name="now">What time it is.</param>
    /// <returns>Whether they may.</returns>
    public bool Ask(Actor who, double now)
    {
        foreach (Actor old in turns.Where(turn => !turn.Key.IsAlive || now - turn.Value > 6).Select(turn => turn.Key).ToArray())
        {
            turns.Remove(old);
        }

        if (turns.ContainsKey(who) || turns.Count >= Most || now - last < Apart)
        {
            return turns.ContainsKey(who);
        }

        turns.Add(who, now);
        last = now;
        return true;
    }

    /// <summary>Gives the turn back.</summary>
    /// <param name="who">Who has struck.</param>
    public void Leave(Actor who)
        => turns.Remove(who);
}
