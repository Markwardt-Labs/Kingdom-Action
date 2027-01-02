namespace Markwardt.MaximumMight;

/// <summary>A minion of the Chain legion.</summary>
internal sealed partial class Foe : Actor
{
    /// <summary>Puts a minion into a world.</summary>
    /// <param name="world">The world.</param>
    /// <param name="kind">Which kind.</param>
    public Foe(World world, FoeKind kind)
        : base(world, kind.Who, Side.Darkness, 0.42f)
    {
        Kind = kind;
        scent = new Scent(world);
        seed = world.Dice.NextSingle();
        side = seed < 0.5f ? -1 : 1;
        rest = 0.4f + (seed * 1.2f);
        Figure.Scale = Vector3.One * (0.97f + (seed * 0.07f));
        Figure.Motion.Lag = world.Dice.NextSingle();
    }

    private readonly Scent scent;
    private readonly float seed;
    private float side;
    private float stateTime;
    private float rest;
    private float sideFor;
    private Vector3 wall;
    private float wallFor;
    private float pressedFor;
    private float standFor;
    private Blow? blow;
    private bool hasStruck;
    private bool hasGlinted;
    private float strideLeft;
    private float haste = 1;
    private float voiceIn = 2;
    private float reelFor = 1.2f;
    private float gone;
    private bool isGuardDown;
    private bool? wakes;

    /// <summary>Which kind of minion it is.</summary>
    public FoeKind Kind { get; }

    /// <summary>What it is busy with.</summary>
    public FoeState State { get; private set; }

    /// <summary>Whoever it hunts, or null.</summary>
    public Actor? Prey { get; set; }

    /// <summary>Whether it never strikes, because the story wants it to stand around.</summary>
    public bool IsTame { get; set; }

    /// <summary>Whether the squad leaves it to the hero.</summary>
    public bool IsSpared { get; set; }

    /// <summary>Whether its body has gone, so that it can be forgotten.</summary>
    public bool IsGone => gone >= 1;

    /// <summary>The seconds since it was last hurt.</summary>
    public float SinceHurt { get; private set; } = 99;

    /// <summary>Whether it stands behind its shield.</summary>
    public bool IsGuarding => Kind.HasShield && !isGuardDown && State is FoeState.Hunt or FoeState.Alert;

    /// <inheritdoc />
    protected override string Calm => "Idle";

    /// <inheritdoc />
    protected override Actor? Rival => State is FoeState.Alert or FoeState.Hunt or FoeState.Attack or FoeState.Hurt ? Prey : null;

    /// <inheritdoc />
    protected override bool IsOnFeet => State is FoeState.Alert or FoeState.Hunt or FoeState.Attack or FoeState.Hurt;

    /// <summary>Notices somebody.</summary>
    /// <param name="prey">Whom.</param>
    /// <param name="isShown">Whether it stops to show it.</param>
    public void Wake(Actor? prey, bool isShown = true)
    {
        Prey = prey;

        // Whoever is still climbing or falling gets there first.
        if (IsFlying)
        {
            wakes = isShown;
            return;
        }

        if (State == FoeState.Idle && IsAlive)
        {
            Enter(isShown ? FoeState.Alert : FoeState.Hunt);

            if (isShown)
            {
                Figure.Motion.Perform(Figure.Motion.Knows("Alert") ? "Alert" : "Call", 0.12f, Figure.Motion.Knows("Alert") ? 1 : 2.2f);
                World.Kit.Sounds.Play(Noise.FoeGrowl, GlobalPosition, 0, Kind.Pitch);
            }
        }
    }

