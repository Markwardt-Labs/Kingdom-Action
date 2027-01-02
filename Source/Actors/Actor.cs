namespace Markwardt.MaximumMight;

/// <summary>Somebody in the world: a body with a figure, that stands on the ground, has health and can be sent somewhere.</summary>
internal abstract partial class Actor : CharacterBody3D
{
    /// <summary>Puts somebody into a world.</summary>
    /// <param name="world">The world.</param>
    /// <param name="who">Who.</param>
    /// <param name="side">Whose side they are on.</param>
    /// <param name="radius">How wide the body is, from its middle.</param>
    /// <param name="look">The colors of the hero, or null.</param>
    protected Actor(World world, CastId who, Side side, float radius, HeroLook? look = null)
    {
        World = world;
        Side = side;
        Radius = radius;
        Name = who.ToString();
        Figure = world.Kit.Figures.Make(who, look);
        Figure.ProcessMode = ProcessModeEnum.Inherit;
        AddChild(Figure);
        capsule = new CapsuleShape3D { Radius = radius, Height = MathF.Max(Figure.Height, radius * 2.1f) };
        shape = new CollisionShape3D { Shape = capsule, Position = new Vector3(0, capsule.Height * 0.5f, 0) };
        AddChild(shape);
        CollisionLayer = side == Side.Kingdom ? 8u : 4u;
        CollisionMask = 1;
        FloorSnapLength = 0.35f;
        FloorMaxAngle = Mathf.DegToRad(50);
        SafeMargin = 0.015f;
        PlatformOnLeave = PlatformOnLeaveEnum.DoNothing;
        Guide = new Guide(this);

        // Finding out the paces of a model takes a moment, which would be felt at the first step.
        Figure.Motion.ShareOf("Walk", "Run", 0);
    }

    private readonly CapsuleShape3D capsule;
    private readonly CollisionShape3D shape;
    private readonly Queue<Flight> flights = new();
    private Vector3 flownFrom;
    private float flown;
    private float steps;
    private int stepsBefore;
    private float hurry;
    private bool isBacking;
    private Actor? watched;
    private bool isInSight;
    private float lookIn;

    /// <summary>The world they are in.</summary>
    public World World { get; }

    /// <summary>Whose side they are on.</summary>
    public Side Side { get; }

    /// <summary>The body.</summary>
    public Figure Figure { get; private set; }

    /// <summary>How wide the body is, from its middle.</summary>
    public float Radius { get; }

    /// <summary>What they are called in the game.</summary>
    public CastMember Member => Figure.Member;

    /// <summary>The most health they can have.</summary>
    public float MaxHealth { get; init; } = 100;

    /// <summary>The health they have.</summary>
    public float Health { get; set; } = 100;

    /// <summary>Whether they live.</summary>
    public bool IsAlive => Health > 0;

    /// <summary>Which way they look, as a turn around the vertical.</summary>
    public float Yaw { get; set; }

    /// <summary>Which way they look.</summary>
    public Vector3 Ahead => new(MathF.Sin(Yaw), 0, MathF.Cos(Yaw));

    /// <summary>Where they want to go, in meters in a second.</summary>
    public Vector3 Drive { get; protected set; }

    /// <summary>How fast they fall, or rise when it is more than zero.</summary>
    public float Fall { get; protected set; }

    /// <summary>What throws them about, in meters in a second. It goes away by itself.</summary>
    public Vector3 Thrust { get; set; }

    /// <summary>How fast they really go over the ground.</summary>
    public float Pace { get; private set; }

    /// <summary>The middle of the body.</summary>
    public Vector3 Middle => GlobalPosition + new Vector3(0, Figure.Height * 0.55f, 0);

    /// <summary>Somewhere they have been sent, or null.</summary>
    public Errand? Errand { get; protected set; }

    /// <summary>Whether they follow the line of a leap, a climb or a fall.</summary>
    public bool IsFlying => flights.Count > 0;

    /// <summary>What leads them around corners and over stairs.</summary>
    protected Guide Guide { get; }

    /// <summary>What they do when they stand still, or null for what they usually do.</summary>
    public string? Stance { get; set; }

    /// <summary>What they turn to while the story decides what they do and they stand still, or null for nothing.</summary>
    public Vector3? Gaze { get; set; }

    /// <summary>The place that eyes and head turn to because of what is said or told, or null for nothing. Whoever fights looks at the enemy instead.</summary>
    public Vector3? Heeded { get; set; }

    /// <summary>Whether they stand still in the middle of what they do, as in a held breath.</summary>
    public bool IsFrozen { get; set; }

    /// <summary>The loop they stand in when they are not in a fight.</summary>
    protected virtual string Calm => "Idle";

