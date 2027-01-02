namespace Markwardt.MaximumMight;

/// <summary>The hero, first as an ordinary soldier and then as the champion the Heartquake made of him.</summary>
internal sealed partial class Hero : Actor
{
    /// <summary>Puts the hero into a world.</summary>
    /// <param name="world">The world.</param>
    /// <param name="pilot">Whoever decides what he does.</param>
    /// <param name="look">What he looks like.</param>
    /// <param name="isChampion">Whether he has been changed already.</param>
    public Hero(World world, IPilot pilot, HeroLook look, bool isChampion)
        : base(world, isChampion ? CastId.Champion : CastId.Soldier, Side.Kingdom, 0.42f, look)
    {
        this.pilot = pilot;
        this.look = look;
        IsChampion = isChampion;
        CollisionLayer = 2;
        CollisionMask = 1 | 16;
        trail = new BladeTrail(Figure, isChampion ? new Color(0.75f, 0.62f, 1) : new Color(0.8f, 0.85f, 0.95f));
        world.AddChild(trail);
    }

    private readonly IPilot pilot;
    private readonly BlowBook blows = new();
    private readonly float sprintSpeed = 8.8f;
    private readonly float walkSpeed = 1.95f;
    private readonly float guardSpeed = 1.6f;
    private readonly float jumpSpeed = 10.9f;
    private readonly float hangDrop = 2.42f;
    private readonly float pullTime = 0.22f;
    private HeroLook look;
    private BladeTrail trail;
    private HeroState state;
    private Blow? blow;
    private int combo;
    private int impacts;
    private int swung = -1;
    private float stateTime;
    private float strideLeft;
    private Vector3 strideWay;
    private float lightAge = 9;
    private float heavyAge = 9;
    private float jumpAge = 9;
    private float dodgeAge = 9;
    private bool wasBlocking;
    private float sinceGround;
    private float airTime;
    private float wedged;
    private Vector3 wedgedAt;
    private float fallFrom;
    private bool isJumpCut;
    private bool hasAirBlow;
    private float untouchable;
    private Vector3 rollWay;
    private Vector3 ledge;
    private Vector3 ledgeOut;
    private Vector3 climbFrom;
    private float regrab;
    private Vector3 pull;
    private float numb;
    private float comboRest;
    private Actor? rival;
    private float chooseIn;

    /// <summary>He strikes at something.</summary>
    public event Action<Blow>? Struck;

    /// <summary>Whether he has been changed already.</summary>
    public bool IsChampion { get; private set; }

    /// <summary>What he is busy with.</summary>
    public HeroState State => state;

    /// <summary>Whether the player steers him.</summary>
    public bool IsSteered { get; set; } = true;

    /// <summary>How fast he goes unless he walks or sprints, before the change as after it. The squad keeps to it too.</summary>
    public float JogSpeed { get; } = 6.3f;

    /// <summary>Whether he can strike and hold his guard up.</summary>
    public bool CanFight { get; set; } = true;

    /// <summary>Whether he is hurt but cannot die, because the story needs him.</summary>
    public bool IsKept { get; set; }

    /// <summary>Whether his guard is up.</summary>
    public bool IsGuarding => state == HeroState.Block;

    /// <summary>Whether nothing can hurt him at this moment.</summary>
    public bool IsUntouchable => untouchable > 0 || (state == HeroState.Dodge && stateTime < 0.42f);

    /// <summary>The last safe place he stood on.</summary>
    public (Vector3 Place, float Yaw) Safe { get; private set; }

    /// <summary>Whether he has just asked to open, take or use something.</summary>
    public bool HasActed { get; private set; }

    /// <summary>What the player wanted last.</summary>
    public Intent Wanted { get; private set; }

    /// <summary>How far he has fallen since he last had ground under his feet.</summary>
    public float Fallen => MathF.Max(0, fallFrom - GlobalPosition.Y);

    /// <summary>Whether he is caught in a gap where he neither falls nor stands, and cannot get out by himself.</summary>
    public bool IsWedged => wedged > 0.6f;

    /// <summary>Whether he is in a fight, so that he stands ready.</summary>
    public bool IsAlert { get; set; }

    /// <inheritdoc />
    protected override string Calm => IsAlert && Figure.Motion.Knows("Ready") ? "Ready" : "Idle";

