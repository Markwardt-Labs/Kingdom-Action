namespace Markwardt.MaximumMight;

/// <summary>
/// Moves a body. Below lies its gait or a single loop, over it an act that is played once, and over that the upper body may do something
/// of its own. Every change starts from the pose the body is in, so that nothing ever jumps.
/// </summary>
internal sealed class Animator
{
    /// <summary>Takes over a skeleton.</summary>
    /// <param name="skeleton">The skeleton.</param>
    /// <param name="reels">The movements it knows.</param>
    public Animator(Skeleton3D skeleton, IReadOnlyDictionary<string, ClipReel> reels)
    {
        this.skeleton = skeleton;
        this.reels = reels;
        int count = skeleton.GetBoneCount();
        parents = new int[count];
        upper = new bool[count];
        rest = new BodyPose(count) { Hips = Vector3.Up };
        output = new BodyPose(count) { Hips = Vector3.Up };
        shown = new BodyPose(count) { Hips = Vector3.Up };
        before = new BodyPose(count) { Hips = Vector3.Up };
        low = new BodyPose(count) { Hips = Vector3.Up };
        high = new BodyPose(count) { Hips = Vector3.Up };
        List<int> found = [];

        for (int bone = 0; bone < count; bone++)
        {
            string name = skeleton.GetBoneName(bone);
            bones.Add(name, bone);
            parents[bone] = skeleton.GetBoneParent(bone);
            upper[bone] = parents[bone] >= 0 && (name == "Spine" || upper[parents[bone]]);
            rest.Turns[bone] = skeleton.GetBoneRest(bone).Basis.GetRotationQuaternion();

            // Hair and cloth swing by themselves.
            if (!name.StartsWith("Hair_", StringComparison.Ordinal) && !name.StartsWith("Cloth_", StringComparison.Ordinal) && !name.EndsWith("Eye", StringComparison.Ordinal))
            {
                found.Add(bone);
            }
        }

        moved = [.. found];
        HipHeight = skeleton.GetBoneRest(0).Origin.Y;
        output.Take(rest);
        shown.Take(rest);
        before.Take(rest);
        (hips, spine, chest, breast, neck, head) = (Find("Hips"), Find("Spine"), Find("Chest"), Find("UpperChest"), Find("Neck"), Find("Head"));
    }

    private readonly Skeleton3D skeleton;
    private readonly IReadOnlyDictionary<string, ClipReel> reels;
    private readonly Dictionary<string, int> bones = [];
    private readonly Dictionary<ClipReel, int[]> places = [];
    private readonly Dictionary<string, float> paces = [];
    private readonly int[] parents;
    private readonly int[] moved;
    private readonly bool[] upper;
    private readonly BodyPose rest;
    private readonly BodyPose output;
    private readonly BodyPose shown;
    private readonly BodyPose before;
    private readonly BodyPose low;
    private readonly BodyPose high;
    private readonly int hips;
    private readonly int spine;
    private readonly int chest;
    private readonly int breast;
    private readonly int neck;
    private readonly int head;
    private ClipReel? first;
    private ClipReel? second;
    private float mix;
    private float gaitRate = 1;
    private float phase;
    private ClipReel? act;
    private float actSpeed = 1;
    private float actUntil;
    private bool actHolds;
    private float actOut;
    private float change = 1;
    private float changeLength = 0.2f;
    private ClipReel? over;
    private float overTime;
    private float overSpeed = 1;
    private float overShare;
    private float overGoal;
    private float overFade = 0.15f;
    private Vector3 jolt;
    private Vector3 joltSpeed;
    private Vector3 drift;

    /// <summary>How high the hips are above the ground at rest, in meters.</summary>
    public float HipHeight { get; }

    /// <summary>The act that is played, or null.</summary>
    public string? Act => act?.Name;

    /// <summary>The seconds of the act that have been played, by its own clock.</summary>
    public float ActTime { get; private set; }

    /// <summary>What the body does while it does not act.</summary>
    public string? Loop => (mix > 0.5f ? second : first)?.Name;

    /// <summary>How far the legs are turned against the upper body, in radians, for walking sideways while looking ahead.</summary>
    public float Twist { get; set; }

    /// <summary>How far the body leans forward and to its left, in radians.</summary>
    public Vector2 Lean { get; set; }

    /// <summary>Where the head looks, as turns to its left and downward in radians, on top of what it does anyway.</summary>
    public Vector2 Look { get; set; }

