namespace Markwardt.MaximumMight;

/// <summary>The way the hero has come, for those who follow him.</summary>
internal sealed class Trodden
{
    private readonly List<Vector3> path = [];
    private readonly float gap = 0.4f;
    private Vector3 head;

    /// <summary>Begins a new way.</summary>
    /// <param name="place">Where.</param>
    /// <param name="ahead">Which way he looks.</param>
    /// <param name="far">How far back it is to reach. Whoever would be farther back stays at its end.</param>
    public void Begin(Vector3 place, Vector3 ahead, float far = 9.6f)
    {
        path.Clear();
        head = place;

        for (int index = (int)MathF.Round(far / gap); index >= 0; index--)
        {
            path.Add(place - (ahead * index * gap));
        }
    }

    /// <summary>Notes where he is.</summary>
    /// <param name="place">Where.</param>
    public void Add(Vector3 place)
    {
        head = place;

        if (path.Count == 0)
        {
            path.Add(place);
        }

        // Noted at even distances, so that far back is as far as it says.
        while (path[^1].DistanceTo(place) > gap)
        {
            path.Add(path[^1].MoveToward(place, gap));
        }

        if (path.Count > 200)
        {
            path.RemoveRange(0, path.Count - 200);
        }
    }

    /// <summary>Finds the place he was at some way back.</summary>
    /// <param name="far">How far back.</param>
    /// <returns>The place, and which way he went there.</returns>
    public (Vector3 Place, Vector3 Along) Behind(float far)
    {
        if (path.Count == 0)
        {
            return (Vector3.Zero, Vector3.Back);
        }

        // Counted from where he is and not from the last place noted, or whoever follows would hurry and wait in turns.
        float back = (far - head.DistanceTo(path[^1])) / gap;
        int index = Math.Clamp(path.Count - 1 - (int)MathF.Floor(back), 0, path.Count - 1);
        Vector3 place = back < 0 ? path[^1].MoveToward(head, -back * gap) : path[index].Lerp(path[Math.Max(index - 1, 0)], back - MathF.Floor(back));
        Vector3 along = (path[Math.Min(index + 2, path.Count - 1)] - path[Math.Max(index - 2, 0)]) with { Y = 0 };
        return (place, along.LengthSquared() > 0.001f ? along.Normalized() : Vector3.Back);
    }
}