    /// <summary>Whoever they fight and keep an eye on, or null for nobody.</summary>
    protected abstract Actor? Rival { get; }

    /// <summary>Whether they stay on their feet in the act they are busy with, such as a blow, so that the feet keep to the ground.</summary>
    protected abstract bool IsOnFeet { get; }

    /// <summary>How fast falling gets faster.</summary>
    protected virtual float Weight => 24;

    /// <summary>What their steps sound like.</summary>
    protected virtual Noise StepNoise => World.StepNoiseAt(GlobalPosition, false);

    /// <summary>Puts them somewhere at once.</summary>
    /// <param name="place">Where the feet stand.</param>
    /// <param name="yaw">Which way they look.</param>
    public virtual void Put(Vector3 place, float yaw)
    {
        Position = place;
        Yaw = yaw;
        Fall = 0;
        Thrust = Vector3.Zero;
        Drive = Vector3.Zero;
        Errand = null;
        flights.Clear();
        Figure.Rotation = new Vector3(0, yaw, 0);
        Figure.Settle();
        ResetPhysicsInterpolation();
    }

    /// <summary>Sends them somewhere.</summary>
    /// <param name="goal">Where to.</param>
    /// <param name="speed">How fast, in meters in a second.</param>
    /// <param name="near">How near is near enough.</param>
    /// <returns>The errand, which knows when it is done.</returns>
    public Errand Send(Vector3 goal, float speed, float near = 0.25f)
        => Errand = new Errand(goal, speed, near);

    /// <summary>Takes back where they have been sent.</summary>
    public void Stay()
        => Errand = null;

    /// <summary>Lets them leap, climb or fall along lines that are followed one after the other.</summary>
    /// <param name="legs">The lines.</param>
    public void Fly(params Flight[] legs)
    {
        bool isNew = !IsFlying;
        Errand = null;
        IsFrozen = false;

        foreach (Flight leg in legs)
        {
            flights.Enqueue(leg);
        }

        if (isNew)
        {
            Launch(null);
        }
    }

    /// <summary>Ends the line they follow, so that they go on by themselves from where they are.</summary>
    protected void Alight()
        => flights.Clear();

    /// <summary>Hops, just high enough to get over a sill.</summary>
    public void Hop()
        => Fall = 5;

    /// <summary>Turns toward something.</summary>
    /// <param name="way">Which way.</param>
    /// <param name="step">The seconds that pass.</param>
    /// <param name="speed">How fast.</param>
    public void TurnTo(Vector3 way, float step, float speed = 12)
    {
        if (new Vector2(way.X, way.Z).LengthSquared() > 0.0001f)
        {
            Yaw = Mathf.LerpAngle(Yaw, MathF.Atan2(way.X, way.Z), 1 - MathF.Exp(-speed * step));
        }
    }

    /// <summary>Turns toward a place at once.</summary>
    /// <param name="place">The place.</param>
    public void Face(Vector3 place)
        => Yaw = MathF.Atan2(place.X - GlobalPosition.X, place.Z - GlobalPosition.Z);

    /// <summary>Measures the way to a place over the ground.</summary>
    /// <param name="place">The place.</param>
    /// <returns>The way, without its height.</returns>
    public Vector3 WayTo(Vector3 place)
        => (place - GlobalPosition) with { Y = 0 };

    /// <summary>Is struck.</summary>
    /// <param name="hit">With what.</param>
    /// <returns>What came of it.</returns>
    public abstract HitResult Suffer(Hit hit);

    /// <summary>Lets time pass.</summary>
    /// <param name="step">The seconds.</param>
    public abstract void Advance(float step);

    /// <summary>Takes on another body in the same place.</summary>
    /// <param name="who">Whose.</param>
    /// <param name="look">The colors of the hero, or null.</param>
    protected void Change(CastId who, HeroLook? look)
    {
        Figure old = Figure;
        Figure = World.Kit.Figures.Make(who, look);
        AddChild(Figure);
        Figure.Rotation = old.Rotation;
        old.QueueFree();
        RemoveChild(old);
        capsule.Height = Figure.Height;
        shape.Position = new Vector3(0, capsule.Height * 0.5f, 0);
    }

