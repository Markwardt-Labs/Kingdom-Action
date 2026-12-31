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
    private bool isPlaced;
    private float pitch = -0.2f;
    private float yaw;
    private float distance = 4;
    private float reach = 4;
    private float shake;
    private float clock;
    private float quiet;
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
        Target = null;
    }

    /// <summary>Turns it.</summary>
    /// <param name="by">Around the vertical, and up.</param>
    public void Turn(Vector2 by)
    {
        if (by.LengthSquared() > 0.0000001f)
        {
            quiet = 0;
        }

        yaw = Mathf.Wrap(yaw + by.X, -MathF.PI, MathF.PI);
        pitch = Math.Clamp(pitch + by.Y, low, high);
    }

    /// <summary>Shakes it.</summary>
    /// <param name="strength">How hard, where one is a lot.</param>
    public void Shake(float strength)
        => shake = MathF.Min(1.6f, MathF.Max(shake, strength));

    /// <summary>Lets go of whoever is locked on.</summary>
    public void Release()
        => Target = null;

    /// <summary>Locks on to the enemy that is looked at, or lets go.</summary>
    public void ToggleLock()
        => Target = Target is null ? Find(0) : null;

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

    /// <summary>Lets time pass.</summary>
    /// <param name="delta">The seconds.</param>
    public void Advance(float delta)
    {
        clock += delta;
        quiet += delta;
        shotTime += delta;
        Hero hero = world.Hero;

        if (Target is { } watched && (!watched.IsAlive || watched.WayTo(hero.GlobalPosition).Length() > 17 || !IsInstanceValid(watched)))
        {
            // One enemy falls, the next one near him takes its place.
            Target = watched.IsAlive ? null : Find(8);
        }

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
            Thin(actor);
        }
    }

    // Nobody stands in the way of the picture.
    private void Thin(Actor actor)
    {
        Vector3 feet = actor.GlobalPosition;
        Vector3 nearest = feet with { Y = Math.Clamp(GlobalPosition.Y, feet.Y, feet.Y + actor.Figure.Height) };
        float far = GlobalPosition.DistanceTo(nearest) - actor.Radius;
        actor.Figure.Thinned = 1 - Mathf.SmoothStep(IsFilming ? 0.05f : 0.35f, IsFilming ? 0.3f : 1, far);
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
        return (new Transform3D(Basis.Identity, place + breath).LookingAt(at + (breath * 0.6f), Vector3.Up), picture.Fov);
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
        float free = Clear(from, back).Length();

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
            .Where(foe => foe.IsAlive)
            .Select(foe => (Foe: foe, Way: foe.Middle - GlobalPosition, Far: foe.WayTo(world.Hero.GlobalPosition).Length()))
            .Where(each => each.Far < (near > 0 ? near : 15) && (near > 0 || ahead.Dot(each.Way.Normalized()) > 0.45f))
            .OrderBy(each => each.Far - (ahead.Dot(each.Way.Normalized()) * 6))
            .Select(each => each.Foe)
            .FirstOrDefault();
    }
}
