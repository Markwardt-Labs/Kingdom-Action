namespace Markwardt.MaximumMight;

/// <summary>The camera that follows the hero, keeps out of the walls, watches whoever he has locked on to, and shows the pictures of scenes.</summary>
internal sealed partial class ChaseCamera : Camera3D
{
    /// <summary>Makes the camera.</summary>
    /// <param name="world">The world it films.</param>
    public ChaseCamera(World world)
    {
        this.world = world;
        Name = "Camera";
        Near = 0.08f;
        Far = 14000;
        Fov = world.Kit.Settings.FieldOfView;
        TopLevel = true;
        ball.Shape = new SphereShape3D { Radius = 0.32f };
        ball.CollisionMask = 1;
    }

    private readonly World world;
    private readonly PhysicsShapeQueryParameters3D ball = new();
    private readonly float low = -0.95f;
    private readonly float high = 0.62f;
    private readonly float[] leans = [1, 0, -1];
    private Vector3 focus;
    private float lean = 1;
    private float squeeze;
    private bool isPlaced;
    private float pitch = -0.2f;
    private float yaw;
    private float distance = 4;
    private float reach = 4;
    private float shake;
    private float clock;
    private float quiet;
    private float flick;
    private float chosen;
    private float homing;
    private float home;
    private Shot? shot;
    private float shotTime;
    private Transform3D cut;
    private float cutFov;
    private float blend = 1;
    private float blendLength = 1;

    /// <summary>Which way it looks, as a turn around the vertical.</summary>
    public float Yaw => yaw;

    /// <summary>Whoever is locked on, or null.</summary>
    public Actor? Target { get; private set; }

    /// <summary>Whether it shows a picture of a scene.</summary>
    public bool IsFilming => shot is not null;

    /// <summary>How much farther back it stands, for the sake of a crowd or a view.</summary>
    public float Retreat { get; set; }

    /// <summary>Puts it behind the hero at once.</summary>
    /// <param name="behind">Which way he looks.</param>
    public void Settle(float behind)
    {
        yaw = behind + MathF.PI;
        pitch = -0.2f;
        isPlaced = false;
        homing = 0;
        Target = null;
    }

    /// <summary>How far the bars of a scene have closed, from zero to one.</summary>
    public float Framed { get; set; }

    /// <summary>Turns it.</summary>
    /// <param name="by">Around the vertical, and up.</param>
    /// <param name="flicked">How far to the side it was meant to go, when that is not how far it goes: a slow stick is flicked just as well.</param>
    public void Turn(Vector2 by, float? flicked = null)
    {
        if (by.LengthSquared() > 0.0000001f)
        {
            quiet = 0;
            homing = 0;
        }

        if (Target is not null && !IsFilming)
        {
            flick += flicked ?? by.X;
        }

        yaw = Mathf.Wrap(yaw + by.X, -MathF.PI, MathF.PI);
        pitch = Math.Clamp(pitch + by.Y, low, high);
    }

    /// <summary>Shakes it, and the gamepad with it.</summary>
    /// <param name="strength">How hard, where one is a lot.</param>
    public void Shake(float strength)
    {
        if (strength < shake)
        {
            return;
        }

        shake = MathF.Min(1.6f, strength);
        world.Kit.Keys.Rumble(strength * world.Kit.Settings.Vibration);
    }

    /// <summary>Lets go of whoever is locked on.</summary>
    public void Release()
        => Target = null;

    /// <summary>Lets go of somebody who leaves the world.</summary>
    /// <param name="who">Who.</param>
    public void Forget(Actor who)
        => Target = Target == who ? null : Target;

    /// <summary>Locks on to the enemy that is looked at, or lets go. With nobody to lock on to, it comes around behind the hero.</summary>
    public void ToggleLock()
    {
        bool isFree = Target is null;
        Target = isFree ? Find(0) : null;
        homing = isFree && Target is null ? 0.5f : 0;

        // Where he looks now, for he is steered by the camera and would turn on with it.
        home = world.Hero.Yaw + MathF.PI;
        flick = 0;
    }

    /// <summary>Shows a picture of a scene.</summary>
    /// <param name="next">The picture, or null to go back to the hero.</param>
    /// <param name="seconds">When going back, how long it takes.</param>
    public void Film(Shot? next, float seconds = 0.9f)
    {
        cut = GlobalTransform;
        cutFov = Fov;

        // From in front of the hero it does not swing around him, it cuts.
        bool isBehind = GlobalTransform.Basis.Z.Dot(new Vector3(MathF.Sin(yaw), 0, MathF.Cos(yaw))) > -0.1f;
        blendLength = next?.Blend ?? (isBehind ? seconds : 0);
        blend = blendLength > 0 ? 0 : 1;
        shot = next;
        shotTime = 0;

        if (next is null)
        {
            isPlaced = false;
        }
    }

