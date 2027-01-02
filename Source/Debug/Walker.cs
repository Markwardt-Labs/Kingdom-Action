#if DEBUG
namespace Markwardt.MaximumMight;

/// <summary>Plays the whole story by itself: knows the way in and the way out, jumps where it has to, waits for blades, fights and does what is offered.</summary>
internal sealed class Walker : IPilot
{
    private readonly Vector3[] wayIn =
    [
        new(-17, -8, 59.4f), new(-13, -8, 58), new(-8.4f, -8, 56), new(-3.6f, -6.6f, 52.8f), new(0.8f, -5.3f, 48.5f), new(4.4f, -4.2f, 43.5f), new(4.6f, -3.1f, 38), new(2.2f, -2.2f, 33), new(0, -1.6f, 28.4f), new(1, 0, 20), new(2, 0, 9),
        new(2, 0, 4), new(0.8f, 0, 2.6f), new(0, 0, -6), new(0, 0, -20), new(0, -3, -28), new(0, -6, -36), new(0, -6, -60), new(0, -6, -83.5f),
        new(-12.7f, -6, -84.5f), new(-12.7f, -12, -107.4f), new(-9.6f, -12, -109.6f), new(3, -18, -109.6f), new(8, -18, -107), new(12.7f, -18, -103), new(12.7f, -19.1f, -97.8f), new(12.7f, -24, -86),
        new(8, -24, -84.3f), new(-9.6f, -30, -84.3f), new(-10, -30, -92), new(0, -30, -108), new(0, -30, -116), new(0, -30, -143), new(0, -30, -152), new(0, -30, -189),
        new(0, -34, -200), new(0, -34, -222), new(0, -34, -233), new(11, -34, -235), new(26, -34, -235), new(33, -34, -235), new(34, -34, -244), new(34, -34, -261), new(34, -36, -272),
        new(34, -35, -285.4f), new(34, -35, -287.6f)
    ];
    private readonly Vector3[] wayOut =
    [
        new(34, -35, -286), new(34, -36, -279.6f), new(39.8f, -36, -282), new(42, -36, -290), new(40.8f, -36, -300), new(39.81f, -36, -305.97f), new(40.94f, -36, -309.08f), new(42.55f, -36, -313.49f), new(45.6f, -35.8f, -319.4f), new(51.5f, -35.4f, -323.4f), new(58.5f, -35, -324),
        new(66, -35, -322.5f), new(71, -35, -320), new(74, -35, -315), new(75, -35, -306.5f), new(77.2f, -35, -305.8f), new(79.9f, -33.2f, -306.9f), new(80.6f, -30.2f, -302.1f), new(80.4f, -28.7f, -298.3f), new(74.7f, -27.5f, -298.1f), new(71.1f, -24.5f, -298.4f), new(71.1f, -23, -302.8f), new(77.6f, -22.4f, -303.3f),
        new(77.2f, -19.4f, -307.9f), new(72.1f, -17.9f, -307.9f), new(71.1f, -14.9f, -303.6f), new(76.2f, -14, -302), new(73.3f, -11, -297.7f), new(71.4f, -11, -289), new(67.5f, -11, -279), new(66.5f, -11, -267),
        new(67.2f, -7.4f, -252.3f), new(66.9f, -5.5f, -246.4f), new(65.8f, -2, -234.5f), new(66, -2, -230.2f), new(66, -2, -225.4f), new(67.3f, -2, -221.5f), new(66.5f, -1, -215.7f), new(65.2f, -1, -210.2f), new(66, 0.2f, -204.8f), new(66, 0.2f, -198.4f), new(66, 0.2f, -193), new(66, 0.2f, -186), new(66, 0.2f, -176), new(66, 0.2f, -172),
        new(68, 6, -159.6f), new(68, 6, -153), new(68, 6, -137.5f), new(66, 6, -124), new(65, 6, -114), new(64, 9, -110), new(64, 12, -105), new(64, 15, -100), new(60, 15, -99), new(54, 15, -92.5f), new(46, 15.5f, -85), new(42, 15.5f, -81), new(38.5f, 15.5f, -78.6f), new(34.5f, 15.5f, -77), new(27, 15.5f, -74),
        new(20, 16, -68.5f), new(14.5f, 16.3f, -62.7f), new(10, 16.6f, -58), new(6.8f, 16.8f, -54.6f), new(3, 17, -50.5f), new(0, 17, -48), new(0, 23, -30), new(0, 29, -13), new(0, 29, -6),
        new(0, 0, 12), new(0, 0, 20), new(0, -1.6f, 28.4f), new(2.2f, -2.2f, 33), new(4.6f, -3.1f, 38), new(4.4f, -4.2f, 43.5f), new(0.8f, -5.3f, 48.5f), new(-3.6f, -6.6f, 52.8f), new(-8.4f, -8, 56), new(-16.5f, -8, 63.6f)
    ];
    private int next;
    private Stage? stage;
    private double strikeAt;
    private double jumpUntil;
    private double stuckSince;
    private Vector3 stuckAt;
    private int tries;
    private double foughtSince;
    private double wearyUntil;
    private Vector3 foughtAt;
    private int count;
    private Vector3 lastAt;
    private Vector3[] detour = [];
    private int bend;