    /// <summary>Climbs in over a parapet from where it hangs on the outside.</summary>
    /// <param name="rim">Where it stands on top of the parapet.</param>
    /// <param name="inside">Where it lands behind it.</param>
    /// <param name="wait">The seconds it hangs there before.</param>
    /// <param name="stays">Whether it stays on the parapet for now.</param>
    public void ClimbIn(Vector3 rim, Vector3 inside, float wait = 0, bool stays = false)
    {
        Face(inside);

        // The hands are over the edge when the feet are still this far below it and this far before it.
        Vector3 above = rim - (((inside - rim) with { Y = 0 }).Normalized() * 0.42f);
        Vector3 hang = above - new Vector3(0, 1.5f, 0);
        List<Flight> legs =
        [
            new(GlobalPosition, MathF.Max(wait, 0.01f)) { IsSteady = true, IsLoop = true, Clip = "Scale", Speed = 0.01f },
            new(hang, MathF.Max(0.1f, (hang.Y - GlobalPosition.Y) / 1.9f)) { IsSteady = true, IsLoop = true, Clip = "Scale", Speed = 2.3f },
            new(hang, 0.12f) { IsSteady = true, Clip = "Mount", Speed = 1.15f },
            new(above, 0.28f) { IsSteady = true, Clip = "Mount", Speed = 1.15f },
            new(rim, 0.14f) { IsSteady = true, Clip = "Mount", Speed = 1.15f },
            new(rim, 0.3f) { IsSteady = true, Clip = "Mount", Speed = 1.15f }
        ];

        if (!stays)
        {
            legs.Add(new Flight(rim, 0.14f) { IsSteady = true, Clip = "JumpDown", Speed = 1.2f });
            legs.Add(new Flight(inside, 0.22f) { Height = 0.2f, Clip = "JumpDown", Speed = 1.2f, Impact = 0.4f });
            legs.Add(new Flight(inside, 0.22f) { IsSteady = true, Clip = "JumpDown", Speed = 1.2f });
        }

        Fly([.. legs]);
    }

    /// <summary>Lets itself fall in from an opening high above.</summary>
    /// <param name="rim">The edge it leaps from.</param>
    /// <param name="inside">Where it lands.</param>
    /// <param name="wait">The seconds it waits before.</param>
    public void PlungeIn(Vector3 rim, Vector3 inside, float wait = 0)
    {
        Face(inside);
        float deep = MathF.Max(1, rim.Y - inside.Y);
        Fly(
            new Flight(GlobalPosition, MathF.Max(wait, 0.01f)) { IsSteady = true },
            new Flight(rim, MathF.Max(0.2f, GlobalPosition.DistanceTo(rim) / 6)) { IsSteady = true, IsLoop = true, Clip = "Plunge" },
            new Flight(inside, MathF.Sqrt(2 * (deep + 0.4f) / 21)) { Height = 0.4f, IsLoop = true, Clip = "Plunge", Impact = 1 },
            new Flight(inside, 0.4f) { IsSteady = true, Clip = "PlungeLand", Speed = 1.5f });
    }

    /// <summary>Hunts somebody no longer, because they have left the world.</summary>
    /// <param name="who">Who has left.</param>
    public void Forget(Actor who)
        => Prey = Prey == who ? null : Prey;

    /// <summary>Goes back to doing nothing.</summary>
    public void Calmly()
    {
        World.Ring.Leave(this);
        blow = null;
        wakes = null;
        isGuardDown = false;
        Enter(FoeState.Idle);
    }

    /// <inheritdoc />
    public override HitResult Suffer(Hit hit)
    {
        if (!IsAlive || Kind.IsDeathless)
        {
            return HitResult.Missed;
        }

        SinceHurt = 0;
        bool isAhead = Ahead.Dot(-hit.Way) > 0.25f;
        Vector3 own = new Basis(Vector3.Up, -Yaw) * hit.Way;

        if (IsGuarding && isAhead)
        {
            if (!hit.IsHeavy)
            {
                Figure.Motion.Perform(Known("GuardHit", "Guard"), 0.08f, 1, 0, 0.35f);
                Thrust = hit.Way * MathF.Min(hit.Push * 0.5f, 2.5f);
                return HitResult.Blocked;
            }

            isGuardDown = true;
            Health -= hit.Harm * 0.35f;
            Thrust = hit.Way * hit.Push * 0.5f;
            World.Kit.Sounds.Play(Noise.GuardBreak, GlobalPosition);
            World.Effects.Play(Burst.Chips, Middle + (Ahead * 0.5f), Ahead + Vector3.Up, new Color(0.42f, 0.28f, 0.17f), 1.3f);

            if (IsAlive)
            {
                Reel(1.9f);
                Figure.Motion.Perform("GuardBroken", 0.14f, 1);
                return HitResult.Landed;
            }
        }
        else
        {
            // Whoever reels is open to a heavy blow.
            Health -= hit.IsHeavy && State == FoeState.Stagger ? hit.Harm * 2 : hit.Harm;
        }

        Thrust = hit.Way * hit.Push;
        Figure.Flash(new Color(1, 0.9f, 0.75f, 0.42f), 0.14f);

        if (!IsAlive)
        {
            World.Ring.Leave(this);
            blow = null;
            Die(hit);
            return HitResult.Killed;
        }

        World.Kit.Sounds.Play(Noise.FoeHurt, GlobalPosition, -2, Kind.Pitch);
        Figure.Motion.Knock(own, hit.IsHeavy ? 1.2f : 0.6f);
        Figure.Face.Mood = Mood.Hurt;
        Prey ??= hit.From;

        if (IsFlying)
        {
            return HitResult.Landed;
        }

        // An ordinary man's sword only makes it flinch now and then.
        if (hit.Harm < 20 && World.Dice.NextSingle() > 0.4f)
        {
            return HitResult.Landed;
        }

        World.Ring.Leave(this);
        blow = null;

        if (hit.IsHeavy)
        {
            Reel(1.6f);
        }
        else if (State != FoeState.Stagger)
        {
            Enter(FoeState.Hurt);
        }

        string clip = own.X > 0 ? Known("HitB", "HitHead") : Known("HitA", "Hit");
        Figure.Motion.Perform(clip, 0.1f, hit.Harm < 20 ? 1.3f : 1);
        return HitResult.Landed;
    }

