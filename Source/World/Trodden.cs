namespace Markwardt.KingdomAction;

/// <summary>The way the hero has come, for those who follow him.</summary>
internal sealed class Trodden
{
    private readonly List<Vector3> path = [];
    private readonly float gap = 0.4f;

    /// <summary>Begins a new way.</summary>
    /// <param name="place">Where.</param>
    /// <param name="ahead">Which way he looks.</param>
    public void Begin(Vector3 place, Vector3 ahead)
    {
        path.Clear();

        for (int index = 24; index >= 0; index--)
        {
            path.Add(place - (ahead * index * gap));
        }
    }

    /// <summary>Notes where he is.</summary>
    /// <param name="place">Where.</param>
    public void Add(Vector3 place)
    {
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
        int index = Math.Clamp(path.Count - 1 - (int)MathF.Round(far / gap), 0, Math.Max(path.Count - 1, 0));

        if (path.Count == 0)
        {
            return (Vector3.Zero, Vector3.Back);
        }

        Vector3 along = (path[Math.Min(index + 2, path.Count - 1)] - path[Math.Max(index - 2, 0)]) with { Y = 0 };
        return (path[index], along.LengthSquared() > 0.001f ? along.Normalized() : Vector3.Back);
    }
}
