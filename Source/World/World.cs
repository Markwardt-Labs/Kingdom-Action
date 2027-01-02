namespace Markwardt.MaximumMight;

/// <summary>The place the story happens in, and everybody in it.</summary>
internal sealed partial class World : Node3D
{
    /// <summary>Builds the world.</summary>
    /// <param name="kit">Everything the screens share.</param>
    /// <param name="pilot">Whoever decides what the hero does.</param>
    /// <param name="look">What the hero looks like.</param>
    /// <param name="isChampion">Whether the hero has been changed already.</param>
    /// <param name="state">The state of the temple.</param>
    /// <param name="rules">How hard it is.</param>
    /// <param name="areas">The parts of the temple that are needed.</param>
    public World(GameKit kit, IPilot pilot, HeroLook look, bool isChampion, VaultState state, DifficultyRules rules, IEnumerable<VaultArea> areas)
    {
        Kit = kit;
        Rules = rules;
        Name = "World";
        ProcessMode = ProcessModeEnum.Pausable;
        this.pilot = pilot;
        Ring = new AttackRing(rules.Attackers);
        Fires = new Fires(kit.Sounds);
        Effects = new Effects(Fires);
        Shell = new VaultShell(kit.Scenery, kit.Graphics, areas);
        AddChild(Shell);
        AddChild(Ways);
        Shell.Changed += () => Ways.Learn(Shell);
        Shell.Enter(state);
        AddChild(Effects);
        Sky = new Atmosphere(kit.Graphics, kit.Sounds, Airs.Of(VaultArea.Outside, state));
        AddChild(Sky);
        Hero = new Hero(this, pilot, look, isChampion);
        AddChild(Hero);
        Camera = new ChaseCamera(this);
        AddChild(Camera);
        Camera.MakeCurrent();
    }

    private readonly IPilot pilot;
    private readonly List<Foe> foes = [];
    private readonly List<Comrade> comrades = [];
    private readonly List<IFixture> fixtures = [];
    private readonly List<Hook> hooks = [];
    private readonly PhysicsRayQueryParameters3D ray = new() { CollisionMask = 1 };
    private readonly PhysicsRayQueryParameters3D border = new() { CollisionMask = 16, HitFromInside = true };
    private readonly Color ripple = new(0.32f, 0.42f, 0.46f, 0.1f);
    private float hold;
    private VaultArea? area;
    private bool isAiry;

    /// <summary>A minion has died.</summary>
    public event Action<Foe>? Slain;

    /// <summary>The hero has fallen into the depths.</summary>
    public event Action? Lost;

    /// <summary>A blow has landed or been stopped.</summary>
    public event Action<Actor, HitResult>? Hit;

    /// <summary>Everything the screens share.</summary>
    public GameKit Kit { get; }

    /// <summary>How hard it is.</summary>
    public DifficultyRules Rules { get; set; }

    /// <summary>The kinds of minions.</summary>
    public FoeBook Kinds { get; } = new();

    /// <summary>Sees to it that only a few of a crowd strike at the same time.</summary>
    public AttackRing Ring { get; }

    /// <summary>The time of the world.</summary>
    public Clock Clock { get; } = new();

    /// <summary>What chance decides.</summary>
    public Random Dice { get; } = new();

    /// <summary>Makes fires.</summary>
    public Fires Fires { get; }

    /// <summary>Everything that flies, glows and puffs for a moment.</summary>
    public Effects Effects { get; }

    /// <summary>The small stones that lie and fall about.</summary>
    public StoneBook Stones { get; } = new();

    /// <summary>The temple.</summary>
    public VaultShell Shell { get; }

    /// <summary>Where one can walk in it.</summary>
    public WayMap Ways { get; } = new();

    /// <summary>The air of every place.</summary>
    public AirBook Airs { get; } = new();

    /// <summary>The light and the air.</summary>
    public Atmosphere Sky { get; }

    /// <summary>The hero.</summary>
    public Hero Hero { get; }

    /// <summary>The camera.</summary>
    public ChaseCamera Camera { get; }

    /// <summary>The way the hero has come.</summary>
    public Trodden Path { get; } = new();