    /// <summary>Makes it reel for a while.</summary>
    /// <param name="seconds">How long.</param>
    public void Reel(float seconds)
    {
        reelFor = seconds;
        Enter(FoeState.Stagger);
    }

    /// <summary>Dies of something other than a blow.</summary>
    public void Perish()
    {
        if (IsAlive)
        {
            Health = 0;
            Alight();
            World.Ring.Leave(this);
            World.Kit.Sounds.Play(Noise.FoeDeath, GlobalPosition, 0, Kind.Pitch);
            Enter(FoeState.Dead);
            World.Tell(this);
        }
    }

    /// <inheritdoc />
    public override void Advance(float step)
    {
        stateTime += step;
        SinceHurt += step;
        voiceIn -= step;

        switch (State)
        {
            case FoeState.Idle:
                if (!IsFlying && wakes is { } isShown)
                {
                    wakes = null;
                    Wake(Prey, isShown);
                }
                else if (!Obey(step))
                {
                    Drive = Drive.MoveToward(Vector3.Zero, step * 14);
                    Attend(step);
                }

                Stride(step, Stance ?? "Idle");
                break;

            case FoeState.Alert:
                Drive = Drive.MoveToward(Vector3.Zero, step * 20);

                if (Prey is { } noticed)
                {
                    TurnTo(WayTo(noticed.GlobalPosition), step, 8);
                }

                Stride(step, Known("Ready", "Idle"));

                if (stateTime > 0.75f + (seed * 0.3f))
                {
                    Enter(FoeState.Hunt);
                }

                break;

            case FoeState.Hunt:
                Hunt(step);
                break;

            case FoeState.Attack:
                Fight(step);
                break;

            case FoeState.Hurt:
                Drive = Vector3.Zero;

                if (stateTime > 0.42f)
                {
                    rest = MathF.Max(rest, 0.35f);
                    Enter(FoeState.Hunt);
                }

                break;

            case FoeState.Stagger:
                Drive = Vector3.Zero;
                Figure.Motion.Repeat(Known("Stagger", "Shamble"), 0.2f);

                if (stateTime > reelFor)
                {
                    isGuardDown = false;
                    Enter(FoeState.Hunt);
                }

                break;

            default:
                Expire();

                // Once the body lies, it stays, or it would tremble between what pushes it.
                Drive = OffWalls() * Math.Clamp((1.8f - stateTime) * 2, 0, 1);

                if (stateTime > 2.6f)
                {
                    gone = MathF.Min(1, gone + (step * 0.8f));
                    Figure.Vanished = gone;
                }

                break;
        }

        Move(step);
        Show(step);

        if (IsAlive && !IsFlying && World.IsLost(GlobalPosition))
        {
            Perish();
        }
    }

    private void Enter(FoeState next)
    {
        State = next;
        stateTime = 0;

        if (next is FoeState.Hunt or FoeState.Idle)
        {
            Figure.Face.Mood = next == FoeState.Hunt ? Mood.Grim : Mood.Calm;
        }
    }