    /// <summary>The names of what the body can do.</summary>
    public IEnumerable<string> Clips => reels.Keys;

    /// <summary>Whether the body knows a movement.</summary>
    /// <param name="clip">The movement.</param>
    /// <returns>Whether it does.</returns>
    public bool Knows(string clip)
        => reels.ContainsKey(clip);

    /// <summary>Gets how long a movement lasts.</summary>
    /// <param name="clip">The movement.</param>
    /// <returns>The seconds, or zero when the body does not know it.</returns>
    public float LengthOf(string clip)
        => reels.TryGetValue(clip, out ClipReel? reel) ? reel.Length : 0;

    /// <summary>Gets how fast the ground passes under the feet in a loop of steps, so that they do not slide when the body moves that fast.</summary>
    /// <param name="clip">The loop.</param>
    /// <returns>Meters in a second, or zero when it is no gait.</returns>
    public float PaceOf(string clip)
    {
        if (paces.TryGetValue(clip, out float known))
        {
            return known;
        }

        float pace = Reel(clip) is { } reel ? Measure(reel) : 0;
        paces.Add(clip, pace);
        return pace;
    }

    /// <summary>Finds where a joint is in a movement.</summary>
    /// <param name="clip">The movement.</param>
    /// <param name="time">The second of it.</param>
    /// <param name="bone">The name of the bone.</param>
    /// <returns>Its place, as seen by the body.</returns>
    public Transform3D JointAt(string clip, float time, string bone)
    {
        Read(Reel(clip)!, time, high);
        return Locate(high, Find(bone));
    }

    /// <summary>Does one thing over and over.</summary>
    /// <param name="clip">The movement.</param>
    /// <param name="fade">The seconds it takes to get there.</param>
    /// <param name="speed">How fast it is done.</param>
    public void Repeat(string clip, float fade = 0.25f, float speed = 1)
        => Blend(clip, null, 0, speed, fade);

    /// <summary>Moves between two loops that keep step with each other, such as walking and running.</summary>
    /// <param name="slow">The slow one.</param>
    /// <param name="fast">The fast one, or null for none.</param>
    /// <param name="share">How much of the fast one there is.</param>
    /// <param name="speed">How fast they are done.</param>
    /// <param name="fade">The seconds it takes to get there from something else.</param>
    public void Blend(string slow, string? fast, float share, float speed, float fade = 0.2f)
    {
        ClipReel? one = Reel(slow);
        ClipReel? two = fast is null ? null : Reel(fast);

        // Going from one pair of gaits to the next keeps the step, and one that is in both needs no change at all.
        if (one != first || two != second)
        {
            bool isSame = act is not null || (one == first && share < 0.001f && mix < 0.001f) || (one is not null && one == second && mix > 0.999f && share < 0.001f) || (two is not null && two == first && mix < 0.001f && share > 0.999f);

            if (!isSame)
            {
                Change(fade);
            }

            bool isStep = one is not null && first is not null && IsGait(one) && IsGait(second is not null && mix > 0.5f ? second : first);
            phase = isStep ? phase : 0;
            first = one;
            second = two;
        }

        mix = two is null ? 0 : share;
        gaitRate = speed;
    }

    /// <summary>Begins the loop again from its first moment.</summary>
    /// <param name="fade">The seconds it takes to get there.</param>
    public void Rewind(float fade = 0.4f)
    {
        Change(fade);
        phase = 0;
    }

    /// <summary>Does something once, and goes back to the loop below it.</summary>
    /// <param name="clip">The movement.</param>
    /// <param name="fade">The seconds it takes to get into it.</param>
    /// <param name="speed">How fast it is done.</param>
    /// <param name="from">The second of it to begin at.</param>
    /// <param name="until">The second of it to end at, or less than zero for its end.</param>
    /// <param name="holds">Whether the body stays in its last pose.</param>
    /// <param name="fadeOut">The seconds it takes to get out of it.</param>
    /// <returns>Whether the body knows the movement.</returns>
    public bool Perform(string clip, float fade = 0.12f, float speed = 1, float from = 0, float until = -1, bool holds = false, float fadeOut = 0.2f)
    {
        if (Reel(clip) is not { } reel)
        {
            return false;
        }

        Change(fade);
        act = reel;
        ActTime = from;
        actSpeed = speed;
        actUntil = until < 0 ? reel.Length : MathF.Min(until, reel.Length);
        actHolds = holds;
        actOut = fadeOut;
        return true;
    }