    /// <summary>Shows how wide the player wants to see, while the world stands still and the setting is being changed.</summary>
    public void Widen()
    {
        if (shot is null && blend >= 1)
        {
            Fov = world.Kit.Settings.FieldOfView;
        }
    }

    /// <summary>Lets time pass.</summary>
    /// <param name="delta">The seconds.</param>
    public void Advance(float delta)
    {
        clock += delta;
        quiet += delta;
        shotTime += delta;
        Hero hero = world.Hero;

        if (Target is { } watched && (!watched.IsAlive || watched.WayTo(hero.GlobalPosition).Length() > 17))
        {
            // One enemy falls, the next one near him takes its place.
            Target = watched.IsAlive ? null : Find(8);
        }

        Choose(delta);

        (Transform3D wanted, float fov) = shot is { } picture ? Picture(picture) : Follow(hero, delta);

        if (blend < 1)
        {
            blend = MathF.Min(1, blend + (delta / blendLength));
            float share = blend * blend * (3 - (2 * blend));
            wanted = Between(cut, wanted, share);
            fov = Mathf.Lerp(cutFov, fov, share);
        }

        shake = MathF.Max(0, shake - (delta * 2.4f));
        float force = shake * shake * world.Kit.Settings.CameraShake;

        if (force > 0.0001f)
        {
            Vector3 jolt = new(MathF.Sin(clock * 61) + MathF.Sin(clock * 37.3f), MathF.Sin((clock * 53.7f) + 1.3f) + MathF.Sin(clock * 41.9f), 0);
            wanted = wanted.TranslatedLocal(jolt * force * 0.055f).RotatedLocal(Vector3.Back, MathF.Sin(clock * 47) * force * 0.012f);
        }

        GlobalTransform = wanted;
        Fov = fov;

        foreach (Actor actor in world.Friends.Concat(world.Foes))
        {
            Thin(actor, delta);
        }
    }

    // A quick turn to one side while locked on changes over to the next enemy on that side.
    private void Choose(float delta)
    {
        flick *= MathF.Exp(-6 * delta);
        chosen += delta;

        if (Target is null || MathF.Abs(flick) < 0.35f || chosen < 0.45f)
        {
            return;
        }

        if (Beside(Target, MathF.Sign(flick)) is { } next)
        {
            Target = next;
            chosen = 0;
        }

        flick = 0;
    }

    private Foe? Beside(Actor from, float side)
    {
        float Turned(Actor foe)
            => Mathf.Wrap(Bearing(foe) - Bearing(from), -MathF.PI, MathF.PI) * side;

        return world.Foes
            .Where(foe => foe != from && foe.IsAlive && foe.WayTo(world.Hero.GlobalPosition).Length() < 15 && Turned(foe) is > 0.02f and < 2 && world.Sees(world.Hero, foe))
            .MinBy(foe => Turned(foe) + (foe.WayTo(world.Hero.GlobalPosition).Length() * 0.05f));
    }

    private float Bearing(Actor foe)
    {
        Vector3 way = foe.GlobalPosition - GlobalPosition;
        return MathF.Atan2(-way.X, -way.Z);
    }

    // Nobody stands in the way of the picture.
    private void Thin(Actor actor, float delta)
    {
        Vector3 feet = actor.GlobalPosition;
        Vector3 nearest = feet with { Y = Math.Clamp(GlobalPosition.Y, feet.Y, feet.Y + actor.Figure.Height) };
        float far = GlobalPosition.DistanceTo(nearest) - actor.Radius;

        // Scenes come close on purpose, and so does a look over the hero's head.
        float close = IsFilming ? 1 : actor == world.Hero ? squeeze : 0;
        float near = 1 - Mathf.SmoothStep(Mathf.Lerp(0.35f, 0.05f, close), Mathf.Lerp(1, 0.3f, close), far);
        float wanted = MathF.Max(near, Covers(actor));

        // It takes a moment, or somebody would flicker whenever he is locked on or passes by.
        actor.Figure.Thinned = IsFilming ? wanted : MathF.Max(near, Mathf.MoveToward(actor.Figure.Thinned, wanted, delta * 4));
    }