    /// <inheritdoc />
    protected override Actor? Rival => state is HeroState.Acting or HeroState.Hang or HeroState.Climb or HeroState.Dead ? null : World.Camera.Target ?? rival;

    /// <inheritdoc />
    protected override bool IsOnFeet => state is HeroState.Attack or HeroState.Block or HeroState.Hurt;

    /// <inheritdoc />
    protected override float Weight => Fall < 0 ? 30 : isJumpCut ? 46 : 24.5f;

    /// <inheritdoc />
    protected override Noise StepNoise => World.StepNoiseAt(GlobalPosition, IsChampion);

    /// <summary>Gives him other colors, which he keeps when he is changed.</summary>
    /// <param name="next">The colors.</param>
    public void Tint(HeroLook next)
    {
        look = next;
        Figure.Tint(look);
    }

    /// <summary>Takes on the body of the champion.</summary>
    public void Rise()
    {
        IsChampion = true;
        Change(CastId.Champion, look);
        trail.QueueFree();
        trail = new BladeTrail(Figure, new Color(0.75f, 0.62f, 1));
        World.AddChild(trail);
    }

    /// <summary>Lets the story decide what he does, or gives him back to the player.</summary>
    /// <param name="isActing">Whether the story decides.</param>
    public void Act(bool isActing)
    {
        if (isActing)
        {
            Enter(HeroState.Acting);
            blow = null;
            trail.IsOn = false;
        }
        else if (state == HeroState.Acting)
        {
            Figure.Motion.Rest(0.25f);
            StandOrFall();
        }
    }

    /// <summary>Looks at somebody no longer, because they have left the world.</summary>
    /// <param name="who">Who has left.</param>
    public void Forget(Actor who)
        => rival = rival == who ? null : rival;

    /// <summary>Heals him.</summary>
    /// <param name="by">How much.</param>
    public void Mend(float by)
        => Health = MathF.Min(MaxHealth, Health + by);

    /// <summary>Puts him back on a safe place, after a fall.</summary>
    /// <param name="safe">The place, and which way he looks there.</param>
    public void Return((Vector3 Place, float Yaw) safe)
    {
        Safe = safe;
        Put(safe.Place, safe.Yaw);
        combo = 0;
        blow = null;
        trail.IsOn = false;
        Figure.Motion.Rest(0);
        Enter(HeroState.Free);
        untouchable = 1.5f;
        numb = 0.45f;
    }

    /// <summary>Remembers this place as a safe one.</summary>
    public void Keep()
        => Safe = (GlobalPosition, Yaw);

    /// <inheritdoc />
    public override void Put(Vector3 place, float yaw)
    {
        base.Put(place, yaw);
        fallFrom = place.Y;
        wedged = 0;
        Ease(1);
    }

    /// <inheritdoc />
    public override HitResult Suffer(Hit hit)
    {
        if (!IsAlive || state == HeroState.Acting || IsUntouchable)
        {
            return HitResult.Missed;
        }

        float harm = hit.Harm * World.Rules.Harm;
        bool isAhead = Ahead.Dot(-hit.Way) > 0.1f;

        if (state == HeroState.Block && isAhead && hit.From is not null)
        {
            Health = MathF.Max(IsKept ? 1 : 0, Health - (harm * 0.15f));
            Thrust = hit.Way * MathF.Min(hit.Push, 3);
            Figure.Motion.Perform(Figure.Motion.Knows("BlockHit") ? "BlockHit" : "Block", 0.08f, 1, 0, 0.3f);
            Figure.Motion.Knock(new Basis(Vector3.Up, -Yaw) * hit.Way, 0.5f);
            World.Camera.Shake(0.25f);
            Enter(HeroState.Block);

            if (IsAlive)
            {
                return HitResult.Blocked;
            }
        }
        else
        {
            Health = MathF.Max(IsKept ? 1 : 0, Health - harm);
            World.Camera.Shake(0.5f);
            Figure.Flash(new Color(1, 0.2f, 0.12f, 0.4f), 0.24f);
        }

        if (!IsAlive)
        {
            Die();
            return HitResult.Killed;
        }

        World.Kit.Sounds.Play(Noise.ManHurt, GlobalPosition, 0, Member.Pitch);
        untouchable = 0.65f;

        // The champion does not let a scratch stop a heavy blow, nor the climb out of a pit.
        if (state is HeroState.Hang or HeroState.Climb || (IsChampion && blow is { IsHeavy: true } && state == HeroState.Attack))
        {
            Figure.Motion.Knock(new Basis(Vector3.Up, -Yaw) * hit.Way, 0.7f);
            return HitResult.Landed;
        }

        Thrust = hit.Way * hit.Push;
        Figure.Motion.Perform(Random.Shared.NextSingle() < 0.5f ? "Hit" : "HitHead", 0.1f, IsChampion ? 1.15f : 0.85f);
        Figure.Face.Mood = Mood.Hurt;
        blow = null;
        trail.IsOn = false;
        Enter(HeroState.Hurt);
        return HitResult.Landed;
    }