    /// <summary>Goes where they want to and where they are thrown, and falls.</summary>
    /// <param name="step">The seconds that pass.</param>
    protected void Move(float step)
    {
        if (flights.TryPeek(out Flight? leg))
        {
            Soar(leg, step);
            return;
        }

        Vector3 before = GlobalPosition;
        Fall = IsOnFloor() && Fall <= 0 ? -1.5f : MathF.Max(Fall - (Weight * step), -26);
        float frame = MathF.Max((float)GetProcessDeltaTime(), 0.0001f);
        Vector3 flow = Drive + Thrust;
        Velocity = (new Vector3(flow.X, Fall, flow.Z) * step) / frame;
        MoveAndSlide();

        if (Fall > 0 && IsOnCeiling())
        {
            Fall = 0;
        }

        Thrust = Thrust.MoveToward(Vector3.Zero, step * (IsOnFloor() ? 22 : 6));
        Pace = ((GlobalPosition - before) with { Y = 0 }).Length() / MathF.Max(step, 0.0001f);
        Figure.Rotation = new Vector3(0, Yaw, 0);
        bool isStanding = IsOnFloor() && (Figure.Motion.Act is null ? Figure.Motion.Loop is "Idle" or "Ready" or "Walk" or "Run" or "GuardWalk" or "CarryWalk" or "Block" or "Guard" : IsOnFeet);
        Figure.Motion.IsStanding = isStanding;
        Figure.Motion.Place = new Transform3D(new Basis(Vector3.Up, Yaw), GlobalPosition);
        Figure.Motion.Footing = isStanding && GetFloorNormal().Y < 0.995f ? new Vector2(Under("LeftFoot"), Under("RightFoot")) : Vector2.Zero;
    }

    /// <summary>Goes on with the errand, if there is one.</summary>
    /// <param name="step">The seconds that pass.</param>
    /// <returns>Whether there was one.</returns>
    protected bool Obey(float step)
    {
        if (Errand is not { } errand || IsFlying)
        {
            return false;
        }

        float far = WayTo(errand.Goal).Length();
        Vector3 course = Guide.Toward(errand.Goal, step);

        if (far <= errand.Near || errand.Has(step, Guide.Left))
        {
            errand.IsDone = true;
            Errand = null;
            Drive = Vector3.Zero;
            return false;
        }

        float speed = errand.Near > 0.5f ? errand.Speed : MathF.Min(errand.Speed, (Guide.Left * 4) + 0.7f);
        Drive = Drive.MoveToward(course * speed, step * 24);
        TurnTo(course, step, 9);
        return true;
    }

    /// <summary>Closes the eyes of whoever has died, once the body lies still.</summary>
    protected void Expire()
    {
        if (Figure.Motion.Act is not { } fall || Figure.Motion.ActTime >= Figure.Motion.LengthOf(fall) - 0.05f)
        {
            Figure.Face.Mood = Mood.Asleep;
        }
    }

    /// <summary>Shows the body as it is then, with the eyes on whoever they fight, or else on what they heed.</summary>
    /// <param name="step">The seconds that pass.</param>
    protected void Show(float step)
    {
        Actor? rival = Rival is { IsAlive: true } other ? other : null;
        lookIn -= step;

        if (rival != watched || lookIn <= 0)
        {
            // Nobody stares through a wall. Not all of them look up in the same moment.
            lookIn = 0.3f + (Random.Shared.NextSingle() * 0.2f);
            watched = rival;
            isInSight = rival is not null && World.Sees(this, rival);
        }

        Figure.Watched = !IsAlive ? null : rival is not null && isInSight ? rival.Figure.HeadPlace : Heeded;
        Figure.Motion.TakeDrift();
        Figure.Advance(step);
    }

    /// <summary>Turns to whatever they are to look at.</summary>
    /// <param name="step">The seconds that pass.</param>
    protected void Attend(float step)
    {
        if (Gaze is { } gaze)
        {
            TurnTo(WayTo(gaze), step, 5);
        }
    }

    /// <summary>Shows the steps that fit how fast they go.</summary>
    /// <param name="step">The seconds that pass.</param>
    /// <param name="calm">What to do when standing still.</param>
    protected void Stride(float step, string calm)
    {
        if (IsFlying)
        {
            return;
        }

        Animator motion = Figure.Motion;
        float speed = MathF.Min(Drive.Length(), Pace + 0.6f);

        if (speed < 0.25f)
        {
            motion.Repeat(calm, 0.22f);
            return;
        }

        // Full hands do not swing, and nobody runs with them.
        bool isLaden = calm == "CarryStone" && motion.Knows("CarryWalk");
        string gait = isLaden ? "CarryWalk" : "Walk";
        float rate = Tread(step, gait, speed, !isLaden, false, 0.18f);

        // Two steps in every round of a gait.
        steps += step * rate / Mathf.Lerp(motion.LengthOf(gait), motion.LengthOf("Run"), hurry) * 2;

        if ((int)steps != stepsBefore && IsOnFloor())
        {
            stepsBefore = (int)steps;
            World.Kit.Sounds.Play(StepNoise, GlobalPosition, hurry > 0.5f ? -4 : -9);
            World.Tread(GlobalPosition, hurry);
        }
    }