    /// <summary>The minions.</summary>
    public IReadOnlyList<Foe> Foes => foes;

    /// <summary>The squad.</summary>
    public IReadOnlyList<Comrade> Comrades => comrades;

    /// <summary>The hero and his comrades.</summary>
    public IEnumerable<Actor> Friends => comrades.Cast<Actor>().Prepend(Hero);

    /// <summary>The seconds of the step that is being taken.</summary>
    public float Step { get; private set; }

    /// <summary>Whether the minions throw themselves at their prey all at once, without waiting for their turn.</summary>
    public bool IsFrenzied { get; set; }

    /// <summary>How fast time passes.</summary>
    public float Pace { get; set; } = 1;

    /// <summary>The part of the temple whose light is shown, or null for the one the hero is in.</summary>
    public VaultArea? Seen { get; set; }

    /// <summary>Whether the world stands still.</summary>
    public bool IsStill { get; set; }

    /// <summary>Adds a part that moves.</summary>
    /// <typeparam name="T">Its kind.</typeparam>
    /// <param name="fixture">The part.</param>
    /// <param name="home">The part of the temple it belongs to, which it is shown and hidden with.</param>
    /// <returns>The part.</returns>
    public T Add<T>(T fixture, VaultArea? home = null)
        where T : Node3D
    {
        (home is { } known && Shell.PartOf(known) is { } parent ? parent : this).AddChild(fixture);

        if (fixture is IFixture moving)
        {
            fixtures.Add(moving);
        }

        return fixture;
    }

    /// <summary>Takes a part that moves away.</summary>
    /// <param name="fixture">The part.</param>
    public void Remove(Node3D fixture)
    {
        if (fixture is IFixture moving)
        {
            fixtures.Remove(moving);
        }

        fixture.QueueFree();
    }

    /// <summary>Brings a minion in.</summary>
    /// <param name="kind">Which kind.</param>
    /// <param name="place">Where.</param>
    /// <param name="yaw">Which way it looks.</param>
    /// <returns>The minion.</returns>
    public Foe Bring(FoeKind kind, Vector3 place, float yaw)
    {
        Foe foe = new(this, kind);
        AddChild(foe);
        foe.Put(place, yaw);
        foes.Add(foe);
        return foe;
    }

    /// <summary>Brings a comrade in.</summary>
    /// <param name="who">Who.</param>
    /// <param name="place">Where.</param>
    /// <param name="yaw">Which way he looks.</param>
    /// <returns>The comrade.</returns>
    public Comrade Bring(CastId who, Vector3 place, float yaw)
    {
        Comrade comrade = new(this, who) { Might = who switch { CastId.Fenn => 4, CastId.Wat => 3, _ => 2 } };
        AddChild(comrade);
        comrade.Put(place, yaw);
        comrade.IsLaden = who == CastId.Wat;
        comrades.Add(comrade);
        return comrade;
    }

    /// <summary>Takes somebody out of the world.</summary>
    /// <param name="who">Who.</param>
    public void Dismiss(Actor who)
    {
        foes.RemoveAll(foe => foe == who);
        comrades.RemoveAll(comrade => comrade == who);
        Ring.Leave(who);
        Camera.Forget(who);
        Hero.Forget(who);
        foes.ForEach(foe => foe.Forget(who));
        comrades.ForEach(comrade => comrade.Forget(who));
        who.QueueFree();
    }

    /// <summary>Lets the picture stand still for a moment, so that a blow is felt.</summary>
    /// <param name="seconds">How long.</param>
    public void Hold(float seconds)
        => hold = MathF.Max(hold, seconds);