    /// <inheritdoc />
    public override void Advance(float step)
    {
        Intent intent = IsSteered && state != HeroState.Acting && IsAlive ? pilot.Read(World) : default;

        // Whoever still holds the stick after a fall would run off the same edge before the picture is back.
        numb = intent.Move.LengthSquared() < 0.05f ? 0 : MathF.Max(0, numb - step);
        intent = numb > 0 ? default : intent;
        Wanted = intent;
        HasActed = intent.Act && state == HeroState.Free;
        lightAge = intent.Light ? 0 : lightAge + step;
        heavyAge = intent.Heavy ? 0 : heavyAge + step;
        jumpAge = intent.Jump ? 0 : jumpAge + step;

        // A roll that is asked for while a blow cannot be ended any more follows as soon as it can.
        dodgeAge = intent.Dodge ? 0 : state == HeroState.Attack && dodgeAge < 0.16f ? dodgeAge : dodgeAge + step;

        // The guard takes back a blow that was asked for just before, or he would strike once more in place of raising it.
        if (intent.IsBlock && !wasBlocking)
        {
            lightAge = intent.Light ? 0 : 9;
            heavyAge = intent.Heavy ? 0 : 9;
        }

        wasBlocking = intent.IsBlock;
        stateTime += step;
        untouchable = MathF.Max(0, untouchable - step);
        regrab = MathF.Max(0, regrab - step);
        comboRest -= step;

        if (comboRest <= 0 && state != HeroState.Attack)
        {
            combo = 0;
        }

        switch (state)
        {
            case HeroState.Free:
                Go(intent, step);
                break;

            case HeroState.Attack:
                Fight(intent, step);
                break;

            case HeroState.Block:
                Guard(intent, step);
                break;

            case HeroState.Dodge:
                Roll(step);
                break;

            case HeroState.Air:
                Soar(intent, step);
                break;

            case HeroState.Hang:
                Hang(intent, step);
                break;

            case HeroState.Climb:
                Climb();
                break;

            case HeroState.Hurt:
                Drive = Drive.MoveToward(Vector3.Zero, step * 30);

                if (stateTime > (IsChampion ? 0.28f : 0.42f))
                {
                    Figure.Motion.Rest(0.2f);
                    StandOrFall();
                }

                break;

            case HeroState.Acting:
                if (!Obey(step))
                {
                    Drive = Drive.MoveToward(Vector3.Zero, step * 20);
                    Attend(step);
                }

                Stride(step, Stance ?? "Idle");
                break;

            default:
                Drive = Drive.MoveToward(Vector3.Zero, step * 20);
                Expire();
                break;
        }

        if (state is not (HeroState.Hang or HeroState.Climb))
        {
            Move(step);
            Struggle(step);
            Watch();
        }
        else
        {
            Figure.Rotation = new Vector3(0, Yaw, 0);
            Figure.Motion.IsStanding = false;
        }

        Ease(step);
        Choose(step);
        Show(step);
        trail.Advance(step);
    }

    private void Enter(HeroState next)
    {
        if (state == HeroState.Block && next != HeroState.Block)
        {
            Figure.Motion.Overlay(null, 0.12f);
        }

        state = next;
        stateTime = 0;

        // What he felt in a fight or in the scene before does not stay on his face.
        if (next is HeroState.Free or HeroState.Acting)
        {
            Figure.Face.Mood = IsAlert ? Mood.Grim : Mood.Calm;
        }
    }

    // He watches whoever is the nearest before him, and does not look to and fro between two who are about as near.
    private void Choose(float step)
    {
        chooseIn -= step;

        if (chooseIn <= 0 || rival is { IsAlive: false })
        {
            chooseIn = 0.4f;
            rival = !IsAlert ? null : World.Foes.Where(foe => foe.IsAlive && foe.State != FoeState.Idle && WayTo(foe.GlobalPosition).Length() < 11 && WayTo(foe.GlobalPosition).Dot(Ahead) > 0)
                .MinBy(foe => WayTo(foe.GlobalPosition).Length() + (WayTo(foe.GlobalPosition).AngleTo(Ahead) * 2) - (foe == rival ? 1.5f : 0));
        }
    }