    /// <summary>Whether it goes around fights where it can.</summary>
    public bool IsHasty { get; set; }

    /// <summary>The part of the story it is in.</summary>
    public StoryPoint? Point { get; set; }

    /// <summary>What it is on the way to.</summary>
    public string Aim { get; private set; } = "";

    /// <summary>Takes over the hero of a new try.</summary>
    /// <param name="now">What the story is told with.</param>
    public void Watch(Stage now)
    {
        if (stage != now)
        {
            stage = now;
            next = -1;
            strikeAt = 0;
            jumpUntil = 0;
            stuckSince = 0;
            foughtSince = 0;
            wearyUntil = 0;
            tries = 0;
            detour = [];
        }
    }

    /// <inheritdoc />
    public Intent Read(World world)
    {
        if (stage is null || stage.World != world)
        {
            return default;
        }

        Hero hero = world.Hero;
        double now = world.Clock.Now;
        Vector3[] way = hero.IsChampion ? wayOut : wayIn;

        bool hasFallen = next > 0 && next < way.Length && hero.IsOnFloor() && MathF.Min(way[next].Y, way[next - 1].Y) > hero.GlobalPosition.Y + 3;

        if (next > 0 && (hasFallen || hero.GlobalPosition.DistanceTo(lastAt) > 1.5f))
        {
            // A scene has put the hero somewhere else, or he lies at the bottom of a stair.
            next = Array.IndexOf(way, way.Where(place => MathF.Abs(place.Y - hero.GlobalPosition.Y) < 3).DefaultIfEmpty(way[Math.Min(next, way.Length - 1)]).MinBy(place => place.DistanceTo(hero.GlobalPosition)));
            stuckSince = now;
        }

        lastAt = hero.GlobalPosition;

        if (next < 0 || (next < way.Length && way[next].DistanceTo(hero.GlobalPosition) > 48))
        {
            next = Array.IndexOf(way, way.MinBy(place => place.DistanceTo(hero.GlobalPosition)));
        }

        bool isOffered = stage.Overlay.Hints.Offered is not null;
        Foe? foe = world.Foes.Where(foe => foe.IsAlive && foe.State != FoeState.Idle && MathF.Abs(foe.GlobalPosition.Y - hero.GlobalPosition.Y) < 1.6f && foe.WayTo(hero.GlobalPosition).Length() < 13 && (hero.IsChampion || foe.Prey == hero || foe.WayTo(hero.GlobalPosition).Length() < 5)).MinBy(foe => foe.WayTo(hero.GlobalPosition).Length() + (foe.Kind.IsThrower ? 3 : 0));

        // Some fights have no end, and the way on is what they are about.
        if (foe is null || hero.GlobalPosition.DistanceTo(foughtAt) > 7)
        {
            foughtAt = hero.GlobalPosition;
            foughtSince = now;
        }
        else if (now - foughtSince > 70)
        {
            foughtSince = now;
            wearyUntil = now + 9;
        }

        if (foe is not null && now > wearyUntil && hero.State is not (HeroState.Air or HeroState.Hang or HeroState.Climb) && !IsHasty && Fight(world, hero, foe, now) is { } answer)
        {
            Aim = $"{foe.Member.File} {foe.Health}";
            return answer;
        }

        if (next >= way.Length)
        {
            return new Intent { Act = isOffered };
        }

        Vector3 goal = way[next];
        Vector3 off = hero.WayTo(goal);
        float far = off.Length();

        if (far < 0.55f && MathF.Abs(goal.Y - hero.GlobalPosition.Y) < 1.2f && hero.State is not (HeroState.Hang or HeroState.Climb or HeroState.Air))
        {
            next++;
            tries = 0;
            return new Intent { Act = isOffered };
        }

        Aim = $"{next}/{way.Length} {far:0.0} m";
        Vector3 move = far > 0.01f ? off / far : Vector3.Zero;

        if (hero.State == HeroState.Hang)
        {
            return new Intent { Move = hero.Ahead };
        }

        if (hero.State == HeroState.Air)
        {
            // Over the middle of the place it wants to stand on it stops pushing.
            float speed = hero.Drive.Length();
            bool isThere = far < 0.35f || (far < speed * 0.12f && hero.Fall < 0);
            return new Intent { Move = isThere ? Vector3.Zero : move * MathF.Min(1, far), IsJumpHeld = now < jumpUntil };
        }

        // The old door of the masons does not open to anybody who only pushes.
        if (stage.Dressing.Door is { IsBroken: false } door && hero.IsChampion && hero.WayTo(door.GlobalPosition).Length() < 2.4f)
        {
            bool isTime = now > strikeAt;
            strikeAt = isTime ? now + 1 : strikeAt;
            return new Intent { Move = isTime ? hero.WayTo(door.GlobalPosition).Normalized() : Vector3.Zero, Heavy = isTime };
        }

        // Blades are waited for.
        foreach (Blade blade in stage.Dressing.Blades)
        {
            Vector3 toward = (blade.GlobalPosition - hero.GlobalPosition) with { Y = 0 };

            if (toward.Length() < 3 && toward.Normalized().Dot(move) > 0.6f && toward.Length() > 1.5f && MathF.Abs(blade.GlobalPosition.Y - hero.GlobalPosition.Y) < 8 && !blade.IsClear(0.75f))
            {
                return new Intent { Act = isOffered };
            }
        }

        // It goes on trying where it hangs.
        if (hero.GlobalPosition.DistanceTo(stuckAt) > 0.6f)
        {
            stuckAt = hero.GlobalPosition;
            stuckSince = now;
        }

        bool isStuck = now - stuckSince > 2.5;

        if (isStuck)
        {
            tries = tries < 24 ? tries + 1 : 1;

            // A fight may have led him behind something that no straight line leads around.
            detour = hero.IsChampion && tries % 3 == 2 ? world.Ways.Find(hero.GlobalPosition, goal) : [];
            bend = 1;

            if (!hero.IsChampion || tries % 3 == 0)
            {
                // The way may be shut behind him as well as before him, so it tries the one and then the other, farther each time.
                next = Math.Clamp(next + (tries % 2 == 0 ? tries : -tries), 0, way.Length - 1);
                stuckSince = now;
            }
            else if (detour.Length > 0)
            {
                isStuck = false;
                stuckSince = now;
            }
        }

        while (bend < detour.Length && hero.WayTo(detour[bend]).Length() < 0.45f)
        {
            bend++;
        }

        if (bend < detour.Length)
        {
            return new Intent { Move = hero.WayTo(detour[bend]).Normalized(), Act = isOffered };
        }

        bool isGap = hero.IsChampion && !world.HasGround(hero.GlobalPosition + (move * 0.62f), 0.7f) && far > 1;
        bool isHigh = hero.IsChampion && goal.Y > hero.GlobalPosition.Y + 0.5f && far < 3 && !world.HasGround(goal + new Vector3(0, -0.6f, 0), -0.2f);

        if (hero.IsChampion && (isGap || (isHigh && far < 2.9f && !HasSlope(world, hero.GlobalPosition, goal)) || isStuck) && hero.IsOnFloor())
        {
            jumpUntil = now + 0.55;
            stuckSince = now;
            return new Intent { Move = move, Jump = true, IsJumpHeld = true };
        }

        return new Intent { Move = move, Act = isOffered };
    }

