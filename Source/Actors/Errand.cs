namespace Markwardt.MaximumMight;

/// <summary>Somewhere somebody has been sent.</summary>
/// <param name="goal">Where to.</param>
/// <param name="speed">How fast.</param>
/// <param name="near">How near is near enough.</param>
internal sealed class Errand(Vector3 goal, float speed, float near)
{
    private float best = float.MaxValue;
    private float stuck;

    /// <summary>Where to.</summary>
    public Vector3 Goal => goal;

    /// <summary>How fast.</summary>
    public float Speed { get; set; } = speed;

    /// <summary>How near is near enough.</summary>
    public float Near => near;

    /// <summary>Whether they have arrived, or have given up.</summary>
    public bool IsDone { get; set; }

    /// <summary>Notes how far it still is, and tells whether they have not come any nearer for long.</summary>
    /// <param name="step">The seconds that have passed.</param>
    /// <param name="far">How far it still is.</param>
    /// <returns>Whether something is in the way.</returns>
    public bool Has(float step, float far)
    {
        if (far < best - 0.05f)
        {
            best = far;
            stuck = 0;
        }

        stuck += step;
        return stuck > 2.5f;
    }
}