    // Whoever is stuck in a gap trembles a little, and even at the top of a jump nobody stays in one place for so long.
    private void Struggle(float step)
    {
        if (state == HeroState.Air && !IsOnFloor() && GlobalPosition.DistanceTo(wedgedAt) < 0.15f)
        {
            wedged += step;
            return;
        }

        wedged = 0;
        wedgedAt = GlobalPosition;
    }

    // Keeps the last place that is safe to come back to, and notices when the ground is gone.
    private void Watch()
    {
        if (IsOnFloor())
        {
            sinceGround = 0;
            fallFrom = GlobalPosition.Y;

            if (state is HeroState.Free or HeroState.Block && World.IsSafe(GlobalPosition))
            {
                Safe = (GlobalPosition, Yaw);
            }

            return;
        }

        sinceGround += (float)World.Step;
        fallFrom = MathF.Max(fallFrom, GlobalPosition.Y);

        if (state is HeroState.Free or HeroState.Block && sinceGround > 0.1f)
        {
            FallOff();
        }
    }

    private void StandOrFall()
    {
        // Whoever was put somewhere a moment ago has not touched the floor yet.
        if (IsOnFloor() || World.HasGround(GlobalPosition, 0.3f))
        {
            Enter(HeroState.Free);
        }
        else
        {
            FallOff();
        }
    }

    // He falls without having jumped.
    private void FallOff()
    {
        airTime = 0;
        isJumpCut = false;
        hasAirBlow = true;
        Figure.Motion.Repeat("Airborne", 0.25f);
        Enter(HeroState.Air);
    }

    private void Go(Intent intent, float step)
    {
        Figure.Face.Mood = IsAlert ? Mood.Grim : Mood.Calm;
        Vector3 move = intent.Move;
        float strength = MathF.Min(move.Length(), 1);
        bool isSprinting = intent.IsSprint && IsChampion && strength > 0.55f;
        float speed = strength < 0.12f ? 0 : isSprinting ? sprintSpeed : intent.IsWalk || strength <= 0.55f ? walkSpeed : JogSpeed;
        Vector3 goal = speed > 0 ? move.Normalized() * speed : Vector3.Zero;
        Drive = Drive.MoveToward(goal, step * (speed > 0 ? 38 : 46));

        if (speed > 0)
        {
            // Whoever has locked on somebody goes around them without turning away, as long as he does not run off.
            Vector3 toward = World.Camera.Target is { IsAlive: true } target && !isSprinting && Drive.Length() < JogSpeed + 0.5f && move.Normalized().Dot(WayTo(target.GlobalPosition).Normalized()) > 0.3f ? WayTo(target.GlobalPosition) : move;
            TurnTo(toward, step, IsChampion ? 13 : 9);
        }
        else if (World.Camera.Target is { IsAlive: true } watched)
        {
            TurnTo(WayTo(watched.GlobalPosition), step, 9);
        }

        Stride(step, Stance ?? Calm);

        if (!TryBreak(intent) && !CheckBlow(intent) && intent.IsBlock && CanFight)
        {
            StartBlock();
        }
    }

    // A jump or a roll ends whatever can be ended.
    private bool TryBreak(Intent intent)
    {
        if (!IsChampion)
        {
            return false;
        }

        if (jumpAge < 0.16f && sinceGround < 0.12f)
        {
            Jump(intent);
            return true;
        }

        if (dodgeAge < 0.16f && IsOnFloor())
        {
            StartRoll(intent);
            return true;
        }

        return false;
    }

    private bool CheckBlow(Intent intent)
    {
        if (!CanFight)
        {
            return false;
        }

        if (heavyAge < 0.22f && IsChampion)
        {
            heavyAge = 9;
            Strike(combo > 0 ? blows.Finisher : blows.Heavy, intent);
            combo = 0;
            return true;
        }

        if (lightAge < 0.22f || (heavyAge < 0.22f && !IsChampion))
        {
            lightAge = 9;
            heavyAge = 9;
            Blow next = IsChampion ? blows.Lights[combo % blows.Lights.Count] : blows.Swing;
            combo = IsChampion ? combo + 1 : 0;
            Strike(next, intent);
            return true;
        }

        return false;
    }

