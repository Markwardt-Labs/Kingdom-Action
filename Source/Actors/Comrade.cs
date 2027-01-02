namespace Markwardt.MaximumMight;

/// <summary>One of the squad: follows the hero, fights beside him, and falls when the story says so.</summary>
internal sealed partial class Comrade : Actor
{
    /// <summary>Puts a comrade into a world.</summary>
    /// <param name="world">The world.</param>
    /// <param name="who">Who.</param>
    public Comrade(World world, CastId who)
        : base(world, who, Side.Kingdom, 0.4f)
        => seed = world.Dice.NextSingle();

    private readonly BlowBook blows = new();
    private readonly float seed;
    private Blow? blow;
    private BoneAttachment3D? keg;
    private Foe? aim;
    private Foe? spared;
    private bool hasStruck;
    private int struck;
    private float rest;
    private float hurtFor;
    private float blockFor;
    private bool isDown;
    private bool isStepping;
    private float roomIn;

    /// <summary>How far behind the hero they keep, and how far to the side, while they follow him.</summary>
    public Vector2? Place { get; set; }

    /// <summary>Whether they fight whatever comes near.</summary>
    public bool IsFighting { get; set; }

    /// <summary>Whom they fight, or null for whoever is nearest.</summary>
    public Foe? Foe { get; set; }

    /// <summary>Whether they carry the keg of powder on their back.</summary>
    public bool IsLaden
    {
        get => keg is not null;
        set
        {
            keg?.QueueFree();
            keg = null;

            if (value && World.Kit.Scenery.Make(World.Kit.Scenery.PathOf("PowderKeg")) is { } model)
            {
                keg = new BoneAttachment3D { BoneName = "Chest" };
                Figure.Skeleton.AddChild(keg);
                keg.AddChild(model);

                // Lying across the back, just above the belt, with the loops of its straps toward the shoulders.
                model.Transform = new Transform3D(new Basis(Vector3.Forward, MathF.PI * 0.5f) * new Basis(Vector3.Up, MathF.PI), new Vector3(-0.2f, 0.04f, -0.27f));
            }
        }
    }

    /// <summary>How much harder they strike than an ordinary soldier.</summary>
    public float Might { get; init; } = 1;

    /// <summary>Whether the story decides what they do.</summary>
    public bool IsActing { get; set; }

    /// <inheritdoc />
    protected override string Calm => World.Hero.IsAlert && Figure.Motion.Knows("Ready") ? "Ready" : "Idle";

    /// <inheritdoc />
    protected override Actor? Rival => IsActing || !IsFighting ? null : aim is { IsAlive: true } ? aim : spared;

    /// <inheritdoc />
    protected override bool IsOnFeet => !isDown && !IsActing;

    /// <inheritdoc />
    public override HitResult Suffer(Hit hit)
    {
        if (isDown || IsActing || blockFor > 0.2f)
        {
            return isDown ? HitResult.Missed : HitResult.Blocked;
        }

        // Only the story kills them.
        hurtFor = 0.3f;
        blow = null;
        Thrust = hit.Way * hit.Push * 0.7f;
        Figure.Motion.Perform(seed < 0.5f ? "Hit" : "HitHead", 0.1f);
        World.Kit.Sounds.Play(Noise.ManHurt, GlobalPosition, -4, Member.Pitch);
        return HitResult.Landed;
    }

    /// <summary>Fights somebody no longer, because they have left the world.</summary>
    /// <param name="who">Who has left.</param>
    public void Forget(Actor who)
    {
        Foe = Foe == who ? null : Foe;
        aim = aim == who ? null : aim;
        spared = spared == who ? null : spared;
    }

    /// <summary>Falls for good.</summary>
    /// <param name="clip">How.</param>
    public void Die(string clip = "Fall")
    {
        isDown = true;
        blow = null;
        Errand = null;
        IsActing = true;
        IsFighting = false;
        Health = 0;
        Figure.Motion.Overlay(null, 0.05f);
        Figure.Motion.Perform(Figure.Motion.Knows(clip) ? clip : "Die", 0.1f, 1, 0, -1, true);
        Figure.Face.Mood = Mood.Hurt;
        World.Kit.Sounds.Play(Noise.ManDeath, GlobalPosition, 0, Member.Pitch);
        CollisionLayer = 0;
    }