    private void Hunt(float step)
    {
        if (Prey is not { IsAlive: true })
        {
            Prey = World.Friends.Where(friend => friend.IsAlive).MinBy(friend => friend.WayTo(GlobalPosition).Length());
        }

        if (Prey is not { } prey)
        {
            Drive = Drive.MoveToward(Vector3.Zero, step * 14);
            Stride(step, Known("Ready", "Idle"));
            return;
        }

        if (!IsTame && scent.HasGone(this, prey, step))
        {
            return;
        }

        Vector3 course = Guide.Toward(prey.GlobalPosition, step);
        Vector3 way = WayTo(prey.GlobalPosition);
        float far = way.Length();
        Vector3 toward = far > 0.01f ? way / far : Ahead;
        rest -= World.IsFrenzied ? step * 12 : step;
        sideFor -= step;

        if (sideFor <= 0)
        {
            sideFor = 1.5f + (World.Dice.NextSingle() * 2.5f);
            side = World.Dice.NextSingle() < 0.5f ? -1 : 1;
        }

        bool isLevel = MathF.Abs(prey.GlobalPosition.Y - GlobalPosition.Y) < 1.6f;
        float hold = Unseen(prey);
        bool canThrow = Kind.IsThrower && far is > 3.2f and < 15 && World.Sees(this, prey);
        float reach = Kind.IsThrower && far > 3.2f ? 15 : Kind.First.Reach + Kind.First.Stride;

        if (!IsTame && rest <= hold && far < reach && (isLevel || canThrow) && (!Kind.IsThrower || canThrow || far < 2.6f) && World.Ring.Ask(this, World.Clock.Now))
        {
            Strike(prey, far);
            return;
        }

        // Around a corner or on another floor, the way there is all that counts.
        if (!Guide.IsStraight || !isLevel)
        {
            Drive = Drive.MoveToward(course * Kind.Speed * (World.IsFrenzied ? 1.25f : 1), step * 16);

            // Where no way is known he may hang from a ledge, and nobody runs after him into the pit.
            Drive = Guide.IsStraight && IsAtEdge(Drive) ? Vector3.Zero : Drive;
            TurnTo(canThrow && Guide.Left < 6 ? toward : course, step, 8);
            Stride(step, Known("Ready", "Idle"));
            return;
        }

        // Those whose turn it is not circle at a distance. Those far away run.
        bool isNext = !IsTame && rest <= 0 && !Kind.IsThrower && IsNext(prey, far);

        // Nobody keeps a distance from where the hero may not go, or he could never get at them.
        bool isBarred = prey == World.Hero && World.IsBarred(Middle, prey.Middle);
        float wish = IsTame ? 4.5f : isNext || isBarred ? Kind.First.Reach * 0.9f : Kind.Distance + ((seed - 0.5f) * 1.4f);
        Vector3 aside = new(toward.Z * side, 0, -toward.X * side);
        bool isCrossing = isBarred && !IsTame;
        bool isClosing = isCrossing || far > wish + (isNext && hold < 0 ? 0.2f : 1.2f);
        Vector3 goal;
        float speed;

        if (isClosing)
        {
            // Whoever comes over a border that the hero stands right before has to get past him.
            goal = course + (aside * (isCrossing && far < 2 ? 2 : MathF.Min(0.35f, (far - wish) * 0.05f)));
            speed = far > wish + 3 || rest <= 0 ? Kind.Speed : Kind.Speed * 0.6f;
        }
        else if (far < wish - 0.7f)
        {
            goal = (aside * 0.6f) - toward;
            speed = Kind.IsThrower ? 2.6f : 1.5f;
        }
        else
        {
            goal = aside;
            speed = 1.1f;
        }

        Vector3 move = ((goal.Normalized() * (World.IsFrenzied ? MathF.Max(speed * 1.25f, 3) : speed)) + (Room() * 4)).LimitLength(Kind.Speed * 1.25f);

        standFor -= step;
        move = isClosing ? move : AlongWall(move, aside, step);

        // They do not step off an edge by themselves, nor back over a border, and look for another way around.
        if (IsAtEdge(move) || (prey == World.Hero && !isBarred && World.IsBarred(Middle, Middle + (move.Normalized() * 0.8f))))
        {
            side = -side;
            sideFor = 1;
            move = Vector3.Zero;
        }

        Drive = standFor > 0 && !isClosing ? Vector3.Zero : Drive.MoveToward(move, step * 16);
        Drive = IsAtEdge(Drive) ? Vector3.Zero : Drive;
        TurnTo(toward, step, 8);

        if (Drive.Length() > 0.3f && Drive.Normalized().Dot(toward) < 0.5f)
        {
            // Going sideways or back while looking at him.
            string walk = IsGuarding && Figure.Motion.Knows("GuardWalk") ? "GuardWalk" : "Walk";
            Tread(step, walk, MathF.Min(Drive.Length(), Pace + 0.6f), false, true, 0.2f);
        }
        else
        {
            Stride(step, IsGuarding ? Known("Guard", "Ready") : Known("Ready", "Idle"));
        }

        if (voiceIn <= 0)
        {
            voiceIn = 4 + (World.Dice.NextSingle() * 7);
            World.Kit.Sounds.Play(Noise.FoeGrowl, GlobalPosition, -5, Kind.Pitch);
        }
    }