    private void Strike(Blow next, Intent intent)
    {
        blow = Known(next);
        impacts = 0;
        swung = -1;
        Figure.Motion.Perform(blow.Clip, 0.09f, blow.Speed, blow.From, -1, false, 0.28f);
        Figure.Face.Mood = Mood.Grim;
        Vector3 wish = intent.Move.LengthSquared() > 0.05f ? intent.Move.Normalized() : Ahead;
        Vector3 aim = wish;
        strideLeft = intent.Move.LengthSquared() > 0.05f ? blow.Stride * 0.6f : blow.Stride * 0.15f;

        // The blow leans toward whoever he means.
        if (World.Aim(this, wish, blow.Reach + blow.Stride + 0.6f) is { } foe)
        {
            Vector3 way = WayTo(foe.GlobalPosition);
            aim = way.Normalized();
            (rival, chooseIn) = (foe, 1);
            strideLeft = Math.Clamp(way.Length() - (blow.Reach * 0.62f), 0, blow.Stride);
        }

        strideWay = aim;
        Enter(HeroState.Attack);
        Struck?.Invoke(blow);

        if (Random.Shared.NextSingle() < (blow.IsHeavy ? 0.9f : IsChampion ? 0.45f : 0.6f))
        {
            World.Kit.Sounds.Play(Noise.ManEffort, GlobalPosition, blow.IsHeavy ? 0 : -4, Member.Pitch);
        }
    }

    // A body that does not know a movement yet uses the nearest one that every body knows.
    private Blow Known(Blow wanted)
        => Figure.Motion.Knows(wanted.Clip) ? wanted : wanted.Clip switch
        {
            "Heavy1" => wanted with { Clip = "Smash", Impacts = [0.36f] },
            "Heavy2" => wanted with { Clip = "Light3", From = 0.3f, Impacts = [0.64f], End = 1.2f },
            _ => wanted with { Clip = "Light2", Impacts = [0.24f], Chain = 0.46f, End = 0.8f }
        };

    private void Fight(Intent intent, float step)
    {
        if (blow is null)
        {
            Enter(HeroState.Free);
            return;
        }

        float time = Figure.Motion.Act == blow.Clip ? Figure.Motion.ActTime : blow.End;
        float first = blow.Impacts[0];

        if (time < first)
        {
            TurnTo(strideWay, step, 22);
            float left = MathF.Max((first - time) / blow.Speed, step);
            bool isAtEdge = IsOnFloor() && !World.HasGround(GlobalPosition + (strideWay * 0.5f), 1.3f);
            Drive = isAtEdge ? Vector3.Zero : strideWay * MathF.Min(strideLeft / left, 11);
            strideLeft = MathF.Max(0, strideLeft - (Drive.Length() * step));
        }
        else
        {
            Drive = Drive.MoveToward(Vector3.Zero, step * 40);
        }

        trail.IsOn = blow.Impacts.Any(impact => time > impact - blow.Sweep && time < impact + 0.1f);

        while (impacts < blow.Impacts.Length && time >= blow.Impacts[impacts] - 0.1f)
        {
            if (time < blow.Impacts[impacts])
            {
                if (swung != impacts)
                {
                    swung = impacts;
                    World.Kit.Sounds.Play(blow.Noise, GlobalPosition, 0, IsChampion ? 0.94f : 1.05f);
                }

                break;
            }

            swung = -1;
            impacts++;
            World.Strike(this, blow);
        }

        if (time >= blow.Chain)
        {
            comboRest = 0.45f;

            if (TryBreak(intent) || CheckBlow(intent))
            {
                return;
            }

            if (intent.IsBlock)
            {
                Figure.Motion.Rest(0.12f);
                StartBlock();
                return;
            }
        }
        else if (time < first - 0.12f && IsChampion && dodgeAge < 0.1f)
        {
            StartRoll(intent);
            return;
        }

        if (time >= blow.End || (time >= blow.Chain && intent.Move.LengthSquared() > 0.2f && time > blow.Chain + 0.1f))
        {
            blow = null;
            trail.IsOn = false;
            Figure.Motion.Rest(0.25f);
            Enter(HeroState.Free);
        }
    }