    /// <summary>Lies where they fell.</summary>
    /// <param name="how">The movement whose end they lie in.</param>
    public void LieDead(string how = "Fall")
    {
        isDown = true;
        IsActing = true;
        Health = 0;
        CollisionLayer = 0;
        string clip = Figure.Motion.Knows(how) ? how : "Die";
        Figure.Motion.Perform(clip, 0, 1, Figure.Motion.LengthOf(clip) - 0.02f, -1, true);
        Figure.Face.Mood = Mood.Asleep;
    }

    /// <inheritdoc />
    public override void Advance(float step)
    {
        rest -= step;
        hurtFor -= step;
        blockFor -= step;

        if (isDown)
        {
            Drive = Vector3.Zero;
            Expire();
        }
        else if (hurtFor > 0)
        {
            Drive = Vector3.Zero;
        }
        else if (Obey(step))
        {
            Stride(step, Stance ?? Calm);
        }
        else if (IsActing)
        {
            Attend(step);
            Stand(step);
        }
        else if (blow is not null)
        {
            Fight(step);
        }
        else if (IsFighting && Pick() is { } foe)
        {
            Close(foe, step);
        }
        else
        {
            Follow(step);
        }

        if (!IsActing)
        {
            Figure.Face.Mood = hurtFor > 0 ? Mood.Hurt : IsFighting && World.Hero.IsAlert ? Mood.Grim : Mood.Calm;
        }

        Move(step);
        Show(step);
    }

    // Whoever is nearest, but not somebody whom most of the others are at already.
    private Foe? Pick()
        => Foe is { IsAlive: true } ? Foe : World.Foes.Where(foe => foe.IsAlive && !foe.IsSpared && !foe.IsFlying && foe.State != FoeState.Idle && foe.WayTo(GlobalPosition).Length() < 22)
            .MinBy(foe => foe.WayTo(GlobalPosition).Length() - (foe.Prey == this ? 2 : 0) + (1.5f * World.Comrades.Count(other => other != this && other.aim == foe)));

    // They run at whoever they fight and give no rest.
    private void Close(Foe foe, float step)
    {
        aim = foe;
        Vector3 way = WayTo(foe.GlobalPosition);
        float far = way.Length();
        Vector3 course = Guide.Toward(foe.GlobalPosition, step);
        bool isNear = Guide.IsStraight && MathF.Abs(foe.GlobalPosition.Y - GlobalPosition.Y) < 1.6f;

        if (isNear)
        {
            TurnTo(way, step, 12);
        }

        // A raised guard now and then keeps them alive.
        if (foe.State == FoeState.Attack && foe.Prey == this && blockFor <= -1.2f && far < 3 && rest > 0)
        {
            blockFor = 0.5f;
        }

        if (blockFor > 0)
        {
            Drive = Drive.MoveToward(Vector3.Zero, step * 20);
            Figure.Motion.Repeat("Block", 0.12f);
            return;
        }

        if (far > 1.9f || !isNear)
        {
            TurnTo(course, step, 12);
            Drive = Drive.MoveToward(course * (far > 2.8f || !isNear ? World.Hero.JogSpeed * 1.1f : 3.6f), step * 30);
            Stride(step, Calm);
            return;
        }

        Drive = Drive.MoveToward(Vector3.Zero, step * 20);
        Stride(step, Calm);

        if (rest <= 0)
        {
            Blow next = blows.Drill[struck++ % blows.Drill.Count];
            blow = Figure.Motion.Perform(next.Clip, 0.1f, next.Speed) ? next : null;
            hasStruck = false;
            rest = 0.7f + (World.Dice.NextSingle() * 0.5f);
            World.Kit.Sounds.Play(Noise.ManEffort, GlobalPosition, -8, Member.Pitch);
        }
    }

    private void Fight(float step)
    {
        // Every blow carries them on toward whom it is meant for.
        Vector3 way = aim is { IsAlive: true } ? WayTo(aim.GlobalPosition) : Vector3.Zero;
        bool isLunging = !hasStruck && way.Length() > 1.4f && World.HasGround(GlobalPosition + (way.Normalized() * 0.7f), 1.3f);
        Drive = Drive.MoveToward(isLunging ? way.Normalized() * 3.5f : Vector3.Zero, step * 30);
        TurnTo(way, step, 8);

        if (Figure.Motion.Act != blow!.Clip || Figure.Motion.ActTime > blow.End)
        {
            blow = null;
            Figure.Motion.Rest(0.2f);
        }
        else if (!hasStruck && Figure.Motion.ActTime >= blow.Impacts[0])
        {
            hasStruck = true;
            World.Kit.Sounds.Play(Noise.Swing, GlobalPosition, -3);
            World.Strike(this, blow with { Harm = blow.Harm * Might });
        }
    }