    // Whoever is pushed against a wall gives way along it, and whoever still gets nowhere stands for a moment and comes around the other side, instead of walking on the spot.
    private Vector3 AlongWall(Vector3 move, Vector3 aside, float step)
    {
        wallFor -= step;
        pressedFor = Drive.Length() > 0.5f && Pace < Drive.Length() * 0.5f ? pressedFor + step : 0;

        if (IsOnWall())
        {
            wall = (GetWallNormal() with { Y = 0 }).Normalized();
            wallFor = 0.25f;
        }

        if (pressedFor > 0.12f)
        {
            pressedFor = 0;
            standFor = 0.9f;
            side = -side;
            sideFor = 1.5f;
        }
        else if (wallFor > 0 && aside.Dot(wall) < -0.5f)
        {
            side = -side;
            sideFor = 1.5f;
        }

        return wallFor > 0 ? move - (wall * MathF.Min(0, move.Dot(wall))) : move;
    }

    private bool IsAtEdge(Vector3 way)
        => IsOnFloor() && way.LengthSquared() > 0.0001f && !World.HasGround(GlobalPosition + (way.Normalized() * 0.8f), 1.3f);

    // Whoever is not in the picture comes closer first and holds back for a while, so that blows come from somebody the player can see.
    private float Unseen(Actor prey)
        => prey != World.Hero || World.IsFrenzied || World.Camera.IsFilming || World.Camera.IsPositionInFrustum(Middle) ? 0 : -3.6f;

    // Only those whose turn comes next close in. If everybody did who is ready, they would stand in a knot. Whoever has been ready for long cannot get to him, and keeps nobody back.
    private bool IsNext(Actor prey, float far)
        => World.Foes.Count(foe => foe != this && foe.IsAlive && foe.Prey == prey && foe.rest is <= 0 and > -4 && foe.WayTo(prey.GlobalPosition).Length() < far) <= World.Ring.Most;

    // Which way the others leave room, and how much they press.
    private Vector3 Room()
    {
        float wide = 2.3f;
        Vector3 away = Vector3.Zero;

        foreach (Foe other in World.Foes)
        {
            Vector3 off = WayTo(other.GlobalPosition);
            float far = off.Length();

            if (other != this && other.IsAlive && far > 0.01f && far < wide && MathF.Abs(other.GlobalPosition.Y - GlobalPosition.Y) < 1.6f)
            {
                away -= off / far * (1 - (far / wide));
            }
        }

        return away.LimitLength(1);
    }

    private void Strike(Actor prey, float far)
    {
        bool isSecond = Kind.IsThrower ? far <= 3.2f : World.Dice.NextSingle() < 0.4f;
        blow = Dress(isSecond ? Kind.Second : Kind.First, isSecond);
        hasStruck = false;
        hasGlinted = false;
        strideLeft = Math.Clamp(far - (blow.Reach * 0.62f), 0, blow.Stride);
        Figure.Motion.Overlay(null, 0.1f);

        // The warning lasts longer or shorter, but the blow itself is always as fast.
        haste = World.IsFrenzied ? 1.35f : 1 / World.Rules.Warning;
        Figure.Motion.Perform(blow.Clip, 0.14f, haste, blow.From, -1, false, 0.3f);
        Enter(FoeState.Attack);
        World.Kit.Sounds.Play(Noise.FoeAttack, GlobalPosition, -1, Kind.Pitch);
    }

    // As long as the body has no blows of its own it borrows those everybody knows.
    private Blow Dress(Blow wanted, bool isSecond)
        => Figure.Motion.Knows(wanted.Clip) ? wanted : Kind.IsThrower && !isSecond
            ? wanted with { Clip = "Throw", Impacts = [0.36f], Chain = 0.9f, End = 1.2f }
            : isSecond ? wanted with { Clip = "Rake", Impacts = [0.55f], Chain = 1.1f, End = 1.5f } : wanted with { Clip = "Hook", Impacts = [0.25f], Chain = 0.8f, End = 1.05f };