    private void StartBlock()
    {
        combo = 0;
        blow = null;
        trail.IsOn = false;
        World.Kit.Sounds.Play(Noise.Swing, GlobalPosition, -10, 1.3f);
        Enter(HeroState.Block);
    }

    private void Guard(Intent intent, float step)
    {
        Vector3 move = intent.Move;
        Actor? foe = World.Camera.Target ?? Opponent(move);
        Drive = Drive.MoveToward(move * guardSpeed, step * 24);

        if (foe is not null)
        {
            TurnTo(WayTo(foe.GlobalPosition), step, 11);
        }
        else if (move.LengthSquared() > 0.05f)
        {
            TurnTo(move, step, 8);
        }

        if (Drive.Length() > 0.3f)
        {
            Tread(step, "Walk", MathF.Min(Drive.Length(), Pace + 0.6f), false, true, 0.18f);
            Figure.Motion.Overlay("Block", 0.12f);
        }
        else
        {
            Figure.Motion.Repeat("Block", 0.12f);
            Figure.Motion.Overlay(null, 0.12f);
        }

        bool isStruck = Figure.Motion.Act == "BlockHit";

        if (TryBreak(intent) || (!isStruck && CheckBlow(intent)))
        {
            Figure.Motion.Overlay(null, 0.1f);
        }
        else if (!intent.IsBlock && stateTime > 0.18f && !isStruck)
        {
            Figure.Motion.Overlay(null, 0.15f);
            Enter(HeroState.Free);
        }
    }

    // Whoever pushes toward an enemy wants the guard there. Any other way he steps while he keeps facing the one before him, and he never turns his back to a blow for somebody who does not strike.
    private Actor? Opponent(Vector3 move)
    {
        Actor? before = World.Aim(this, Ahead, 6);
        Actor? pushed = move.LengthSquared() > 0.05f && World.Aim(this, move, 4.5f) is { } foe && WayTo(foe.GlobalPosition).AngleTo(move) < 0.6f ? foe : null;
        return pushed is null || (IsStruckAt(before) && !IsStruckAt(pushed)) ? before : pushed;
    }

    private bool IsStruckAt(Actor? by)
        => by is Foe { State: FoeState.Attack } foe && foe.Prey == this;

    private void StartRoll(Intent intent)
    {
        dodgeAge = 9;
        combo = 0;
        blow = null;
        trail.IsOn = false;
        rollWay = intent.Move.LengthSquared() > 0.05f ? intent.Move.Normalized() : Ahead;
        Figure.Motion.Overlay(null, 0.08f);
        Figure.Motion.Perform("Roll", 0.07f, 1.75f, 0.12f, 1.2f, false, 0.2f);
        World.Kit.Sounds.Play(Noise.Roll, GlobalPosition);
        World.Scuff(GlobalPosition, 0.6f);
        Enter(HeroState.Dodge);
    }

    private void Roll(float step)
    {
        float share = stateTime / 0.62f;
        TurnTo(rollWay, step, 32);
        Drive = rollWay * (share < 0.7f ? 9.2f : Mathf.Lerp(9.2f, 3.2f, (share - 0.7f) / 0.3f));

        if (share >= 1)
        {
            StandOrFall();
        }
        else if (share > 0.3f && !IsOnFloor() && sinceGround > 0.16f)
        {
            Figure.Motion.Rest(0.2f);
            FallOff();
        }
    }

    private void Jump(Intent intent)
    {
        jumpAge = 9;
        combo = 0;
        blow = null;
        trail.IsOn = false;
        Fall = jumpSpeed;
        sinceGround = 1;
        airTime = 0;
        isJumpCut = false;
        hasAirBlow = true;
        Vector3 move = intent.Move;

        if (move.LengthSquared() > 0.05f)
        {
            Drive = move.Normalized() * MathF.Max(Drive.Length(), move.Length() * JogSpeed);
        }

        Figure.Motion.Overlay(null, 0.08f);
        Figure.Motion.Repeat("Airborne", 0.2f);
        Figure.Motion.Perform("Leap", 0.06f, 1.5f, 0.18f, 0.75f, false, 0.25f);
        World.Kit.Sounds.Play(Noise.Jump, GlobalPosition);
        World.Scuff(GlobalPosition, 0.5f);

        if (Random.Shared.NextSingle() < 0.35f)
        {
            World.Kit.Sounds.Play(Noise.ManEffort, GlobalPosition, -6, Member.Pitch);
        }

        // The floor must not hold him back in the first moment.
        Position += new Vector3(0, 0.06f, 0);
        Enter(HeroState.Air);
    }

