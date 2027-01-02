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
    /// <param name="paces">What has been found out about the paces of this model, for all that have the same one.</param>
    public Animator(Skeleton3D skeleton, IReadOnlyDictionary<string, ClipReel> reels, Dictionary<(string Slow, string? Fast), float[]> paces)
    {
        this.skeleton = skeleton;
        this.reels = reels;
        this.paces = paces;
        int count = skeleton.GetBoneCount();
        parents = new int[count];
        joints = new Vector3[count];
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
            joints[bone] = skeleton.GetBoneRest(bone).Origin;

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
        ahead = head < 0 ? Vector3.Back : Locate(rest, head).Basis.Inverse() * Vector3.Back;
        legs = [.. new[] { "Left", "Right" }.Select(side => new Leg(Find($"{side}UpperLeg"), Find($"{side}LowerLeg"), Find($"{side}Foot"), Find($"{side}Toes"), new Foothold(HipHeight)))];
        stands = [.. legs.Select(leg => leg.IsWhole ? (Locate(rest, leg.Foot).Origin.Y, Locate(rest, leg.Toes).Origin.Y) : (0, 0))];
    }

    private readonly Skeleton3D skeleton;
    private readonly IReadOnlyDictionary<string, ClipReel> reels;
    private readonly Dictionary<string, int> bones = [];
    private readonly Dictionary<ClipReel, int[]> places = [];
    private readonly Dictionary<(string Slow, string? Fast), float[]> paces;
    private readonly int grain = 10;
    private readonly Leg[] legs;
    private readonly (float Heel, float Ball)[] stands;
    private readonly int[] parents;
    private readonly Vector3[] joints;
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
    private readonly Vector3 ahead;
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
    private float twisted;
    private Vector2 footed;
    private float sink;
    private float sunk;
    private Transform3D placeBefore = Transform3D.Identity;
    private bool wasStanding;
    private float unshown;

    /// <summary>How high the hips are above the ground at rest, in meters.</summary>
    public float HipHeight { get; }

    /// <summary>The act that is played, or null.</summary>
    public string? Act => act?.Name;

    /// <summary>The seconds of the act that have been played, by its own clock.</summary>
    public float ActTime { get; private set; }

    /// <summary>What the body does while it does not act.</summary>
    public string? Loop => (mix > 0.5f ? second : first)?.Name;

    /// <summary>How far the legs are to be turned against the upper body, in radians, for walking sideways while looking ahead. They get there by themselves, and turn back for anything but steps.</summary>
    public float Twist { get; set; }

    /// <summary>How far the body leans forward and to its left, in radians.</summary>
    public Vector2 Lean { get; set; }

    /// <summary>Where the head is to look, as turns to the left and downward in radians from where the body looks.</summary>
    public Vector2 Look { get; set; }

    /// <summary>How much the head does so, from zero, where it only does what the movement has it do, to one.</summary>
    public float Heed { get; set; }

    /// <summary>How much higher the ground is under the left foot and under the right one than where the body stands, in meters. The feet get there by themselves.</summary>
    public Vector2 Footing { get; set; }

    /// <summary>Where the body is in the world.</summary>
    public Transform3D Place { get; set; } = Transform3D.Identity;

    /// <summary>Whether the body stands on its feet, which then stay where they have come down until they step after it. Otherwise they go as the movement has them.</summary>
    public bool IsStanding { get; set; }

    /// <summary>At which share of their length steps and the usual ways to stand begin, so that a crowd of bodies that know the same ones does not move as one.</summary>
    public float Lag { get; set; }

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
        => Paces(clip, null)[0];

    /// <summary>Gets how fast the ground passes under the feet in a mixture of two loops of steps. Mixed steps are shorter than the mean of both.</summary>
    /// <param name="slow">The slow one.</param>
    /// <param name="fast">The fast one.</param>
    /// <param name="share">How much of the fast one there is.</param>
    /// <returns>Meters in a second.</returns>
    public float PaceOf(string slow, string fast, float share)
    {
        float[] known = Paces(slow, fast);
        float at = Math.Clamp(share, 0, 1) * grain;
        int below = Math.Min((int)at, grain - 1);
        return Mathf.Lerp(known[below], known[below + 1], at - below);
    }

    /// <summary>Finds the mixture of two loops of steps that is as fast as the body is, so that neither has to be played much faster or slower than it was made.</summary>
    /// <param name="slow">The slow one.</param>
    /// <param name="fast">The fast one.</param>
    /// <param name="speed">How fast the body is, in meters in a second.</param>
    /// <returns>How much of the fast one there is to be.</returns>
    public float ShareOf(string slow, string fast, float speed)
    {
        float[] known = Paces(slow, fast);
        float brisk = known[0] * 1.45f;

        // A hurried walk keeps its feet on the ground better than one with a little of a run in it.
        if (speed <= brisk)
        {
            return 0;
        }

        int above = Array.FindIndex(known, pace => pace >= speed);
        float share = above < 0 ? 1 : above == 0 ? 0 : (above - 1 + ((speed - known[above - 1]) / (known[above] - known[above - 1]))) / grain;
        return share * MathF.Min(1, (speed - brisk) / (known[0] * 0.5f));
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

    /// <summary>Gets how far a movement that goes somewhere has led the whole body since its beginning.</summary>
    /// <param name="clip">The movement.</param>
    /// <param name="time">The second of it.</param>
    /// <returns>The way in meters, as seen by the body.</returns>
    public Vector3 WayOf(string clip, float time)
        => (Reel(clip)?.WayAt(time) ?? Vector3.Zero) * HipHeight;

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
            phase = isStep ? phase : one is not null && (one.Name is "Idle" or "Ready" || IsGait(one)) ? Lag : 0;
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
        unshown += delta;
        twisted = Mathf.MoveToward(twisted, act is null && first is not null && IsGait(first) ? Twist : 0, delta * 8);
        footed = new Vector2(Mathf.MoveToward(footed.X, Footing.X, delta * 6), Mathf.MoveToward(footed.Y, Footing.Y, delta * 6));
        sunk = Mathf.Lerp(sunk, sink, 1 - MathF.Exp(-14 * delta));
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
        // Where the ground below has gone since the last time. Whoever is put somewhere else takes everything along.
        Transform3D passed = Place.Origin.DistanceTo(placeBefore.Origin) < 0.6f ? Place.AffineInverse() * placeBefore : Transform3D.Identity;
        placeBefore = Place;

        // Whoever turns away out of a lunge turns where the hips are, and does not swing around the place the lunge began from.
        before.Hips = passed.Basis * before.Hips;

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
        Stand(passed);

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
        if (MathF.Abs(twisted) > 0.01f)
        {
            Turn(hips, new Quaternion(Vector3.Up, twisted));
            Turn(spine, new Quaternion(Vector3.Up, -twisted * 0.5f));
            Turn(chest, new Quaternion(Vector3.Up, -twisted * 0.5f));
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

        if (Heed > 0 && head >= 0)
        {
            // A little of the movement stays in it, so that whoever listens still nods and whoever talks still moves the head.
            Vector3 way = Whole(head) * ahead;
            Vector2 own = new(MathF.Atan2(way.X, way.Z), -MathF.Asin(Math.Clamp(way.Y, -1, 1)));
            Vector2 goal = own + ((Look - own).Clamp(-1.7f, 1.7f) * new Vector2(0.8f, 0.6f) * Heed);
            Quaternion part = Quaternion.Identity.Slerp((Aim(goal) * Aim(own).Inverse()).Normalized(), 0.5f);
            Turn(neck, part);
            Turn(head, part);
        }
    }

    private Quaternion Aim(Vector2 way)
        => new Quaternion(Vector3.Up, way.X) * new Quaternion(Vector3.Right, way.Y);

    // Feet stay where they stand. On a slope the hips go down with the one that carries the body, and both knees bend as far as the feet need.
    private void Stand(Transform3D passed)
    {
        bool isHeld = IsStanding && wasStanding;
        wasStanding = IsStanding;
        sink = 0;

        for (int side = 0; side < legs.Length; side++)
        {
            Leg leg = legs[side];

            if (leg.IsWhole)
            {
                Vector3 heel = Locate(output, leg.Foot).Origin;
                Vector3 ball = Locate(output, leg.Toes).Origin;
                float heelHeight = heel.Y - stands[side].Heel;
                float ballHeight = ball.Y - stands[side].Ball;

                // How much a foot carries, from nothing when it is well above the ground to one when it stands.
                float load = Math.Clamp(1.2f - (heelHeight / (0.16f * HipHeight)), 0, 1);
                sink = MathF.Min(sink, footed[side] * load * 0.9f);
                leg.Hold.Follow(heel, ball, ballHeight < heelHeight, MathF.Min(heelHeight, ballHeight) < 0.03f * HipHeight, isHeld ? passed : null, legs[1 - side].Hold.IsStepping, unshown);
            }
        }

        unshown = 0;
        bool isSloped = footed.LengthSquared() > 0.0001f || MathF.Abs(sunk) > 0.005f;
        output.Hips += isSloped ? Vector3.Up * (sunk / HipHeight) : Vector3.Zero;

        for (int side = 0; side < legs.Length; side++)
        {
            Foothold hold = legs[side].Hold;

            if (legs[side].IsWhole && (isSloped || hold.Shift.LengthSquared() > 0.000004f || MathF.Abs(hold.Turn) > 0.002f))
            {
                Step(legs[side], hold.Shift + (isSloped ? Vector3.Up * (footed[side] - sunk) : Vector3.Zero), hold.Turn);
            }
        }
    }

    private void Step(Leg leg, Vector3 shift, float turn)
    {
        (int thigh, int shin, int foot, int toes, _) = leg;
        Quaternion sole = new Quaternion(Vector3.Up, turn) * Whole(foot);
        Vector3 hip = Locate(output, thigh).Origin;
        Vector3 knee = Locate(output, shin).Origin;
        Vector3 ankle = Locate(output, foot).Origin;
        Vector3 goal = ankle + shift;
        float upper = hip.DistanceTo(knee);
        float lower = knee.DistanceTo(ankle);
        float most = (upper + lower) * 0.998f;
        Vector3 instep = new Basis(new Quaternion(Vector3.Up, turn)) * (Locate(output, toes).Origin - ankle);
        Vector3 ball = goal + instep;

        // Where the leg is too short, the heel comes off the ground and the ball of the foot stays.
        for (int again = 0; again < 3 && hip.DistanceTo(goal) > most; again++)
        {
            goal = ball + ((hip + (goal - hip).LimitLength(most) - ball).Normalized() * instep.Length());
        }

        float far = Math.Clamp(hip.DistanceTo(goal), MathF.Abs(upper - lower) + 0.01f, most);

        // A knee bends forward. One that is straight tells nothing of it, but the thigh does.
        Vector3 hinge = (knee - hip).Cross(ankle - knee);
        Vector3 aside = new Basis(Whole(thigh)).X;
        hinge = hinge.Length() > 0.002f ? hinge.Normalized() : (aside.Dot(Vector3.Right) < 0 ? -aside : aside).Normalized();
        float now = (knee - hip).SignedAngleTo(ankle - knee, hinge);
        float cosine = ((far * far) - (upper * upper) - (lower * lower)) / (2 * upper * lower);
        Turn(shin, new Quaternion(hinge, MathF.Acos(Math.Clamp(cosine, -1, 1)) - now));
        Vector3 from = (Locate(output, foot).Origin - hip).Normalized();
        Vector3 to = (goal - hip).Normalized();

        if (from.Dot(to) < 0.99999f)
        {
            Turn(thigh, new Quaternion(from, to));
        }

        Turn(foot, new Quaternion(instep.Normalized(), (ball - Locate(output, foot).Origin).Normalized()) * sole * Whole(foot).Inverse());
    }

    // Mixtures of a walk and a run are measured at even steps from one to the other. Each is at least as fast as the one before, so that there is one for every speed.
    private float[] Paces(string slow, string? fast)
    {
        if (!paces.TryGetValue((slow, fast), out float[]? known))
        {
            ClipReel? one = Reel(slow);
            ClipReel? two = fast is null ? null : Reel(fast);
            known = [.. Enumerable.Range(0, grain + 1).Select(part => one is null || (two is null && part > 0) ? 0 : Measure(one, two, part / (float)grain))];

            for (int part = 1; part <= grain; part++)
            {
                known[part] = MathF.Max(known[part], known[part - 1]);
            }

            paces.Add((slow, fast), known);
        }

        return known;
    }

    // A foot stands while its heel or its ball is on the ground, and the ground goes backward under it.
    private float Measure(ClipReel slow, ClipReel? fast, float share)
    {
        int frames = 40;
        float seconds = (fast is null ? slow.Length : Mathf.Lerp(slow.Length, fast.Length, share)) / frames;
        int[] parts = [.. new[] { "LeftFoot", "LeftToes", "RightFoot", "RightToes" }.Select(Find)];
        float[] soles = [.. parts.Select(part => part < 0 ? 0 : Locate(rest, part).Origin.Y)];
        List<(Vector3 Place, float Height)[]> steps = [];

        for (int frame = 0; frame <= frames; frame++)
        {
            Read(slow, slow.Length * frame / frames, low);

            if (fast is not null)
            {
                Read(fast, fast.Length * frame / frames, high);
                low.Near(high, share);
            }

            steps.Add([.. parts.Select((part, index) => part < 0 ? (Vector3.Zero, float.MaxValue) : Above(Locate(low, part).Origin, soles[index]))]);
        }

        // Some never come down as far as they stand at rest.
        float reach = MathF.Max(0, steps.Min(step => step.Min(part => part.Height))) + (0.02f * HipHeight);
        List<float> speeds = [];

        for (int frame = 1; frame <= frames; frame++)
        {
            foreach (int foot in new[] { 0, 2 })
            {
                int part = steps[frame][foot].Height < steps[frame][foot + 1].Height ? foot : foot + 1;

                if (steps[frame][part].Height < reach)
                {
                    speeds.Add((steps[frame - 1][part].Place.Z - steps[frame][part].Place.Z) / seconds);
                }
            }
        }

        speeds.Sort();
        return speeds.Count == 0 ? 0 : MathF.Max(0, speeds[speeds.Count / 2]);
    }

    private (Vector3 Place, float Height) Above(Vector3 place, float sole)
        => (place, place.Y - sole);

    private Transform3D Locate(BodyPose pose, int bone)
    {
        Transform3D own = new(new Basis(pose.Turns[bone]), bone == hips ? pose.Hips * HipHeight : joints[bone]);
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
        => reel.Name is "Walk" or "Run" or "Sprint" or "Back" or "GuardWalk" or "CarryWalk";

    private ClipReel? Reel(string name)
        => reels.GetValueOrDefault(name);

    private int Find(string bone)
        => bones.GetValueOrDefault(bone, -1);
}
