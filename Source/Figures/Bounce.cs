namespace Markwardt.KingdomAction;

/// <summary>A weight on a short spring that follows a place. It lags when the place changes its speed, swings past it and comes to rest on it again.</summary>
/// <param name="rate">How many times a second it swings.</param>
/// <param name="damping">How quickly it comes to rest, where one is without any swinging past.</param>
/// <param name="reach">The farthest it can get from the place, in meters.</param>
internal sealed class Bounce(float rate, float damping, float reach)
{
    private readonly float longestStep = 1f / 120;
    private readonly float farthestLeap = 0.6f;
    private Vector3 place;
    private Vector3 speed;
    private Vector3 followed;
    private bool isFollowing;

    /// <summary>Lets time pass while the place to follow goes to where it is now.</summary>
    /// <param name="target">Where the place is now.</param>
    /// <param name="delta">The seconds.</param>
    /// <returns>How far the weight is from the place.</returns>
    public Vector3 Follow(Vector3 target, float delta)
    {
        // Whoever is put somewhere else takes the weight along.
        if (!isFollowing || target.DistanceTo(followed) > farthestLeap)
        {
            (place, speed, followed, isFollowing) = (target, Vector3.Zero, target, true);
        }
        else if (delta > 0)
        {
            float pull = MathF.Tau * rate * MathF.Tau * rate;
            float drag = 2 * damping * MathF.Tau * rate;
            Vector3 carried = (target - followed) / delta;
            int steps = (int)MathF.Ceiling(delta / longestStep);
            float step = delta / steps;

            for (int index = 1; index <= steps; index++)
            {
                speed += (((followed.Lerp(target, (float)index / steps) - place) * pull) + ((carried - speed) * drag)) * step;
                place += speed * step;
            }

            place = target + (place - target).LimitLength(reach * 1.5f);
            followed = target;
        }

        Vector3 away = place - target;
        float far = away.Length();
        return far < 0.00001f ? Vector3.Zero : away * (reach * MathF.Tanh(far / reach) / far);
    }

    /// <summary>Puts the weight to rest wherever the place is found next.</summary>
    public void Reset()
        => isFollowing = false;
}
