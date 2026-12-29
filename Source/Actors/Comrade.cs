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
    private bool hasStruck;
    private float rest = 1;
    private float hurtFor;
    private float blockFor;
    private bool isDown;

    /// <summary>How far behind the hero they keep, and how far to the side, while they follow him.</summary>
    public Vector2? Place { get; set; }

    /// <summary>Whether they fight whatever comes near.</summary>
    public bool IsFighting { get; set; }

    /// <summary>Whom they fight, or null for whoever is nearest.</summary>
    public Foe? Foe { get; set; }

    /// <summary>How much harder they strike than an ordinary soldier.</summary>
    public float Might { get; init; } = 1;

    /// <summary>Whether the story decides what they do.</summary>
    public bool IsActing { get; set; }

    /// <inheritdoc />
    protected override string Calm => World.Hero.IsAlert && Figure.Motion.Knows("Ready") ? "Ready" : "Idle";

    /// <inheritdoc />
    public override HitResult Suffer(Hit hit)
    {
        if (isDown || IsActing || blockFor > 0.2f)
        {
            return isDown ? HitResult.Missed : HitResult.Blocked;
        }

        // Only the story kills them.
        hurtFor = 0.45f;
        blow = null;
        Thrust = hit.Way * hit.Push * 0.7f;
        Figure.Motion.Perform(seed < 0.5f ? "Hit" : "HitHead", 0.06f);
        World.Kit.Sounds.Play(Noise.ManHurt, GlobalPosition, -4, Member.Pitch);
        return HitResult.Landed;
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
    public void LieDead()
    {
        isDown = true;
        IsActing = true;
        Health = 0;
        CollisionLayer = 0;
        string clip = Figure.Motion.Knows("Fall") ? "Fall" : "Die";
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

        Move(step);
        Figure.Motion.TakeDrift();
        Figure.Advance(step);
    }

    private Foe? Pick()
        => Foe is { IsAlive: true } ? Foe : World.Foes.Where(foe => foe.IsAlive && foe.State != FoeState.Idle && foe.WayTo(GlobalPosition).Length() < 14).MinBy(foe => foe.WayTo(GlobalPosition).Length() + (foe.Prey == this ? 0 : 3));

    private void Close(Foe foe, float step)
    {
        Vector3 way = WayTo(foe.GlobalPosition);
        float far = way.Length();
        TurnTo(way, step, 8);

        // A raised guard now and then keeps them alive.
        if (foe.State == FoeState.Attack && foe.Prey == this && blockFor <= 0 && far < 3)
        {
            blockFor = 0.9f;
        }

        if (blockFor > 0)
        {
            Drive = Drive.MoveToward(Vector3.Zero, step * 20);
            Figure.Motion.Repeat("Block", 0.12f);
            return;
        }

        if (far > 1.9f)
        {
            Drive = Drive.MoveToward(way / far * (far > 4 ? World.Hero.JogSpeed : 1.7f), step * 20);
            Stride(step, Calm);
            return;
        }

        Drive = Drive.MoveToward(Vector3.Zero, step * 20);
        Stride(step, Calm);

        if (rest <= 0)
        {
            blow = Figure.Motion.LengthOf("Swing") > 0 ? blows.Swing : null;
            hasStruck = false;
            rest = 1.9f + (World.Dice.NextSingle() * 1.6f);
            Figure.Motion.Perform("Swing", 0.1f);
        }
    }

    private void Fight(float step)
    {
        Drive = Drive.MoveToward(Vector3.Zero, step * 20);

        if (Figure.Motion.Act != blow!.Clip || Figure.Motion.ActTime > blow.End)
        {
            blow = null;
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
        Vector3 way = WayTo(goal);
        float far = way.Length();
        bool isGoing = far > (Drive.Length() > 0.3f ? 0.3f : 1);
        float speed = isGoing ? Math.Clamp(far * 3.2f, 1.3f, World.Hero.JogSpeed * 1.15f) : 0;
        Drive = Drive.MoveToward(far > 0.01f ? way / far * speed : Vector3.Zero, step * 18);
        TurnTo(isGoing ? way : WayTo(World.Hero.GlobalPosition), step, isGoing ? 8 : 3);
        Stride(step, Stance ?? Calm);
    }
}