    private void Soar(Intent intent, float step)
    {
        airTime += step;
        Vector3 move = intent.Move;
        float speed = MathF.Max(JogSpeed, Drive.Length());
        Drive = Drive.MoveToward(move.LengthSquared() > 0.03f ? move.Normalized() * speed * MathF.Min(1, move.Length()) : Vector3.Zero, step * (move.LengthSquared() > 0.03f ? 20 : 9));

        if (move.LengthSquared() > 0.05f && blow is null)
        {
            TurnTo(move, step, airTime < 0.15f ? 30 : 9);
        }

        // Close to a ledge above him he rises first, or he would slip under it and hit his head.
        Drive = Fall > 0 && Drive.LengthSquared() > 0.01f && IsUnderEdge(Drive.Normalized()) ? Vector3.Zero : Drive;

        // Letting go of the button early makes a lower jump.
        if (Fall > 3 && !intent.IsJumpHeld && airTime > 0.1f)
        {
            isJumpCut = true;
        }

        if (jumpAge < 0.12f && sinceGround < 0.13f && IsChampion)
        {
            Jump(intent);
            return;
        }

        if (IsChampion && CanFight && hasAirBlow && (lightAge < 0.2f || heavyAge < 0.2f))
        {
            lightAge = heavyAge = 9;
            hasAirBlow = false;
            blow = Known(blows.Air);
            impacts = 0;
            Figure.Motion.Perform(blow.Clip, 0.07f, 1.15f, blow.From, -1, false, 0.2f);
            World.Kit.Sounds.Play(Noise.Swing, GlobalPosition);
        }

        if (blow is not null)
        {
            float time = Figure.Motion.Act == blow.Clip ? Figure.Motion.ActTime : blow.End;
            trail.IsOn = time < blow.Impacts[0] + 0.12f;

            if (impacts == 0 && time >= blow.Impacts[0])
            {
                impacts = 1;
                World.Strike(this, blow);
            }

            if (time >= blow.End)
            {
                blow = null;
                trail.IsOn = false;
            }
        }

        if (IsOnFloor() && Fall <= 0 && airTime > 0.06f)
        {
            Land(intent);
            return;
        }

        if (IsChampion && regrab <= 0 && Fall < 4.5f && airTime > 0.12f && World.FindLedge(GlobalPosition, move.LengthSquared() > 0.05f ? move.Normalized() : Ahead, hangDrop) is { } found)
        {
            Grab(found.Place, found.Out);
        }
    }

    private void Land(Intent intent)
    {
        float height = fallFrom - GlobalPosition.Y;

        // A blow that the ground has cut short is struck on the ground, unless he wants his guard by now.
        lightAge = blow is not null && impacts == 0 && !intent.IsBlock ? 0 : lightAge;
        blow = null;
        trail.IsOn = false;
        bool isHard = height > 3.2f;
        World.Kit.Sounds.Play(isHard ? Noise.LandHeavy : Noise.Land, GlobalPosition, IsChampion ? 0 : -4);
        World.Scuff(GlobalPosition, isHard ? 1.4f : 0.8f);

        if (StepNoise == Noise.StepWater)
        {
            World.Kit.Sounds.Play(StepNoise, GlobalPosition, 2);
        }

        if (isHard)
        {
            World.Camera.Shake(0.35f);
        }

        if (intent.Move.LengthSquared() < 0.05f || isHard)
        {
            Figure.Motion.Perform("Land", 0.06f, isHard ? 1.5f : 2, 0.1f, 0.75f, false, 0.25f);
        }
        else
        {
            Figure.Motion.Rest(0.12f);
        }

        Enter(HeroState.Free);
    }

    // Whether the next bit of the way leads under something thin that he could get on top of.
    private bool IsUnderEdge(Vector3 way)
    {
        Vector3 up = new(0, 1.3f, 0);
        Vector3 crown = GlobalPosition + new Vector3(0, Figure.Height - 0.3f, 0);
        Vector3 next = crown + (way * (Radius + 0.12f));
        return World.Ray(crown, crown + up) is null
            && World.Ray(next, next + up) is { Normal.Y: < -0.7f } under
            && World.Ray(under.Place + Vector3.Up, under.Place + new Vector3(0, 0.05f, 0)) is { Normal.Y: > 0.8f };
    }