    /// <summary>Lets something heavy hit the ground: dust, noise, and a ground that shakes under whoever is near.</summary>
    /// <param name="place">Where.</param>
    /// <param name="strength">How heavy it is, where one is a man who has leaped from high above.</param>
    public void Pound(Vector3 place, float strength)
    {
        Scuff(place, 1.6f * strength);
        Effects.Play(Burst.Chips, place + new Vector3(0, 0.1f, 0), Vector3.Up, null, 0.8f * strength);
        Kit.Sounds.Play(strength > 1.5f ? Noise.Quake : Noise.LandHeavy, place, MathF.Min(6, (strength - 1) * 3));

        if (strength > 1.5f)
        {
            Shock(place, 5 * strength, new Color(0.85f, 0.75f, 0.62f, 0.6f), 0.6f);
        }

        Camera.Shake(strength * 0.5f * Math.Clamp(1.4f - (Camera.GlobalPosition.DistanceTo(place) / 26), 0, 1));
    }

    /// <summary>Lets a ring run over the ground, along its slope and no farther than it goes. Where there is none, there is no ring either.</summary>
    /// <param name="place">Its middle, near the ground.</param>
    /// <param name="size">How wide it gets.</param>
    /// <param name="color">Its color.</param>
    /// <param name="seconds">How long it runs.</param>
    public void Shock(Vector3 place, float size, Color color, float seconds)
    {
        if (Ray(place + new Vector3(0, 0.6f, 0), place - new Vector3(0, 0.9f, 0)) is { Normal.Y: > 0.5f } ground)
        {
            Effects.Ring(ground.Place, size, color, seconds, ground.Normal);
        }
    }

    /// <summary>Tells everybody that a minion has died.</summary>
    /// <param name="foe">Which.</param>
    public void Tell(Foe foe)
        => Slain?.Invoke(foe);

    /// <summary>Finds whoever a blow is meant for.</summary>
    /// <param name="from">Who strikes.</param>
    /// <param name="way">Which way.</param>
    /// <param name="reach">How far away they may be.</param>
    /// <returns>Who it is meant for, or null.</returns>
    public Actor? Aim(Actor from, Vector3 way, float reach)
    {
        Actor? best = null;
        float least = float.MaxValue;

        foreach (Actor other in from.Side == Side.Kingdom ? foes : Friends)
        {
            Vector3 off = from.WayTo(other.GlobalPosition);
            float far = off.Length();

            if (!other.IsAlive || far > reach + other.Radius || MathF.Abs(other.GlobalPosition.Y - from.GlobalPosition.Y) > 2)
            {
                continue;
            }

            float turn = far < 0.05f ? 0 : off.AngleTo(way);
            float score = far + (turn * 2.2f) - (other == Camera.Target ? 4 : 0);

            if ((turn < 1.9f || far < 1.2f) && score < least && Sees(from, other))
            {
                (best, least) = (other, score);
            }
        }

        return best;
    }

    /// <summary>Lets a blow hit everybody it reaches.</summary>
    /// <param name="from">Who strikes.</param>
    /// <param name="blow">The blow.</param>
    /// <returns>How many it hit.</returns>
    public int Strike(Actor from, Blow blow)
    {
        int count = 0;
        HitResult worst = HitResult.Missed;
        List<Vector3> hurt = [];

        foreach (Actor other in (from.Side == Side.Kingdom ? foes.Cast<Actor>() : Friends).ToArray())
        {
            Vector3 off = from.WayTo(other.GlobalPosition);
            float far = off.Length();

            if (!other.IsAlive || far - other.Radius > blow.Reach || MathF.Abs(other.GlobalPosition.Y - from.GlobalPosition.Y) > 1.9f || (far > 0.8f && Mathf.RadToDeg(off.AngleTo(from.Ahead)) > blow.Arc * 0.5f) || !Sees(from, other))
            {
                continue;
            }

            Vector3 way = far > 0.05f ? off / far : from.Ahead;
            HitResult result = other.Suffer(new Hit(from, blow.Harm, way, blow.Push, blow.IsHeavy));

            if (result == HitResult.Missed)
            {
                continue;
            }

            count++;
            Report(other, result);
            worst = result > worst ? result : worst;
            Vector3 place = other.Middle - (way * other.Radius * 0.8f) + new Vector3(0, 0.15f, 0);
            Show(result, place, way, blow.IsHeavy, false);

            if (result != HitResult.Blocked)
            {
                hurt.Add(place);
            }
        }

        // One blow makes one ring, however many it has hit.
        if (blow.IsHeavy && hurt.Count > 0)
        {
            Quiver(hurt.Aggregate((one, other) => one + other) / hurt.Count);
        }

        if (count > 0 && from == Hero)
        {
            bool isStrong = Hero.IsChampion;
            Hold(worst == HitResult.Killed ? isStrong ? 0.1f : 0.07f : blow.IsHeavy ? 0.11f : isStrong ? 0.055f : 0.035f);
            Camera.Shake(blow.IsHeavy ? 0.7f : isStrong ? 0.38f : 0.2f);
        }

        return count;
    }

