namespace Markwardt.KingdomAction;

/// <summary>One movement, read once from an animation and kept as the turns of the bones at every frame.</summary>
internal sealed class ClipReel
{
    /// <summary>Reads an animation.</summary>
    /// <param name="name">What it is called.</param>
    /// <param name="source">The animation.</param>
    /// <param name="isLoop">Whether its end runs into its beginning.</param>
    public ClipReel(string name, Animation source, bool isLoop)
    {
        Name = name;
        IsLoop = isLoop;
        Length = (float)source.Length;
        count = Math.Max((int)MathF.Round(Length * rate), 1) + 1;
        List<string> bones = [];
        List<int> tracks = [];
        int place = -1;

        for (int track = 0; track < source.GetTrackCount(); track++)
        {
            string bone = source.TrackGetPath(track).GetConcatenatedSubNames();

            if (source.TrackGetType(track) == Animation.TrackType.Rotation3D)
            {
                bones.Add(bone);
                tracks.Add(track);
            }
            else if (source.TrackGetType(track) == Animation.TrackType.Position3D && bone == "Hips")
            {
                place = track;
            }
        }

        Bones = bones;
        turns = new Quaternion[count * bones.Count];
        hips = new Vector3[count];

        for (int frame = 0; frame < count; frame++)
        {
            double time = Math.Min(frame / (double)rate, Length);
            hips[frame] = place < 0 ? Vector3.Up : source.PositionTrackInterpolate(place, time);

            for (int bone = 0; bone < tracks.Count; bone++)
            {
                turns[(frame * bones.Count) + bone] = source.RotationTrackInterpolate(tracks[bone], time);
            }
        }

        // A movement that leads somewhere else is kept in place, and tells how far the whole body has to go along with it.
        Vector3 net = hips[^1] - hips[0];
        bool isClimb = name.StartsWith("Climb", StringComparison.Ordinal);

        if (!isLoop && (isClimb || new Vector2(net.X, net.Z).Length() > 0.25f))
        {
            ways = new Vector3[count];

            for (int frame = 0; frame < count; frame++)
            {
                Vector3 way = hips[frame] - hips[0];
                ways[frame] = isClimb ? way : way with { Y = 0 };
            }

            for (int frame = 0; frame < count; frame++)
            {
                hips[frame] -= ways[frame];
            }
        }
    }

    private readonly int rate = 30;
    private readonly int count;
    private readonly Quaternion[] turns;
    private readonly Vector3[] hips;
    private readonly Vector3[]? ways;

    /// <summary>What it is called.</summary>
    public string Name { get; }

    /// <summary>The seconds it lasts.</summary>
    public float Length { get; }

    /// <summary>Whether its end runs into its beginning.</summary>
    public bool IsLoop { get; }

    /// <summary>The bones it turns.</summary>
    public IReadOnlyList<string> Bones { get; }

    /// <summary>Gets how far the whole body has gone since the beginning.</summary>
    /// <param name="time">The moment.</param>
    /// <returns>The way, in hip heights, as seen by the body.</returns>
    public Vector3 WayAt(float time)
    {
        if (ways is null)
        {
            return Vector3.Zero;
        }

        float at = Math.Clamp(time, 0, Length) * rate;
        int first = Math.Min((int)at, count - 1);
        return ways[first].Lerp(ways[Math.Min(first + 1, count - 1)], at - first);
    }

    /// <summary>Reads the pose at a moment.</summary>
    /// <param name="time">The moment.</param>
    /// <param name="places">The place in the pose of each of <see cref="Bones"/>, or less than zero for one the body does not have.</param>
    /// <param name="pose">The pose to write to. Bones the movement does not turn are left as they are.</param>
    public void Read(float time, int[] places, BodyPose pose)
    {
        float at = (IsLoop ? Mathf.PosMod(time, Length) : Math.Clamp(time, 0, Length)) * rate;
        int first = Math.Min((int)at, count - 1);
        int second = Math.Min(first + 1, count - 1);
        float share = at - first;
        float own = 1 - share;
        int row = first * Bones.Count;
        int next = second * Bones.Count;
        pose.Hips = hips[first].Lerp(hips[second], share);

        for (int bone = 0; bone < places.Length; bone++)
        {
            if (places[bone] < 0)
            {
                continue;
            }

            Quaternion from = turns[row + bone];
            Quaternion to = turns[next + bone];
            float other = (from.X * to.X) + (from.Y * to.Y) + (from.Z * to.Z) + (from.W * to.W) < 0 ? -share : share;
            float x = (from.X * own) + (to.X * other);
            float y = (from.Y * own) + (to.Y * other);
            float z = (from.Z * own) + (to.Z * other);
            float w = (from.W * own) + (to.W * other);
            float size = 1 / MathF.Sqrt((x * x) + (y * y) + (z * z) + (w * w));
            pose.Turns[places[bone]] = new Quaternion(x * size, y * size, z * size, w * size);
        }
    }
}