    // Whoever plays has to see the hero, so that somebody right before him can be seen through. Scenes are made so that nobody is, and whoever is locked on is looked at.
    private float Covers(Actor actor)
    {
        if (IsFilming || actor == Target)
        {
            return 0;
        }

        Vector3 way = (world.Hero.GlobalPosition - GlobalPosition) with { Y = 0 };
        Vector3 to = (actor.GlobalPosition - GlobalPosition) with { Y = 0 };
        Vector3 ahead = way.Normalized();
        float before = way.Length() - to.Dot(ahead);
        float beside = (to - (ahead * to.Dot(ahead))).Length() / MathF.Max(to.Dot(ahead), 0.1f) * way.Length();

        // Whoever strikes at him has to be seen too.
        float most = actor is Foe { State: FoeState.Attack } foe && foe.Prey == world.Hero ? 0.3f : 0.6f;
        return most * Mathf.SmoothStep(0.7f, 1.3f, before) * (1 - Mathf.SmoothStep(0.35f, 0.8f, beside));
    }

    // It turns and tilts on the way but never rolls, however far around it has to go.
    private Transform3D Between(Transform3D from, Transform3D to, float share)
    {
        Vector3 before = from.Basis.GetEuler();
        Vector3 after = to.Basis.GetEuler();
        Vector3 turned = new(Mathf.Lerp(before.X, after.X, share), Mathf.LerpAngle(before.Y, after.Y, share), 0);
        return new Transform3D(Basis.FromEuler(turned), from.Origin.Lerp(to.Origin, share));
    }

    private (Transform3D Place, float Fov) Picture(Shot picture)
    {
        float share = Math.Clamp(shotTime / picture.Seconds, 0, 1);
        share = Mathf.Lerp(share, share * share * (3 - (2 * share)), 0.75f);
        Vector3 to = picture.To ?? picture.From;
        Vector3 place = picture.Around is { } middle ? Circle(middle, picture.From, to, share) : picture.From.Lerp(to, share);
        Vector3 at = picture.On is { } who ? who.Figure.HeadPlace + new Vector3(0, -0.12f, 0) : picture.At.Lerp(picture.AtEnd ?? picture.At, share);
        Vector3 breath = new Vector3(MathF.Sin(clock * 0.61f), MathF.Sin((clock * 0.83f) + 1), MathF.Sin((clock * 0.47f) + 2)) * 0.03f * picture.Sway;
        return (new Transform3D(Basis.Identity, place + breath).LookingAt(at + (breath * 0.6f), Vector3.Up), Fit(picture.Fov));
    }

    // Pictures are composed for a screen of 16 to 9. A narrower one shows more above and below, or whoever stands at the side would lose their head. A wider one shows what is left between the bars, or there would be things at the sides that nobody is meant to see.
    private float Fit(float fov)
    {
        Vector2 size = GetViewport().GetVisibleRect().Size;
        float same = 16f / 9 * size.Y / size.X;
        float scale = same > 1 ? same : Mathf.Lerp(1, MathF.Max(same, 0.79f), Framed);
        return Mathf.RadToDeg(2 * MathF.Atan(MathF.Tan(Mathf.DegToRad(fov) * 0.5f) * scale));
    }

    // The shorter way around the middle, nearer or farther and higher or lower as it goes.
    private Vector3 Circle(Vector3 middle, Vector3 from, Vector3 to, float share)
    {
        Vector3 before = (from - middle) with { Y = 0 };
        Vector3 after = (to - middle) with { Y = 0 };
        float angle = Mathf.LerpAngle(MathF.Atan2(before.X, before.Z), MathF.Atan2(after.X, after.Z), share);
        float far = Mathf.Lerp(before.Length(), after.Length(), share);
        return new Vector3(middle.X + (MathF.Sin(angle) * far), Mathf.Lerp(from.Y, to.Y, share), middle.Z + (MathF.Cos(angle) * far));
    }