    private void Grab(Vector3 place, Vector3 outward)
    {
        Vector3 before = Position;
        ledge = place;
        ledgeOut = outward;
        Drive = Vector3.Zero;
        Thrust = Vector3.Zero;
        Fall = 0;
        blow = null;
        trail.IsOn = false;
        Yaw = MathF.Atan2(-outward.X, -outward.Z);
        Position = place + (outward * (Radius + 0.04f)) - new Vector3(0, hangDrop, 0);
        pull = before - Position;
        Figure.Position = pull;
        Figure.Motion.Rest(0.1f);
        Figure.Motion.Repeat(Figure.Motion.Knows("Hang") ? "Hang" : "Airborne", 0.1f);
        World.Kit.Sounds.Play(Noise.Grab, GlobalPosition);
        World.Effects.Dust(place, 0.4f);
        Enter(HeroState.Hang);
    }

    // The body hangs at once, and what is seen of it follows, or every grab would be a jolt. Scenes move the figure too, and are left alone.
    private void Ease(float step)
    {
        if (pull != Vector3.Zero)
        {
            pull = pull.MoveToward(Vector3.Zero, step * 5.5f);
            Figure.Position = pull;
        }
    }

    private void Hang(Intent intent, float step)
    {
        // A ledge that breaks away takes him with it.
        if (World.FindLedge(GlobalPosition + new Vector3(0, 0.02f, 0), -ledgeOut, hangDrop) is null && stateTime > 0.1f && !World.HasGround(ledge - (ledgeOut * 0.3f), 0.6f))
        {
            Drop();
            return;
        }

        float toward = intent.Move.Dot(-ledgeOut);

        if (stateTime > 0.16f && (jumpAge < 0.2f || toward > 0.5f))
        {
            jumpAge = 9;
            climbFrom = GlobalPosition;
            Figure.Motion.Repeat("Idle", 0.1f);
            Figure.Motion.Perform("Climb", pullTime, 1.35f, 0, -1, true);
            World.Kit.Sounds.Play(Noise.ManEffort, GlobalPosition, -4, Member.Pitch);
            Enter(HeroState.Climb);
        }
        else if (stateTime > 0.2f && (toward < -0.6f || dodgeAge < 0.15f))
        {
            dodgeAge = 9;
            Drop();
        }
    }

    private void Drop()
    {
        regrab = 0.5f;
        airTime = 0.2f;
        fallFrom = GlobalPosition.Y;
        Position += ledgeOut * 0.12f;
        Figure.Motion.Repeat("Airborne", 0.2f);
        Enter(HeroState.Air);
    }

    // The clip climbs over something as high as his chest, with the hands on top of it. He is drawn up to there just as he changes from hanging to climbing, and then goes the way of the clip, so that the hands stay on the edge.
    private void Climb()
    {
        Animator motion = Figure.Motion;
        float length = motion.LengthOf("Climb");
        float time = motion.Act == "Climb" ? motion.ActTime : length;
        Vector3 whole = motion.WayOf("Climb", length);
        Vector3 way = motion.WayOf("Climb", time);
        Vector3 top = ledge - (ledgeOut * (Radius + 0.12f));
        float up = Mathf.SmoothStep(0, 1, Math.Clamp(stateTime / pullTime, 0, 1));
        float over = Mathf.SmoothStep(0, 1, Math.Clamp(way.Z / whole.Z, 0, 1));
        Position = new Vector3(Mathf.Lerp(climbFrom.X, top.X, over), Mathf.Lerp(climbFrom.Y, top.Y + 0.03f - whole.Y + way.Y, up), Mathf.Lerp(climbFrom.Z, top.Z, over));

        if (time >= length)
        {
            Fall = -1;
            fallFrom = GlobalPosition.Y;
            sinceGround = 0;
            Figure.Motion.Rest(0.22f);
            Enter(HeroState.Free);
        }
    }

    private void Die()
    {
        blow = null;
        trail.IsOn = false;
        Drive = Vector3.Zero;
        Figure.Motion.Overlay(null, 0.1f);
        Figure.Motion.Perform("Die", 0.1f, 1, 0, -1, true);
        Figure.Face.Mood = Mood.Hurt;
        World.Kit.Sounds.Play(Noise.ManDeath, GlobalPosition, 0, Member.Pitch);
        Enter(HeroState.Dead);
    }
}