    private void Fight(float step)
    {
        if (blow is null || Figure.Motion.Act != blow.Clip)
        {
            World.Ring.Leave(this);
            rest = Kind.Patience;
            Enter(FoeState.Hunt);
            return;
        }

        float time = Figure.Motion.ActTime;
        float impact = blow.Impacts[0];

        if (time < impact)
        {
            if (Prey is { } prey && time < impact - 0.16f)
            {
                TurnTo(WayTo(prey.GlobalPosition), step, 7);
            }

            // A glint tells when the blow comes.
            if (!hasGlinted && time > impact - 0.42f)
            {
                hasGlinted = true;
                Transform3D hand = Figure.WeaponPlace;
                World.Effects.Flash(hand.Origin + (hand.Basis.Y.Normalized() * Figure.WeaponLength * 0.8f), new Color(1, 0.55f, 0.2f), 1.6f, 0.3f, 3);
                World.Effects.Glint(Figure, 0.36f);
            }

            // By the clock of the movement. Whoever is warned longer must not be leaped at from farther away.
            float leap = 0.3f;
            bool isLeaping = time > impact - leap;
            Drive = isLeaping && World.HasGround(GlobalPosition + (Ahead * 0.7f), 1.3f) ? Ahead * MathF.Min(strideLeft / leap * haste, 9) : Vector3.Zero;

            if (time > impact - 0.05f)
            {
                Figure.Motion.Hurry(1);
            }
        }
        else
        {
            Drive = Drive.MoveToward(Vector3.Zero, step * 40);

            if (!hasStruck)
            {
                hasStruck = true;
                World.Kit.Sounds.Play(Kind.IsThrower && blow.Stride <= 0 ? Noise.Throw : Noise.SwingHeavy, GlobalPosition, -2, Kind.Pitch);

                if (Kind.IsThrower && blow.Stride <= 0 && Prey is { } prey)
                {
                    World.Throw(this, prey, blow);
                }
                else
                {
                    World.Strike(this, blow);
                }
            }
        }

        if (time >= blow.End)
        {
            World.Ring.Leave(this);
            blow = null;
            rest = Kind.Patience * (0.7f + (World.Dice.NextSingle() * 0.8f)) * World.Rules.Warning;
            Figure.Motion.Rest(0.25f);
            Enter(FoeState.Hunt);
        }
    }

    private void Die(Hit hit)
    {
        Alight();
        Health = 0;
        Vector3 own = new Basis(Vector3.Up, -Yaw) * hit.Way;
        string[] ways = own.Z < 0 ? ["DieA", "DieC", "DieB"] : ["DieB", "DieC", "DieB"];
        string clip = Known(ways[World.Dice.Next(ways.Length)], "Die");
        Figure.Motion.Overlay(null, 0.05f);
        Figure.Motion.Perform(clip, 0.08f, clip == "Die" ? 1.5f : 1.1f, 0, -1, true);
        Figure.Face.Mood = Mood.Hurt;
        Figure.Ember(new Color(1, 0.4f, 0.12f));
        Thrust = hit.Way * hit.Push * (hit.Harm >= 40 ? 1.25f : 0.7f);
        World.Kit.Sounds.Play(Noise.FoeDeath, GlobalPosition, 0, Kind.Pitch);
        CollisionLayer = 0;
        Enter(FoeState.Dead);
        World.Tell(this);
    }

    // Whoever falls against a wall slides down it, or the body would lie half inside. Between two walls the pushes of both add up to rest, where giving way to the nearer one would throw it to and fro.
    private Vector3 OffWalls()
    {
        Vector3 low = GlobalPosition + new Vector3(0, 0.3f, 0);
        Vector3 off = Vector3.Zero;

        foreach (string bone in new[] { "Head", "LeftFoot", "RightFoot" })
        {
            Vector3 way = WayTo(Figure.Joint(bone).Origin);
            Vector3 end = low + way + (way.Normalized() * 0.3f);

            if (World.Ray(low, end) is { Normal.Y: < 0.5f } wall)
            {
                Vector3 outward = (wall.Normal with { Y = 0 }).Normalized();
                off += outward * (wall.Place - end).Dot(outward);
            }
        }

        Vector3 slide = (off * 9).LimitLength(3);
        return IsAtEdge(slide) ? Vector3.Zero : slide;
    }

    private string Known(string wanted, string usual)
        => Figure.Motion.Knows(wanted) ? wanted : usual;
}