    // They go where he has gone and as fast as he does, each at a distance of their own.
    private void Follow(float step)
    {
        if (Place is not { } place)
        {
            // Nobody turns his back to the one that is left to the hero.
            spared = IsFighting ? World.Foes.Where(foe => foe.IsAlive && foe.IsSpared).MinBy(foe => WayTo(foe.GlobalPosition).Length()) : null;

            if (spared is not null)
            {
                TurnTo(WayTo(spared.GlobalPosition), step, 5);
            }

            Stand(step);
            return;
        }

        Hero hero = World.Hero;

        // Whoever has lost him altogether is there again as soon as nobody looks.
        if (GlobalPosition.DistanceTo(hero.GlobalPosition) > 17 && !World.Camera.IsPositionInFrustum(Middle) && hero.IsOnFloor())
        {
            Put(World.Path.Behind(place.X + 5).Place + new Vector3(0, 0.1f, 0), hero.Yaw);
        }

        (Vector3 goal, Vector3 along) = World.Path.Behind(place.X);
        goal += new Vector3(along.Z, 0, -along.X) * place.Y;
        Vector3 way = Guide.Toward(goal, step);
        float far = Guide.Left;
        float pace = hero.Drive.Length();
        bool isLevel = MathF.Abs(hero.GlobalPosition.Y - GlobalPosition.Y) < 1.5f;
        bool isNear = isLevel && WayTo(hero.GlobalPosition).Length() < place.X + 1.5f;

        // Whoever is in front of his place runs on with the hero until he has got past, and does not run back for it.
        if (pace > 0.3f && isNear && hero.Drive.Dot(goal - GlobalPosition) < pace * -0.3f)
        {
            isStepping = false;
            Vector3 course = hero.Drive / pace;
            Drive = Drive.MoveToward(World.HasGround(GlobalPosition + (course * 0.8f), 1.3f) ? course * pace * 0.6f : Vector3.Zero, step * 18);
            TurnTo(course, step, 8);
            Stride(step, Stance ?? Calm);
            return;
        }

        // Nobody who stands around him already sets out to stand elsewhere, as long as he stays where he is.
        if (Drive.Length() > 0.3f && !isStepping ? far > 0.3f : far > 1 && (pace > 0.3f || !isNear))
        {
            isStepping = false;
            Drive = Drive.MoveToward(way * Math.Clamp(far * 3.2f, 1.3f, hero.JogSpeed * 1.15f), step * 18);
            TurnTo(way, step, 8);
            Stride(step, Stance ?? Calm);
            return;
        }

        TurnTo(WayTo(hero.GlobalPosition), step, 3);
        Stand(step);
    }

    // Whoever stands too close to somebody while the player is free steps back without turning away. Where there is no room for it they stay for a while.
    private void Stand(float step)
    {
        roomIn = isStepping && Drive.Length() > 0.8f && Pace < 0.2f ? 3 : roomIn - step;
        Vector3 off = Vector3.Zero;

        if (roomIn <= 0 && Stance is null && !World.Hero.IsAlert && World.Hero.State != HeroState.Acting)
        {
            float room = isStepping ? 1.4f : 1.05f;

            foreach (Actor other in World.Friends.Where(other => other != this && other.IsAlive && other.GlobalPosition.DistanceTo(GlobalPosition) < room))
            {
                off -= WayTo(other.GlobalPosition).Normalized();
            }
        }

        isStepping = off.Length() > 0.1f && World.HasGround(GlobalPosition + (off.Normalized() * 0.6f), 0.6f);
        Drive = Drive.MoveToward(isStepping ? off.Normalized() * 0.9f : Vector3.Zero, step * (isStepping ? 6 : 20));

        if (isStepping && Drive.Length() > 0.3f)
        {
            Tread(step, "Walk", MathF.Min(Drive.Length(), Pace + 0.6f), false, true, 0.2f);
        }
        else
        {
            Stride(step, Stance ?? Calm);
        }
    }
}
