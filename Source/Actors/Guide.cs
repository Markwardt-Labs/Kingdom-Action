namespace Markwardt.MaximumMight;

/// <summary>Leads somebody to a place along the ways of the temple, and gets them loose where they are caught on something.</summary>
/// <param name="who">Whom.</param>
internal sealed class Guide(Actor who)
{
    private readonly float corner = 0.4f;
    private Vector3[] way = [];
    private Vector3 end;
    private int next;
    private int lastBend;
    private float renewIn;
    private float caughtFor;
    private float dodgeFor;
    private float side = 1;
    private bool hasHopped;

    /// <summary>How far it still is, around all corners.</summary>
    public float Left { get; private set; }

    /// <summary>Whether nothing is in the way any more, so that they can go straight for it.</summary>
    public bool IsStraight { get; private set; } = true;

    /// <summary>Finds out which way to go now.</summary>
    /// <param name="goal">Where to.</param>
    /// <param name="step">The seconds that pass.</param>
    /// <returns>The direction over the ground, or zero when they are there.</returns>
    public Vector3 Toward(Vector3 goal, float step)
    {
        renewIn -= step;

        if (renewIn <= 0 || goal.DistanceTo(end) > 0.7f)
        {
            // Not all of them think in the same moment.
            renewIn = 0.45f + (who.World.Dice.NextSingle() * 0.3f);
            end = goal;
            way = who.World.Ways.Find(who.GlobalPosition, goal);
            next = 1;
            lastBend = Enumerable.Range(0, way.Length).FirstOrDefault(IsLineFrom);
        }

        while (next < way.Length - 1 && who.WayTo(way[next]).Length() < corner)
        {
            next++;
        }

        IsStraight = next > lastBend || next >= way.Length - 1;
        Vector3 off = who.WayTo(IsStraight ? goal : way[next]);
        Left = off.Length();

        for (int index = next; !IsStraight && index < way.Length - 1; index++)
        {
            Left += way[index].DistanceTo(way[index + 1]);
        }

        Vector3 course = off.Length() > 0.01f ? off.Normalized() : Vector3.Zero;

        // Whoever wants to go on and does not is caught on an edge or on somebody else, and steps around it or hops over it.
        caughtFor = who.Drive.Length() > 1 && who.Pace < 0.35f ? caughtFor + step : 0;
        dodgeFor -= step;

        if (caughtFor > 0.4f)
        {
            caughtFor = 0;
            renewIn = 0;

            // Every step of a stair looks like a sill, so that a hop that did not help is followed by a step aside.
            hasHopped = !hasHopped && who.IsOnFloor() && who.World.HasSill(who.GlobalPosition, course);

            if (hasHopped)
            {
                who.Hop();
            }
            else
            {
                dodgeFor = 0.45f;
                side = -side;
            }
        }

        return dodgeFor > 0 ? course.Rotated(Vector3.Up, side * 1.2f) : course;
    }

    // A way names every border between two pieces of a floor. In the open those lie on one line, and are no corners.
    private bool IsLineFrom(int first)
        => way[first..].All(place => Geometry3D.GetClosestPointToSegment(place, way[first], way[^1]).DistanceTo(place) < 0.15f);
}