    /// <summary>Shows and sounds what came of a blow.</summary>
    /// <param name="result">What came of it.</param>
    /// <param name="place">Where it hit.</param>
    /// <param name="way">Which way it went.</param>
    /// <param name="isHeavy">Whether it was a heavy one.</param>
    /// <param name="hasRing">Whether a heavy one makes a ring on the ground.</param>
    public void Show(HitResult result, Vector3 place, Vector3 way, bool isHeavy, bool hasRing = true)
    {
        if (result == HitResult.Blocked)
        {
            Kit.Sounds.Play(Noise.Block, place);
            Effects.Play(Burst.Sparks, place, -way + Vector3.Up, null, 1.1f);
            Effects.Flash(place, new Color(1, 0.75f, 0.45f), 3, 0.16f, 5);
        }
        else
        {
            Kit.Sounds.Play(isHeavy || result == HitResult.Killed ? Noise.HitHeavy : Noise.HitFlesh, place);
            Effects.Play(Burst.Flecks, place, way + (Vector3.Up * 0.5f), null, isHeavy ? 1.5f : 1.1f);
            Effects.Play(Burst.Sparks, place, way + (Vector3.Up * 0.3f), new Color(1, 0.86f, 0.6f), isHeavy ? 1.1f : 0.7f);
            Effects.Flash(place, new Color(1, 0.7f, 0.45f), isHeavy ? 4.5f : 2.4f, 0.18f, 5);

            if (isHeavy && hasRing)
            {
                Quiver(place);
            }
        }
    }

    /// <summary>Tells everybody what came of a blow.</summary>
    /// <param name="who">Who was struck.</param>
    /// <param name="result">What came of it.</param>
    public void Report(Actor who, HitResult result)
        => Hit?.Invoke(who, result);

    /// <summary>Lets a minion throw a hook at somebody.</summary>
    /// <param name="from">Who throws.</param>
    /// <param name="prey">At whom.</param>
    /// <param name="blow">The blow.</param>
    public void Throw(Actor from, Actor prey, Blow blow)
    {
        Vector3 start = from.Figure.WeaponPlace.Origin;
        Vector3 aim = prey.Middle + (prey.Drive * 0.18f);
        float far = start.DistanceTo(aim);
        float time = far / 14.5f;
        Vector3 way = ((aim - start) / time) + new Vector3(0, 2.5f * time, 0);
        Hook hook = new(this, from, start, way, blow.Harm);
        AddChild(hook);
        hooks.Add(hook);
    }

    /// <summary>Looks for something solid between two places.</summary>
    /// <param name="from">The one place.</param>
    /// <param name="to">The other place.</param>
    /// <returns>Where something is, which way it faces and what it is, or null.</returns>
    public (Vector3 Place, Vector3 Normal, GodotObject What)? Ray(Vector3 from, Vector3 to)
    {
        ray.From = from;
        ray.To = to;
        Godot.Collections.Dictionary found = GetWorld3D().DirectSpaceState.IntersectRay(ray);
        return found.Count == 0 ? null : (found["position"].AsVector3(), found["normal"].AsVector3(), found["collider"].AsGodotObject());
    }

    /// <summary>Whether a border that the hero is not to cross for now lies between two places, or around the first of them.</summary>
    /// <param name="from">The one place.</param>
    /// <param name="to">The other place.</param>
    /// <returns>Whether one does.</returns>
    public bool IsBarred(Vector3 from, Vector3 to)
    {
        border.From = from;
        border.To = to;
        return GetWorld3D().DirectSpaceState.IntersectRay(border).Count > 0;
    }