    /// <inheritdoc />
    public void Look(World world, float delta)
    {
        // The camera comes around behind him faster than it would by itself.
        Vector3 drive = world.Hero.Drive;

        if (drive.Length() > 1.5f && world.Camera.Target is null)
        {
            float side = Mathf.Wrap(MathF.Atan2(-drive.X, -drive.Z) - world.Camera.Yaw, -MathF.PI, MathF.PI);
            world.Camera.Turn(new Vector2(side * MathF.Min(1, delta * 2.2f), 0));
        }
    }

    // Nothing, when it cannot get to the enemy without jumping.
    private Intent? Fight(World world, Hero hero, Foe foe, double now)
    {
        Vector3 way = hero.WayTo(foe.GlobalPosition);
        float far = way.Length();
        bool isThreat = world.Foes.Any(other => other.State == FoeState.Attack && other.Prey == hero && other.WayTo(hero.GlobalPosition).Length() < 3.2f);

        if (!hero.IsChampion && isThreat)
        {
            return new Intent { IsBlock = true };
        }

        if (hero.IsChampion && isThreat && world.Dice.NextSingle() < 0.045f)
        {
            return new Intent { Dodge = true, Move = new Vector3(-way.Z, 0, way.X).Normalized() };
        }

        if (far < 2.3f)
        {
            bool isTime = now > strikeAt;

            if (isTime)
            {
                strikeAt = now + (hero.IsChampion ? 0.14 : 0.5);
                count++;
            }

            bool isHeavy = hero.IsChampion && (foe.IsGuarding || count % 4 == 0);
            return new Intent { Light = isTime && !isHeavy, Heavy = isTime && isHeavy };
        }

        Vector3 move = way / far;
        bool hasGround = Enumerable.Range(1, (int)MathF.Ceiling(far / 0.9f)).All(part => world.HasGround(hero.GlobalPosition.Lerp(foe.GlobalPosition, MathF.Min(1, part * 0.9f / far)), 1.4f));
        return hasGround ? new Intent { Move = move } : null;
    }

    private bool HasSlope(World world, Vector3 from, Vector3 to)
        => Enumerable.Range(1, 5).All(part => world.HasGround(from.Lerp(to, part / 6f) + new Vector3(0, 0.3f, 0), 0.7f));
}
#endif