    /// <summary>Changes how fast the act is played from now on.</summary>
    /// <param name="speed">How fast, where one is as it was made.</param>
    public void Hurry(float speed)
        => actSpeed = speed;

    /// <summary>Ends the act before its time.</summary>
    /// <param name="fade">The seconds it takes to get out of it.</param>
    public void Rest(float fade = 0.2f)
    {
        if (act is not null)
        {
            Change(fade);
            act = null;
        }
    }

    /// <summary>Lets the upper body do something of its own, whatever the legs do.</summary>
    /// <param name="clip">The movement, or null to stop.</param>
    /// <param name="fade">The seconds it takes to get into it or out of it.</param>
    /// <param name="speed">How fast it is done.</param>
    public void Overlay(string? clip, float fade = 0.15f, float speed = 1)
    {
        overFade = MathF.Max(fade, 0.001f);
        ClipReel? reel = clip is null ? null : Reel(clip);

        if (reel is null)
        {
            overGoal = 0;
            return;
        }

        if (reel != over || overGoal == 0)
        {
            overTime = 0;
            overShare = over is null || overShare < 0.02f ? 0 : overShare;
            over = reel;
        }

        overGoal = 1;
        overSpeed = speed;
    }

    /// <summary>Whether the upper body does something of its own.</summary>
    /// <param name="clip">What.</param>
    /// <returns>Whether it does.</returns>
    public bool IsOverlaid(string clip)
        => overGoal > 0 && over?.Name == clip;

    /// <summary>Knocks the upper body about, on top of whatever it does.</summary>
    /// <param name="way">Where to, as seen by the body itself: X to its left, Z ahead.</param>
    /// <param name="strength">How hard, where one is a sword blow.</param>
    public void Knock(Vector3 way, float strength)
        => joltSpeed += new Vector3(way.Z, 0, -way.X).Normalized() * strength * 7;

    /// <summary>Lets time pass.</summary>
    /// <param name="delta">The seconds.</param>
    public void Advance(float delta)
    {
        change = MathF.Min(1, change + (delta / changeLength));
        ClipReel? leader = mix > 0.5f ? second : first;

        if (leader is not null && first is not null)
        {
            float length = second is null ? first.Length : Mathf.Lerp(first.Length, second.Length, mix);
            phase += delta * gaitRate / length;
            phase = leader.IsLoop ? Mathf.PosMod(phase, 1) : MathF.Min(phase, 1);
        }

        if (act is not null)
        {
            Vector3 gone = act.WayAt(ActTime);
            ActTime += delta * actSpeed;
            drift += (act.WayAt(MathF.Min(ActTime, actUntil)) - gone) * HipHeight;

            if (ActTime >= actUntil)
            {
                ActTime = actUntil;

                if (!actHolds)
                {
                    Rest(actOut);
                }
            }
        }

        if (over is not null)
        {
            overTime += delta * overSpeed;
            overShare = Mathf.MoveToward(overShare, overGoal, delta / overFade);

            if (!over.IsLoop && overTime > over.Length - (overFade * overSpeed))
            {
                overGoal = 0;
            }
        }

        joltSpeed += ((jolt * -260) - (joltSpeed * 19)) * delta;
        jolt += joltSpeed * delta;
    }

    /// <summary>Takes how far the act has led the whole body since this was asked last.</summary>
    /// <returns>The way in meters, as seen by the body.</returns>
    public Vector3 TakeDrift()
    {
        Vector3 taken = drift;
        drift = Vector3.Zero;
        return taken;
    }

    /// <summary>Puts the body into the pose of this moment.</summary>
    public void Show()
    {
        if (act is { } acted)
        {
            Read(acted, ActTime, output);
        }
        else if (first is { } slow)
        {
            Read(slow, phase * slow.Length, output);

            if (second is { } fast && mix > 0)
            {
                Read(fast, phase * fast.Length, high);
                output.Near(high, mix);
            }
        }

        if (change < 1)
        {
            float share = change * change * (3 - (2 * change));
            low.Take(before);
            low.Near(output, share);
            output.Take(low);
        }

        // What the next change starts from, before anything is laid over it.
        shown.Take(output);

        if (over is { } done && overShare > 0)
        {
            Read(done, overTime, high);
            output.Near(high, overShare * overShare * (3 - (2 * overShare)), upper);
        }

        Bend();

        foreach (int bone in moved)
        {
            skeleton.SetBonePoseRotation(bone, output.Turns[bone]);
        }

        skeleton.SetBonePosePosition(hips, output.Hips * HipHeight);
    }