    /// <summary>Whether there is ground under a place.</summary>
    /// <param name="place">The place.</param>
    /// <param name="depth">How far below it may be.</param>
    /// <returns>Whether there is.</returns>
    public bool HasGround(Vector3 place, float depth)
        => Ray(place + new Vector3(0, 0.5f, 0), place - new Vector3(0, depth, 0)) is not null;

    /// <summary>Whether something low is in the way that one can hop over, such as a stone or the sill of a hollow.</summary>
    /// <param name="feet">Where the feet stand.</param>
    /// <param name="way">Which way.</param>
    /// <returns>Whether there is.</returns>
    public bool HasSill(Vector3 feet, Vector3 way)
        => Ray(feet + Vector3.Up, feet + Vector3.Up + (way * 0.9f)) is null
            && new[] { 0.5f, 0.7f, 0.9f }.Any(far => Ray(feet + (way * far) + new Vector3(0, 0.6f, 0), feet + (way * far) + new Vector3(0, 0.1f, 0)) is not null);

    /// <summary>Whether somebody can see somebody else.</summary>
    /// <param name="who">Who looks.</param>
    /// <param name="whom">At whom.</param>
    /// <returns>Whether nothing solid is between them.</returns>
    public bool Sees(Actor who, Actor whom)
        => Ray(who.Middle, whom.Middle) is null;

    /// <summary>Whether the player can see a place now.</summary>
    /// <param name="place">The place.</param>
    /// <returns>Whether it is in the picture with nothing solid before it.</returns>
    public bool IsShown(Vector3 place)
        => Camera.IsPositionInFrustum(place) && Ray(Camera.GlobalPosition, place) is null;

    /// <summary>Whether the player would see somebody who stood in a place now, so that nobody may appear there. It looks a little around the place too, since the picture moves.</summary>
    /// <param name="feet">Where the feet would be.</param>
    /// <returns>Whether they would be seen.</returns>
    public bool IsWatched(Vector3 feet)
    {
        Vector3 up = Vector3.Up;
        Vector3 aside = Camera.GlobalBasis.X * 0.8f;
        return new[] { up * 0.1f, up * 1.2f, up * 2.5f, up + aside, up - aside }.Any(part => IsShown(feet + part));
    }

    /// <summary>Whether a place is safe to come back to after a fall: firm ground on all sides, and not the bottom of a pit.</summary>
    /// <param name="place">The place.</param>
    /// <returns>Whether it is.</returns>
    public bool IsSafe(Vector3 place)
        => !IsLost(place)
            && new[] { Vector3.Zero, Vector3.Right, Vector3.Left, Vector3.Forward, Vector3.Back }.All(way => Ray(place + (way * 0.6f) + new Vector3(0, 0.5f, 0), place + (way * 0.6f) - new Vector3(0, 0.5f, 0)) is { What: StaticBody3D and not AnimatableBody3D })
            && !fixtures.OfType<IPeril>().Any(peril => peril.Threatens(place));

    /// <summary>Whether a place is one that nobody comes back from.</summary>
    /// <param name="place">The place.</param>
    /// <returns>Whether it is.</returns>
    public bool IsLost(Vector3 place)
    {
        float bottom = Shell.AreaOf(place) switch
        {
            VaultArea.Outside => -16,
            VaultArea.Gatehall => -12,
            VaultArea.Carvings => -9.2f,
            VaultArea.GreatStair => -33,
            VaultArea.Causeway => -42,
            VaultArea.Undercroft => place.Z > -224 ? -38 : -37.4f,
            VaultArea.MasonsStair => -38.5f,
            VaultArea.MasonsGallery => place.Z < -180 ? -14 : -4,
            _ => -41
        };
        return place.Y < bottom;
    }