    /// <summary>Lets the feet go where the body goes and as fast, whichever way it looks.</summary>
    /// <param name="step">The seconds that pass.</param>
    /// <param name="gait">How they walk.</param>
    /// <param name="speed">How fast, in meters in a second.</param>
    /// <param name="canRun">Whether they run when they are fast.</param>
    /// <param name="isWatching">Whether they keep looking at somebody, so that they go backward rather than turn around.</param>
    /// <param name="fade">The seconds it takes to get there from something else.</param>
    /// <returns>How fast the steps are played.</returns>
    protected float Tread(float step, string gait, float speed, bool canRun, bool isWatching, float fade)
    {
        Animator motion = Figure.Motion;
        float wanted = canRun ? motion.ShareOf(gait, "Run", speed) : 0;

        // Whoever is stopped by a wall falls out of a run, and does not change from one frame to the next.
        hurry = motion.Loop == gait || motion.Loop == "Run" ? Mathf.MoveToward(hurry, wanted, step * 8) : wanted;
        float pace = MathF.Max(canRun ? motion.PaceOf(gait, "Run", hurry) : motion.PaceOf(gait), 0.7f);
        Vector3 own = new Basis(Vector3.Up, -Yaw) * Drive;
        float aside = MathF.Atan2(own.X, own.Z);
        isBacking = isWatching && MathF.Abs(aside) > (isBacking ? 1.4f : 1.75f);
        aside = isBacking ? Mathf.Wrap(aside + MathF.PI, -MathF.PI, MathF.PI) : !isWatching && MathF.Abs(aside) > 1.75f ? 0 : aside;
        motion.Twist = Math.Clamp(aside, -1.2f, 1.2f);
        float rate = MathF.Min(speed / pace, 2);
        motion.Blend(gait, canRun ? "Run" : null, hurry, isBacking ? -rate : rate, fade);
        return rate;
    }

    // How much higher the ground is under a foot than where the body stands. Over an edge the foot stays where it is.
    private float Under(string foot)
    {
        Vector3 place = Figure.Joint(foot).Origin with { Y = GlobalPosition.Y };
        return World.Ray(place + new Vector3(0, 0.5f, 0), place - new Vector3(0, 0.5f, 0)) is { Normal.Y: > 0.6f } ground ? Math.Clamp(ground.Place.Y - GlobalPosition.Y, -0.4f, 0.4f) : 0;
    }

    private void Launch(string? before)
    {
        flown = 0;
        flownFrom = GlobalPosition;

        if (flights.TryPeek(out Flight? leg) && leg.Clip is { } clip)
        {
            if (leg.IsLoop)
            {
                Figure.Motion.Rest(0.1f);
                Figure.Motion.Repeat(clip, 0.1f, leg.Speed);
            }
            else if (clip != before)
            {
                Figure.Motion.Perform(clip, 0.08f, leg.Speed, 0, -1, true);
            }
        }
    }

    private void Soar(Flight leg, float step)
    {
        flown += step;
        float share = MathF.Min(1, flown / MathF.Max(leg.Seconds, 0.01f));
        GlobalPosition = leg.At(flownFrom, share);
        Drive = Thrust = Velocity = Vector3.Zero;
        Fall = 0;
        Pace = 0;

        if (leg.Facing is { } facing)
        {
            Yaw = Mathf.LerpAngle(Yaw, facing, 1 - MathF.Exp(-28 * step));
        }

        Figure.Rotation = new Vector3(0, Yaw, 0);

        if (leg.Tumble != Vector3.Zero)
        {
            Basis turned = new(leg.Tumble.Normalized(), leg.Tumble.Length() * share);
            Vector3 heart = new(0, Figure.Height * 0.5f, 0);
            Figure.Transform = new Transform3D(turned * Figure.Basis, share < 1 ? heart - (turned * heart) : Vector3.Zero);
        }

        Figure.Motion.IsStanding = false;
        Figure.Motion.Place = new Transform3D(new Basis(Vector3.Up, Yaw), GlobalPosition);
        Figure.Motion.Footing = Vector2.Zero;

        if (leg.IsLoop && leg.Clip is { } clip)
        {
            Figure.Motion.Repeat(clip, 0.1f, leg.Speed);
        }
        else if (leg is { Clip: { } first, Then: { } then } && Figure.Motion.Act == first && Figure.Motion.ActTime >= Figure.Motion.LengthOf(first) - 0.04f)
        {
            Figure.Motion.Rest(0.12f);
            Figure.Motion.Repeat(then, 0.12f);
        }

        if (share < 1)
        {
            return;
        }

        flights.Dequeue();

        if (leg.Impact > 0)
        {
            World.Pound(GlobalPosition, leg.Impact);
        }

        if (IsFlying)
        {
            Launch(leg.Clip);
        }
        else if (leg.Clip is not null && !leg.IsLoop)
        {
            Figure.Motion.Rest(0.2f);
        }
    }
}
