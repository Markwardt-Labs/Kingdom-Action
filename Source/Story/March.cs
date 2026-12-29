namespace Markwardt.MaximumMight;

/// <summary>The squad going somewhere on foot, one behind the other, with the hero free to come after them. When he falls too far behind, they stop and wait, and when he gets in front, they hurry after him.</summary>
internal sealed class March
{
    /// <summary>Lines the squad up.</summary>
    /// <param name="world">The world.</param>
    /// <param name="way">The way they go, from where they are to where it ends.</param>
    /// <param name="party">Who goes, the leader first: each with how far to the side of the way they keep, and where they stop in the end.</param>
    public March(World world, IReadOnlyList<Vector3> way, IEnumerable<(Comrade Who, float Aside, Vector3 End)> party)
    {
        this.world = world;
        this.way = way;
        walkers = [.. party.Select(each => new Marcher(each.Who, each.Aside, each.End))];
    }

    private readonly World world;
    private readonly IReadOnlyList<Vector3> way;
    private readonly List<Marcher> walkers;
    private readonly float speed = 2.3f;
    private readonly float hurry = 4.4f;
    private readonly float gap = 1.3f;
    private readonly float patience = 11;
    private readonly float relief = 6.5f;

    /// <summary>Whether they have stopped for the hero.</summary>
    public bool IsWaiting { get; private set; }

    /// <summary>Whether all of them have arrived.</summary>
    public bool IsOver => walkers.All(walker => walker.IsThere);

    /// <summary>Lets them go on, or wait.</summary>
    public void Advance()
    {
        float lead = walkers.Max(walker => Along(walker.Who.GlobalPosition));
        IsWaiting = !IsOver && lead - Along(world.Hero.GlobalPosition) > (IsWaiting ? relief : patience);
        Marcher? before = null;

        foreach (Marcher walker in walkers)
        {
            Comrade who = walker.Who;
            who.IsActing = true;
            who.Gaze = IsWaiting ? world.Hero.GlobalPosition : null;

            // Nobody treads on the heels of the one in front, for as long as that one is still on the way.
            if (IsWaiting || (before is { Next: var next } && next < way.Count && Along(before.Who.GlobalPosition) - Along(who.GlobalPosition) < gap))
            {
                who.Stay();
            }
            else if (who.Errand is null && !walker.IsThere)
            {
                Vector3 goal = walker.Next < way.Count ? Beside(walker.Next, walker.Aside) : walker.End;

                if (who.WayTo(goal).Length() > 0.5f)
                {
                    who.Send(goal, IsPassed(walker) ? hurry : speed);
                }
                else if (walker.Next < way.Count)
                {
                    walker.Next++;
                }
                else
                {
                    walker.IsThere = true;
                }
            }

            before = walker;
        }
    }

    /// <summary>Finds how far along the way a place is.</summary>
    /// <param name="place">The place.</param>
    /// <returns>The meters from the start of the way to the point of it that is nearest.</returns>
    public float Along(Vector3 place)
    {
        float walked = 0;
        float best = 0;
        float least = float.MaxValue;

        for (int index = 1; index < way.Count; index++)
        {
            Vector3 from = way[index - 1];
            Vector3 part = way[index] - from;
            float share = Math.Clamp((place - from).Dot(part) / part.LengthSquared(), 0, 1);
            float far = place.DistanceSquaredTo(from + (part * share));

            if (far < least)
            {
                (least, best) = (far, walked + (part.Length() * share));
            }

            walked += part.Length();
        }

        return best;
    }

    // Whether the hero has got in front of one of them. Past the last place of the way, what counts is who is nearer to where that one stops.
    private bool IsPassed(Marcher walker)
        => walker.Next < way.Count
            ? Along(world.Hero.GlobalPosition) > Along(walker.Who.GlobalPosition) + 1
            : world.Hero.GlobalPosition.DistanceTo(walker.End) + 1 < walker.Who.GlobalPosition.DistanceTo(walker.End);

    private Vector3 Beside(int index, float aside)
    {
        Vector3 along = ((way[Math.Min(index + 1, way.Count - 1)] - way[Math.Max(index - 1, 0)]) with { Y = 0 }).Normalized();
        return way[index] + (new Vector3(-along.Z, 0, along.X) * aside);
    }
}