    /// <summary>Finds a ledge to hold on to.</summary>
    /// <param name="feet">Where the feet are.</param>
    /// <param name="way">Which way to look for it.</param>
    /// <param name="hands">How far above the feet the hands are while hanging.</param>
    /// <returns>Its edge and which way it faces, or null.</returns>
    public (Vector3 Place, Vector3 Out)? FindLedge(Vector3 feet, Vector3 way, float hands)
    {
        Vector3 over = feet + new Vector3(0, hands + 0.5f, 0);
        Vector3 above = over + (way * 0.85f);

        // Under a lintel the rays would begin within the stone, where they see nothing of it, and lead him right through the wall.
        if (Ray(feet + new Vector3(0, 1, 0), over) is not null)
        {
            return null;
        }

        // The top must lie within reach of the hands, be flat, and have room above it.
        if (Ray(above, above - new Vector3(0, 1.15f, 0)) is not { Normal.Y: > 0.8f } top || Ray(over, above) is not null)
        {
            return null;
        }

        Vector3 below = feet with { Y = top.Place.Y - 0.16f };

        if (Ray(below, below + (way * 1.25f)) is not { } face || MathF.Abs(face.Normal.Y) > 0.35f || face.Normal.Dot(way) > -0.45f)
        {
            return null;
        }

        // Nobody hangs with his feet on the ground.
        if (Ray(feet + new Vector3(0, 0.3f, 0), feet - new Vector3(0, 0.55f, 0)) is not null)
        {
            return null;
        }

        Vector3 outward = (face.Normal with { Y = 0 }).Normalized();
        Vector3 stand = top.Place + new Vector3(0, 0.1f, 0);
        return Ray(stand, stand + new Vector3(0, 1.7f, 0)) is null ? (face.Place with { Y = top.Place.Y }, outward) : null;
    }

    /// <summary>What steps sound like in a place.</summary>
    /// <param name="place">The place.</param>
    /// <param name="isHeavy">Whether somebody heavy goes there.</param>
    /// <returns>The sound.</returns>
    public Noise StepNoiseAt(Vector3 place, bool isHeavy)
        => place.Z > 24.5f ? Noise.StepDirt : Shell.WaterAt(place) is not null ? Noise.StepWater : isHeavy ? Noise.StepHeavy : Noise.StepStone;

    /// <summary>Stirs up what lies on the ground, which is dust where it is dry and water where it is not.</summary>
    /// <param name="place">Where.</param>
    /// <param name="size">How much.</param>
    public void Scuff(Vector3 place, float size)
    {
        if (Shell.WaterAt(place) is { } surface)
        {
            Ripple(place with { Y = surface }, size);
            return;
        }

        Effects.Dust(place, size);
    }

    /// <summary>Lets a foot come down, which splashes where the ground is flooded.</summary>
    /// <param name="place">Where.</param>
    /// <param name="share">How hard, from walking at zero to running at one.</param>
    public void Tread(Vector3 place, float share)
    {
        if (Shell.WaterAt(place) is { } surface)
        {
            Ripple(place with { Y = surface }, 0.3f + (0.2f * share));
        }
    }

    /// <summary>Shows the light of the place the hero is in at once.</summary>
    public void Refresh()
    {
        area = null;
        Enlighten(0);
    }

    /// <inheritdoc />
    public override void _Process(double delta)
    {
        if (IsStill)
        {
            return;
        }

        float real = MathF.Min((float)delta, 0.1f);
        float share = Pace;
        Effects.Pace = Fires.Pace = Sky.Pace = Pace;

        if (hold > 0)
        {
            hold -= real;
            share *= 0.04f;
        }

        float time = real * share;
        int count = Math.Max(1, (int)MathF.Ceiling(time * 60 - 0.01f));
        pilot.Look(this, real);

        for (int index = 0; index < count; index++)
        {
            Advance(time / count);
        }

        Enlighten(1.6f);
        Camera.Advance(real);
        Shell.Tread(Friends.Concat(foes).Where(actor => actor.Visible).OrderBy(actor => actor.GlobalPosition.DistanceSquaredTo(Camera.GlobalPosition))
            .Select(actor => new Vector4(actor.GlobalPosition.X, actor.GlobalPosition.Y, actor.GlobalPosition.Z, actor.Radius + 0.25f)));
    }

    // The ring on the ground below where a heavy blow has landed.
    private void Quiver(Vector3 place)
        => Shock(place with { Y = place.Y - 1.1f }, 4.5f, new Color(1, 0.7f, 0.4f, 0.7f), 0.35f);

