namespace Markwardt.MaximumMight;

/// <summary>The squad going somewhere on foot, one behind the other, with the hero free to come after them. They jog as fast as he does. When he falls too far behind, they stop and wait, and when he gets in front, they hurry to be ahead of him again.</summary>
internal sealed class March
{
    /// <summary>Lines the squad up. Whoever is some way along already goes on from there.</summary>
    /// <param name="world">The world.</param>
    /// <param name="way">The way they go, from where they are to where it ends.</param>
    /// <param name="party">Who goes, the leader first: each with how far to the side of the way they keep, and where they stop in the end.</param>
    public March(World world, IReadOnlyList<Vector3> way, IEnumerable<(Comrade Who, float Aside, Vector3 End)> party)
    {
        this.world = world;
        this.way = way;
        walkers = [.. party.Select(each => new Marcher(each.Who, each.Aside, each.End))];

        foreach (Marcher walker in walkers)
        {
            float gone = Along(walker.Who.GlobalPosition);
            walker.Next = Enumerable.Range(0, way.Count).First(index => index == way.Count - 1 || Along(way[index]) >= gone);
        }
    }

    private readonly World world;
    private readonly IReadOnlyList<Vector3> way;
    private readonly List<Marcher> walkers;
    private readonly float haste = 1.35f;
    private readonly float gap = 1;
    private readonly float turn = 0.9f;
    private readonly float front = 7;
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
            who.Gaze = IsWaiting || walker.IsThere ? world.Hero.GlobalPosition : null;
            float speed = IsWaiting || walker.IsThere ? 0 : world.Hero.JogSpeed * (before is null ? IsPassed(walker) ? haste : 1 : Room(before, walker));

            if (speed < 1)
            {
                who.Stay();
            }
            else
            {
                Go(walker, speed);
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

    private void Go(Marcher walker, float speed)
    {
        Comrade who = walker.Who;
        bool isTurning = false;

        // They turn to the next place a little before they are at this one, so that nobody stops at every bend.
        while (walker.Next < way.Count && who.WayTo(Beside(walker.Next, walker.Aside)).Length() < turn)
        {
            walker.Next++;
            isTurning = true;
        }

        if (walker.Next == way.Count && who.WayTo(walker.End).Length() < 0.5f)
        {
            walker.IsThere = true;
            who.Stay();
        }
        else if (isTurning || who.Errand is null)
        {
            who.Send(walker.Next < way.Count ? Beside(walker.Next, walker.Aside) : walker.End, speed);
        }
        else
        {
            who.Errand.Speed = speed;
        }
    }

    // How much of their speed they need: nobody treads on the heels of the one in front, nor falls behind, for as long as that one is still on the way.
    private float Room(Marcher before, Marcher walker)
        => before.Next < way.Count
            ? Math.Clamp(((Along(before.Who.GlobalPosition) - Along(walker.Who.GlobalPosition)) / gap) - 0.5f, 0, haste)
            : IsPassed(walker) ? haste : 1;

    // Whether the hero has got in front of one of them, or too near to the leader for the others to be between them. Past the last place of the way, what counts is who is nearer to where that one stops.
    private bool IsPassed(Marcher walker)
        => walker.Next < way.Count
            ? Along(world.Hero.GlobalPosition) > Along(walker.Who.GlobalPosition) + (walker == walkers[0] ? -front : 1)
            : world.Hero.GlobalPosition.DistanceTo(walker.End) + 1 < walker.Who.GlobalPosition.DistanceTo(walker.End);

    private Vector3 Beside(int index, float aside)
    {
        Vector3 along = ((way[Math.Min(index + 1, way.Count - 1)] - way[Math.Max(index - 1, 0)]) with { Y = 0 }).Normalized();
        return way[index] + (new Vector3(-along.Z, 0, along.X) * aside);
    }
}