    /// <summary>Gets how a bone is turned now, as seen by the whole body.</summary>
    /// <param name="bone">The place of the bone.</param>
    /// <returns>Its turn.</returns>
    private Quaternion Whole(int bone)
        => parents[bone] < 0 ? output.Turns[bone].Normalized() : (Whole(parents[bone]) * output.Turns[bone]).Normalized();

    private void Bend()
    {
        if (MathF.Abs(Twist) > 0.01f)
        {
            Turn(hips, new Quaternion(Vector3.Up, Twist));
            Turn(spine, new Quaternion(Vector3.Up, -Twist * 0.5f));
            Turn(chest, new Quaternion(Vector3.Up, -Twist * 0.5f));
        }

        if (Lean.LengthSquared() > 0.0001f)
        {
            Quaternion lean = new Quaternion(Vector3.Right, Lean.X) * new Quaternion(Vector3.Back, -Lean.Y);
            Turn(hips, lean);
        }

        if (jolt.LengthSquared() > 0.00001f)
        {
            Quaternion part = new(jolt.Normalized(), Math.Clamp(jolt.Length(), 0, 0.9f) * 0.45f);
            Turn(spine, part);
            Turn(breast, part);
            Turn(neck, part.Inverse());
        }

        if (Look.LengthSquared() > 0.0001f)
        {
            Quaternion part = new Quaternion(Vector3.Up, Look.X * 0.45f) * new Quaternion(Vector3.Right, Look.Y * 0.4f);
            Turn(neck, part);
            Turn(head, part);
        }
    }

    // The foot that is lower stands on the ground, and the ground goes backward under it.
    private float Measure(ClipReel reel)
    {
        int frames = 60;
        float sum = 0;
        int count = 0;
        Vector3[][] steps = new Vector3[frames + 1][];

        for (int frame = 0; frame <= frames; frame++)
        {
            Read(reel, reel.Length * frame / frames, high);
            steps[frame] = [Locate(high, Find("LeftFoot")).Origin, Locate(high, Find("RightFoot")).Origin];
        }

        // Whoever goes on their toes, as sprinters and tigers do, never has the heel near the ground.
        float reach = MathF.Max(0.16f * HipHeight, steps.Min(feet => MathF.Min(feet[0].Y, feet[1].Y)) + (0.05f * HipHeight));

        for (int frame = 1; frame <= frames; frame++)
        {
            Vector3[] before = steps[frame - 1];
            Vector3[] feet = steps[frame];
            int standing = feet[0].Y < feet[1].Y ? 0 : 1;

            if (feet[standing].Y < reach)
            {
                float speed = (before[standing].Z - feet[standing].Z) * frames / reel.Length;

                if (speed > 0)
                {
                    sum += speed;
                    count++;
                }
            }
        }

        return count == 0 ? 0 : sum / count;
    }

    private Transform3D Locate(BodyPose pose, int bone)
    {
        Transform3D own = new(new Basis(pose.Turns[bone]), bone == hips ? pose.Hips * HipHeight : skeleton.GetBoneRest(bone).Origin);
        return parents[bone] < 0 ? own : Locate(pose, parents[bone]) * own;
    }

    // Turns a bone, and everything it carries, as seen by the whole body.
    private void Turn(int bone, Quaternion turn)
    {
        if (bone >= 0)
        {
            Quaternion above = parents[bone] < 0 ? Quaternion.Identity : Whole(parents[bone]);
            output.Turns[bone] = (above.Inverse() * turn * above * output.Turns[bone]).Normalized();
        }
    }

    private void Read(ClipReel reel, float time, BodyPose pose)
    {
        if (!places.TryGetValue(reel, out int[]? own))
        {
            own = [.. reel.Bones.Select(Find)];
            places.Add(reel, own);
        }

        pose.Take(rest);
        reel.Read(time, own, pose);
    }

    private void Change(float fade)
    {
        before.Take(shown);
        change = fade <= 0 ? 1 : 0;
        changeLength = MathF.Max(fade, 0.001f);
    }

    private bool IsGait(ClipReel reel)
        => reel.Name is "Walk" or "Run" or "Sprint" or "Back";

    private ClipReel? Reel(string name)
        => reels.GetValueOrDefault(name);

    private int Find(string bone)
        => bones.GetValueOrDefault(bone, -1);
}