    private (Transform3D Place, float Fov) Follow(Hero hero, float delta)
    {
        float tall = hero.Figure.Height;
        Vector3 goal = hero.GlobalPosition + new Vector3(0, tall * 0.86f, 0);

        if (!isPlaced)
        {
            isPlaced = true;
            focus = goal;
            distance = 0;
            reach = Far;
            squeeze = 0;
        }

        focus.X = Mathf.Lerp(focus.X, goal.X, 1 - MathF.Exp(-22 * delta));
        focus.Z = Mathf.Lerp(focus.Z, goal.Z, 1 - MathF.Exp(-22 * delta));

        // Steps and hops do not rock the picture, but falling is followed.
        focus.Y = Mathf.Lerp(focus.Y, goal.Y, 1 - MathF.Exp(-(MathF.Abs(goal.Y - focus.Y) > 1.1f ? 13 : 7) * delta));
        float far = (hero.IsChampion ? 4.4f : 3.9f) + Retreat;

        if (Target is { } foe)
        {
            Vector3 way = hero.WayTo(foe.GlobalPosition);

            if (way.Length() > 0.8f)
            {
                yaw = Mathf.LerpAngle(yaw, MathF.Atan2(-way.X, -way.Z), 1 - MathF.Exp(-6 * delta));
                pitch = Mathf.Lerp(pitch, -0.3f, 1 - MathF.Exp(-3 * delta));
            }

            far += 0.5f;
        }
        else if (homing > 0)
        {
            homing -= delta;
            yaw = Mathf.LerpAngle(yaw, home, 1 - MathF.Exp(-10 * delta));
            pitch = Mathf.Lerp(pitch, -0.2f, 1 - MathF.Exp(-10 * delta));
        }
        else if (quiet > 1.4f && hero.Drive.Length() > 2.5f)
        {
            // Left to itself it slowly comes around behind him.
            Vector3 ahead = hero.Drive.Normalized();
            float side = Mathf.Wrap(MathF.Atan2(-ahead.X, -ahead.Z) - yaw, -MathF.PI, MathF.PI);
            float haste = reach < 1.8f ? 3.5f : 1.1f;
            yaw += side * (MathF.Abs(side) < 2.4f ? 1 - MathF.Exp(-haste * delta) : 0);
            pitch = Mathf.Lerp(pitch, -0.22f, 1 - MathF.Exp(-0.7f * delta));
        }

        distance = distance <= 0 ? far : Mathf.Lerp(distance, far, 1 - MathF.Exp(-4 * delta));
        Basis turn = new Basis(Vector3.Up, yaw) * new Basis(Vector3.Right, pitch);
        Vector3 back = turn.Z * distance;

        // The heart is always inside the room, while the eyes can touch a ceiling.
        Vector3 heart = hero.GlobalPosition + new Vector3(0, tall * 0.55f, 0);
        Vector3 eyes = heart + Clear(heart, focus - heart);
        float wide = Target is null ? 0.32f : 0.75f;
        float best = leans.Select(lean => (Lean: lean, Free: Clear(eyes + Clear(eyes, turn.X * wide * lean), back).Length())).MaxBy(each => MathF.Min(each.Free, distance * 0.9f) - (MathF.Abs(each.Lean - lean) * 0.3f) - ((1 - each.Lean) * 0.15f)).Lean;
        lean = Mathf.MoveToward(lean, best, delta * 3);
        Vector3 from = eyes + Clear(eyes, turn.X * wide * lean);

        // With a wall right behind him it goes up and looks over his head, or he would hide what he fights.
        squeeze = Mathf.Lerp(squeeze, 1 - Mathf.SmoothStep(0.8f, 1.9f, Clear(from, back).Length()), 1 - MathF.Exp(-5 * delta));
        from += Clear(from, Vector3.Up * squeeze);
        turn = new Basis(Vector3.Up, yaw) * new Basis(Vector3.Right, Mathf.Lerp(pitch, MathF.Min(pitch, -0.75f), squeeze));
        float free = Clear(from, turn.Z * distance).Length();

        // It gives way to a wall at once and comes back slowly.
        reach = free < reach ? free : Mathf.Lerp(reach, free, 1 - MathF.Exp(-5 * delta));
        Vector3 place = from + (turn.Z * reach);
        return (new Transform3D(turn, place), world.Kit.Settings.FieldOfView);
    }

    // How far one can go without touching a wall.
    private Vector3 Clear(Vector3 from, Vector3 way)
    {
        ball.Transform = new Transform3D(Basis.Identity, from);
        ball.Motion = way;
        float[] shares = world.GetWorld3D().DirectSpaceState.CastMotion(ball);
        float far = way.Length();

        // It stops a little before the wall, or the next look around would begin inside it.
        return far < 0.001f ? Vector3.Zero : way * MathF.Max(0, (shares.Length > 0 ? shares[0] : 1) - (shares.Length > 0 && shares[0] < 1 ? 0.04f / far : 0));
    }

    private Foe? Find(float near)
    {
        Vector3 ahead = -GlobalTransform.Basis.Z;
        return world.Foes
            .Where(foe => foe.IsAlive && world.Sees(world.Hero, foe))
            .Select(foe => (Foe: foe, Way: foe.Middle - GlobalPosition, Far: foe.WayTo(world.Hero.GlobalPosition).Length()))
            .Where(each => each.Far < (near > 0 ? near : 15) && (near > 0 || ahead.Dot(each.Way.Normalized()) > 0.45f))
            .OrderBy(each => each.Far - (ahead.Dot(each.Way.Normalized()) * 6))
            .Select(each => each.Foe)
            .FirstOrDefault();
    }
}
