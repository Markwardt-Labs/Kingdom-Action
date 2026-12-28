namespace Markwardt.KingdomAction;

/// <summary>How the bones of a body are turned at one moment, each seen from the one above it.</summary>
/// <param name="count">How many bones there are.</param>
internal sealed class BodyPose(int count)
{
    /// <summary>The turn of every bone.</summary>
    public Quaternion[] Turns { get; } = new Quaternion[count];

    /// <summary>Where the hips are, in hip heights, so that bodies of any size share it.</summary>
    public Vector3 Hips { get; set; }

    /// <summary>Takes over another pose.</summary>
    /// <param name="other">The other pose.</param>
    public void Take(BodyPose other)
    {
        Array.Copy(other.Turns, Turns, Turns.Length);
        Hips = other.Hips;
    }

    /// <summary>Goes a part of the way to another pose.</summary>
    /// <param name="other">The other pose.</param>
    /// <param name="share">How much of the way.</param>
    /// <param name="mask">Which bones go along, or null for all of them and the hips' place.</param>
    public void Near(BodyPose other, float share, bool[]? mask = null)
    {
        if (share <= 0)
        {
            return;
        }

        for (int bone = 0; bone < Turns.Length; bone++)
        {
            if (mask is null || mask[bone])
            {
                Turns[bone] = Between(Turns[bone], other.Turns[bone], share);
            }
        }

        if (mask is null)
        {
            Hips = Hips.Lerp(other.Hips, share);
        }
    }

    private static Quaternion Between(Quaternion from, Quaternion to, float share)
    {
        float other = (from.X * to.X) + (from.Y * to.Y) + (from.Z * to.Z) + (from.W * to.W) < 0 ? -share : share;
        float own = 1 - share;
        float x = (from.X * own) + (to.X * other);
        float y = (from.Y * own) + (to.Y * other);
        float z = (from.Z * own) + (to.Z * other);
        float w = (from.W * own) + (to.W * other);
        float size = 1 / MathF.Sqrt((x * x) + (y * y) + (z * z) + (w * w));
        return new Quaternion(x * size, y * size, z * size, w * size);
    }
}
