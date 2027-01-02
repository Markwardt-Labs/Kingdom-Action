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
    private bool hasStruck;
    private int struck;
    private float rest;
    private float hurtFor;
    private float blockFor;
    private bool isDown;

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
            Drive = Drive.MoveToward(Vector3.Zero, step * 20);
            Attend(step);
            Stride(step, Stance ?? Calm);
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
        Figure.Motion.TakeDrift();
        Figure.Advance(step);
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
            Drive = Drive.MoveToward(Vector3.Zero, step * 20);

            // Nobody turns his back to the one that is left to the hero.
            if (IsFighting && World.Foes.Where(foe => foe.IsAlive && foe.IsSpared).MinBy(foe => WayTo(foe.GlobalPosition).Length()) is { } spared)
            {
                TurnTo(WayTo(spared.GlobalPosition), step, 5);
            }

            Stride(step, Stance ?? Calm);
            return;
        }

        // Whoever has lost him altogether is there again as soon as nobody looks.
        if (GlobalPosition.DistanceTo(World.Hero.GlobalPosition) > 17 && !World.Camera.IsPositionInFrustum(Middle) && World.Hero.IsOnFloor())
        {
            Put(World.Path.Behind(place.X + 5).Place + new Vector3(0, 0.1f, 0), World.Hero.Yaw);
        }

        (Vector3 goal, Vector3 along) = World.Path.Behind(place.X);
        goal += new Vector3(along.Z, 0, -along.X) * place.Y;
        Vector3 way = Guide.Toward(goal, step);
        float far = Guide.Left;
        bool isGoing = far > (Drive.Length() > 0.3f ? 0.3f : 1);
        float speed = isGoing ? Math.Clamp(far * 3.2f, 1.3f, World.Hero.JogSpeed * 1.15f) : 0;
        Drive = Drive.MoveToward(way * speed, step * 18);
        TurnTo(isGoing ? way : WayTo(World.Hero.GlobalPosition), step, isGoing ? 8 : 3);
        Stride(step, Stance ?? Calm);
    }
}