    private void Ripple(Vector3 surface, float size)
    {
        Effects.Play(Burst.Drops, surface, Vector3.Up, null, size);
        Effects.Ring(surface, 1.1f + (size * 1.6f), ripple, 0.9f);
    }

    private void Advance(float step)
    {
        Step = step;

        // The story goes on first. What it changes together with the picture has to be seen in that very picture, and nobody in the pose of the one before.
        Clock.Advance(step);
        Ring.Most = IsFrenzied ? int.MaxValue : Hero.IsChampion ? Rules.Attackers : 1;
        Ring.Apart = IsFrenzied ? 0.06 : 0.35;
        Hero.Advance(step);

        // Nobody is to walk after him to where he jumped or fell.
        if (Hero.IsOnFloor())
        {
            Path.Add(Hero.GlobalPosition);
        }

        foreach (Actor actor in comrades.Cast<Actor>().Concat(foes).Where(actor => !actor.IsFrozen).ToArray())
        {
            actor.Advance(step);
        }

        foreach (IFixture fixture in fixtures.ToArray())
        {
            fixture.Advance(step);
        }

        for (int index = hooks.Count - 1; index >= 0; index--)
        {
            hooks[index].Advance(step);

            if (hooks[index].IsSpent)
            {
                hooks[index].QueueFree();
                hooks.RemoveAt(index);
            }
        }

        foreach (Foe gone in foes.Where(foe => foe.IsGone).ToArray())
        {
            Dismiss(gone);
        }

        Part(step);
        Effects.Advance(step);
        int count = foes.Count(foe => foe.IsAlive && foe.State != FoeState.Idle && foe.WayTo(Hero.GlobalPosition).Length() < 16);
        Hero.IsAlert = count > 0;
        Camera.Retreat = Mathf.Lerp(Camera.Retreat, MathF.Min(1.3f, count * 0.24f), 1 - MathF.Exp(-1.5f * step));

        if (Hero.IsAlive && Hero.State != HeroState.Acting && (IsLost(Hero.GlobalPosition) || Hero.Fallen > 11 || Hero.IsWedged))
        {
            Lost?.Invoke();
        }
    }

    // Nobody stands in the same place as somebody else.
    private void Part(float step)
    {
        Actor[] all = [.. Friends.Concat(foes).Where(actor => actor.IsAlive && !actor.IsFlying)];

        for (int first = 0; first < all.Length; first++)
        {
            for (int second = first + 1; second < all.Length; second++)
            {
                Vector3 off = all[first].WayTo(all[second].GlobalPosition);
                float far = off.Length();
                float least = all[first].Radius + all[second].Radius;

                if (far >= least || MathF.Abs(all[first].GlobalPosition.Y - all[second].GlobalPosition.Y) > 1.7f)
                {
                    continue;
                }

                Vector3 way = far > 0.01f ? off / far : Vector3.Right;
                float over = (least - far) * (1 - MathF.Exp(-26 * step));
                float share = all[first] == Hero ? Hero.State == HeroState.Dodge ? 0 : 0.12f : 0.5f;

                if (all[first] is not MaximumMight.Hero { State: HeroState.Hang or HeroState.Climb })
                {
                    all[first].MoveAndCollide(way * -over * share);
                }

                all[second].MoveAndCollide(way * over * (1 - share));
            }
        }
    }

    private void Enlighten(float seconds)
    {
        VaultArea now = Seen ?? Shell.AreaOf(Hero.GlobalPosition);
        bool isAiryNow = Airs.IsAiry(now, Hero.GlobalPosition.Y);

        if (now != area)
        {
            area = now;
            isAiry = isAiryNow;
            Shell.Show(now);
            Sky.Become(Airs.Of(now, Shell.State, Hero.GlobalPosition.Y), seconds);
        }
        else if (isAiry != isAiryNow)
        {
            // Within one part it comes in slowly, as he climbs.
            isAiry = isAiryNow;
            Sky.Become(Airs.Of(now, Shell.State, Hero.GlobalPosition.Y), seconds * 3);
        }
    }
}
