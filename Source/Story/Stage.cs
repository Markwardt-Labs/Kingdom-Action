namespace Markwardt.MaximumMight;

/// <summary>What the story is told with: talk, moves, pictures, fights and hints. Everything waits by the clock of the world, and a scene that is skipped jumps to how it would have ended.</summary>
internal sealed class Stage
{
    /// <summary>Sets the stage.</summary>
    /// <param name="kit">Everything the screens share.</param>
    /// <param name="world">The world.</param>
    /// <param name="overlay">What is drawn over it.</param>
    /// <param name="veil">The black sheet.</param>
    /// <param name="heroName">What the hero is called.</param>
    /// <param name="seen">The scenes that have been seen since the game was opened, which are not shown again after a fall.</param>
    public Stage(GameKit kit, World world, Overlay overlay, Veil veil, string heroName, HashSet<string> seen)
    {
        Kit = kit;
        World = world;
        Overlay = overlay;
        HeroName = heroName;
        Dressing = new Dressing(world);
        this.veil = veil;
        this.seen = seen;
        world.Hit += (who, result) => blocks += who == Hero && result == HitResult.Blocked ? 1 : 0;
    }

    private readonly Veil veil;
    private readonly HashSet<string> seen;
    private readonly Dictionary<Actor, (Vector3 Goal, float? Yaw)> sent = [];
    private readonly List<(Foe Foe, Actor? Prey)> hushed = [];
    private readonly List<(Fence Fence, string Words, Actor? Who)> fences = [];
    private readonly Dictionary<AmbushPlan, Ambush> posted = [];
    private int chats;
    private Task talk = Task.CompletedTask;
    private int blocks;
    private float held;
    private float fenceRest;
    private bool isLeaving;
    private bool isStale;
    private bool isEnding;
    private bool isUp;
    private Actor? speaker;
    private Actor? answered;

    /// <summary>A safe point has been reached.</summary>
    public event Action<StoryPoint>? Saved;

    /// <summary>The story has come to its end for now.</summary>
    public event Action? Ended;

    /// <summary>Everything the screens share.</summary>
    public GameKit Kit { get; }

    /// <summary>The world.</summary>
    public World World { get; }

    /// <summary>What is drawn over the world.</summary>
    public Overlay Overlay { get; }

    /// <summary>Everything in the temple that moves or burns.</summary>
    public Dressing Dressing { get; }

    /// <summary>What the hero is called.</summary>
    public string HeroName { get; set; }

    /// <summary>Who stands in wait, and where.</summary>
    public AmbushBook Ambushes { get; } = new();

    /// <summary>The hero.</summary>
    public Hero Hero => World.Hero;

    /// <summary>Whether a scene plays that the player only watches.</summary>
    public bool IsScene { get; private set; }

    /// <summary>Whether the scene is being skipped.</summary>
    public bool IsSkipping { get; private set; }

    /// <summary>Whether somebody talks in passing.</summary>
    public bool IsTalking => !talk.IsCompleted;

    /// <summary>How many blows the hero has stopped with his guard.</summary>
    public int Blocks => blocks;

    /// <summary>Finds one of the squad.</summary>
    /// <param name="who">Who.</param>
    public Comrade this[CastId who] => World.Comrades.First(comrade => comrade.Member.Id == who);

    /// <summary>Whether one of the squad is there.</summary>
    /// <param name="who">Who.</param>
    /// <returns>Whether they are.</returns>
    public bool Has(CastId who)
        => World.Comrades.Any(comrade => comrade.Member.Id == who);

    /// <summary>Begins a scene: the player only watches until it is closed.</summary>
    /// <param name="name">The name of the scene.</param>
    public void Open(string name)
    {
        // One scene can follow right on another. Skipping one does not skip the next.
        if (IsSkipping)
        {
            Settle();
            IsSkipping = false;
        }

        // Whoever was just leaving the one before had asked for the black sheet, which nobody would draw away again.
        if (isLeaving)
        {
            veil.Open(0.5f);
        }

        IsScene = true;
        Attend(null);
        chats++;
        held = 0;
        isStale = true;
        isLeaving = false;
        Overlay.Hints.Hush();
        Overlay.Hints.Withdraw();
        Overlay.Bubbles.Clear();
        Overlay.Bars.Tell([], 0);
        Overlay.Bars.IsClosed = true;
        Hero.Act(true);
        World.IsFrenzied = false;
        World.Camera.Release();

        foreach (Comrade comrade in World.Comrades.Where(comrade => comrade.IsAlive))
        {
            comrade.IsActing = true;
        }

        // Whoever is still fighting waits until it is over.
        hushed.Clear();

        foreach (Foe foe in World.Foes.Where(foe => foe.IsAlive && foe.State != FoeState.Idle))
        {
            hushed.Add((foe, foe.Prey));
            foe.Calmly();
        }

        if (!seen.Add(name))
        {
            if (veil.Openness <= 0)
            {
                IsSkipping = true;
            }
            else
            {
                Leave();
            }
        }
    }

    /// <summary>Ends the scene and gives the hero back to the player.</summary>
    /// <param name="seconds">How long the camera takes to get back to him.</param>
    /// <param name="yaw">Which way the camera looks then, or null for the way he looks.</param>
    public void Close(float seconds = 1, float? yaw = null)
    {
        Settle();
        IsScene = false;
        Attend(null);
        World.Pace = 1;
        Overlay.Bubbles.Clear();
        Overlay.Bars.Tell([], 0);
        Overlay.Bars.IsClosed = false;
        Hero.Gaze = null;
        Hero.Stance = null;
        Hero.Act(false);
        World.Camera.Settle(yaw ?? Hero.Yaw);
        World.Camera.Film(null, IsSkipping ? 0 : seconds);

        foreach (Comrade comrade in World.Comrades.Where(comrade => comrade.IsAlive))
        {
            comrade.IsActing = false;
            comrade.Gaze = null;
            comrade.Stance = null;
        }

        foreach ((Foe foe, Actor? prey) in hushed.Where(each => GodotObject.IsInstanceValid(each.Foe)))
        {
            foe.Wake(prey ?? Hero, false);
        }

        hushed.Clear();

        if (IsSkipping)
        {
            IsSkipping = false;
            Overlay.Bars.Settle();
        }

        // Also when the sheet is still on its way, or it would leave the next scene instead.
        if (isLeaving)
        {
            isLeaving = false;
            veil.Open(0.5f);
        }
    }

    /// <summary>Leaves the scene behind the black sheet.</summary>
    public void Leave()
    {
        if (!IsScene || IsSkipping || isLeaving || isEnding)
        {
            return;
        }

        isLeaving = true;
        veil.Close(() =>
        {
            if (IsScene)
            {
                IsSkipping = true;
                Overlay.Bubbles.Clear();
                Settle();
            }
            else
            {
                veil.Open(0.4f);
            }
        }, 0.3f);
    }

    /// <summary>Shows a picture of the scene.</summary>
    /// <param name="shot">The picture.</param>
    public void Film(Shot shot)
    {
        if (!IsSkipping)
        {
            World.Camera.Film(shot);

            if (shot.Blend <= 0)
            {
                Overlay.Bubbles.Cut();
            }
        }
    }

    /// <summary>Makes a picture of somebody over the shoulder of the one he talks to.</summary>
    /// <param name="listener">Where the one stands who listens.</param>
    /// <param name="speaker">Where the one stands who talks.</param>
    /// <param name="side">How far to the right of the listener the picture is taken from, or to the left when negative.</param>
    /// <param name="seconds">How long it takes to get a little closer.</param>
    /// <param name="fov">The angle it sees.</param>
    /// <returns>The picture.</returns>
    public Shot Over(Vector3 listener, Vector3 speaker, float side = 0.7f, float seconds = 9, float fov = 36)
    {
        Vector3 way = ((speaker - listener) with { Y = 0 }).Normalized();
        Vector3 right = new(-way.Z, 0, way.X);
        Vector3 from = listener - (way * 1.2f) + (right * side) + new Vector3(0, 1.74f, 0);
        Vector3 at = speaker - (right * side * 0.4f) + new Vector3(0, 1.46f, 0);
        return new Shot(from, at) { To = from + (way * 0.16f), Seconds = seconds, Fov = fov };
    }

    /// <summary>Makes a picture of somebody's face.</summary>
    /// <param name="who">Where he stands.</param>
    /// <param name="yaw">Which way he looks.</param>
    /// <param name="turn">How far around him the picture is taken from.</param>
    /// <param name="far">How far away from him.</param>
    /// <param name="seconds">How long it takes to get a little closer.</param>
    /// <returns>The picture.</returns>
    public Shot Face(Vector3 who, float yaw, float turn = 0.5f, float far = 1.9f, float seconds = 7)
    {
        Vector3 way = new(MathF.Sin(yaw + turn), 0, MathF.Cos(yaw + turn));
        Vector3 at = who + new Vector3(0, 1.5f, 0);
        Vector3 from = who + (way * far) + new Vector3(0, 1.6f, 0);
        return new Shot(from, at) { To = from - (way * 0.14f), Seconds = seconds, Fov = 36 };
    }

    /// <summary>Lets time pass, and hears whether the player wants to go on or to leave the scene.</summary>
    /// <param name="delta">The seconds.</param>
    /// <param name="isHeld">Whether the button to go on is held.</param>
    /// <param name="isPressed">Whether it has just been pressed.</param>
    public void Advance(float delta, bool isHeld, bool isPressed)
    {
        // Whoever still holds a button from the fight before does not mean to leave the scene.
        isStale &= isHeld;

        if (IsScene && !IsSkipping && !isEnding)
        {
            held = isHeld && !isLeaving && !isStale ? held + delta : 0;
            Overlay.Bars.Held = held > 0.25f ? Math.Clamp((held - 0.25f) / 0.75f, 0, 1) : 0;

            if (isPressed)
            {
                Overlay.Bars.Remind();
                Overlay.Bars.Hasten();
                Overlay.Bubbles.Hasten();
            }

            if (held >= 1)
            {
                held = 0;
                Kit.Sounds.Play(Noise.UiBack);
                Leave();
            }
        }
        else
        {
            Overlay.Bars.Held = 0;
        }

        foreach (Actor friend in World.Friends)
        {
            friend.Figure.Watched = Watched(friend);
        }

        fenceRest -= delta;

        if (!IsScene && fenceRest <= 0 && fences.Find(each => each.Fence.Stops(Hero)) is { Fence: not null } stopping)
        {
            fenceRest = 7;
            Actor who = stopping.Who is { IsAlive: true } ? stopping.Who : Hero;
            Overlay.Bubbles.Say(who, stopping.Words, who == Hero ? BubbleShape.Thought : BubbleShape.Remark);
        }
    }

    /// <summary>Draws the black sheet over a scene.</summary>
    /// <param name="seconds">How long it takes.</param>
    /// <returns>A task that ends when nothing can be seen any more.</returns>
    public async Task Darken(float seconds)
    {
        if (!IsSkipping && !isLeaving)
        {
            bool isDark = false;
            veil.Close(() => isDark = true, seconds);
            await World.Clock.Until(() => isDark || IsSkipping);
        }
    }

    /// <summary>Draws the black sheet away again.</summary>
    /// <param name="seconds">How long it takes.</param>
    public void Lighten(float seconds)
    {
        if (!IsSkipping && !isLeaving)
        {
            veil.Open(seconds);
        }
    }

    /// <summary>Waits for some time, unless the scene is skipped.</summary>
    /// <param name="seconds">The seconds.</param>
    /// <returns>A task that ends then.</returns>
    public Task Wait(float seconds)
    {
        double end = World.Clock.Now + seconds;
        return Until(() => World.Clock.Now >= end);
    }

    /// <summary>Waits until something is so, or the scene is skipped.</summary>
    /// <param name="isDone">Tells whether it is.</param>
    /// <returns>A task that ends then.</returns>
    public Task Until(Func<bool> isDone)
        => World.Clock.Until(() => IsSkipping || isDone());

    /// <summary>Waits until the hero has come to a place.</summary>
    /// <param name="isThere">Tells whether he has, from where he is.</param>
    /// <returns>A task that ends then.</returns>
    public Task Reach(Func<Vector3, bool> isThere)
        => World.Clock.Until(() => Hero.IsAlive && isThere(Hero.GlobalPosition));

    /// <summary>Waits until all of these are dead.</summary>
    /// <param name="foes">The minions.</param>
    /// <returns>A task that ends then.</returns>
    public Task Beat(IEnumerable<Foe> foes)
    {
        Foe[] all = [.. foes];
        return World.Clock.Until(() => Hero.IsAlive && all.All(foe => !GodotObject.IsInstanceValid(foe) || !foe.IsAlive));
    }

    /// <summary>Tells something to the player in a scene, outside of the world, and waits until it has been read.</summary>
    /// <param name="text">What.</param>
    /// <returns>A task that ends then.</returns>
    public async Task Narrate(string text)
    {
        if (IsSkipping)
        {
            return;
        }

        Overlay.Bars.Tell(new TextFlow(Kit.Ui.Bold, 28, 1100).Break(text), 3 + (text.Length * 0.05f));
        await Until(() => Overlay.Bars.IsTold);
        Overlay.Bars.Tell([], 0);
    }

    /// <summary>Lets somebody call out to the hero while the game goes on. It ends any talk in passing.</summary>
    /// <param name="who">Who.</param>
    /// <param name="text">What.</param>
    public void Call(Actor who, string text)
    {
        chats++;
        Overlay.Bubbles.Say(who, text, BubbleShape.Shout);
    }

    /// <summary>Lets somebody say something in a scene, and waits until it has been read.</summary>
    /// <param name="who">Who.</param>
    /// <param name="text">What.</param>
    /// <param name="mood">What they feel, or null for no change.</param>
    /// <param name="shape">How it is meant.</param>
    /// <returns>A task that ends then.</returns>
    public async Task Say(Actor who, string text, Mood? mood = null, BubbleShape shape = BubbleShape.Speech)
    {
        // What they feel stays with them, also when nobody hears them say it. Only a roar ends with the words.
        Face face = who.Figure.Face;
        Mood before = face.Mood == Mood.Roaring ? Mood.Grim : face.Mood;
        Mood after = mood is Mood.Roaring ? before : mood ?? before;
        face.Mood = IsSkipping ? after : mood ?? before;

        if (IsSkipping)
        {
            return;
        }

        if (shape != BubbleShape.Thought)
        {
            Attend(who);
        }

        Animator motion = who.Figure.Motion;
        Bubble bubble = Overlay.Bubbles.Say(who, text, shape);
        string gestures = who.Stance is null ? "Talk" : $"{who.Stance}Talk";
        // Gestures made for another body's seat would put the hands through the legs.
        bool isMoving = shape == BubbleShape.Speech && who.IsAlive && motion.Act is null && (who.Stance is null ? motion.Knows(gestures) : who.Figure.Own.Contains(gestures));

        if (isMoving)
        {
            motion.Overlay(gestures, 0.3f);
        }

        // The hands stop with the mouth, and not only once it has been read, but no gesture is broken off right after it has begun.
        double least = World.Clock.Now + 1.3;
        await Until(() => bubble.IsOver || (bubble.IsSaid && World.Clock.Now >= least));

        if (isMoving && motion.IsOverlaid(gestures))
        {
            motion.Overlay(null, 0.6f);
        }

        // Whoever was killed in the middle of it shows that instead.
        face.Mood = face.Mood == Mood.Roaring ? after : face.Mood;
        await Until(() => bubble.IsOver);
        bubble.End();
    }

    /// <summary>Lets somebody shout something in a scene.</summary>
    /// <param name="who">Who.</param>
    /// <param name="text">What.</param>
    /// <returns>A task that ends when it has been read.</returns>
    public Task Shout(Actor who, string text)
        => Say(who, text, Mood.Roaring, BubbleShape.Shout);

    /// <summary>Lets the hero think something in a scene.</summary>
    /// <param name="text">What.</param>
    /// <param name="mood">What his face shows, or null to leave it as it is.</param>
    /// <returns>A task that ends when it has been read.</returns>
    public Task Think(string text, Mood? mood = null)
        => Say(Hero, text, mood, BubbleShape.Thought);

    /// <summary>Lets a few people talk in passing while the game goes on, once those who talk already have finished. A scene or an alarm ends it. What stands in parentheses is only thought.</summary>
    /// <param name="lines">Who says what.</param>
    public void Chat(params (Actor Who, string Text)[] lines)
        => talk = Gossip(chats, talk, lines);

    /// <summary>Lets a few people say at once what cannot wait, whoever is talking.</summary>
    /// <param name="lines">Who says what.</param>
    public void Alarm(params (Actor Who, string Text)[] lines)
        => talk = Gossip(++chats, Task.CompletedTask, lines);

    /// <summary>Lets the hero think something while the game goes on, once nobody talks.</summary>
    /// <param name="text">What.</param>
    public void Muse(string text)
        => Chat((Hero, $"({text})"));

    /// <summary>Waits until those who talk in passing have finished.</summary>
    /// <returns>A task that ends then, or when a scene begins.</returns>
    public Task Listen()
        => World.Clock.Until(() => IsScene || !IsTalking);

    /// <summary>Puts somebody somewhere at once, on the ground.</summary>
    /// <param name="who">Who.</param>
    /// <param name="place">Where.</param>
    /// <param name="yaw">Which way they look.</param>
    public void Put(Actor who, Vector3 place, float yaw)
    {
        sent.Remove(who);
        who.IsFrozen = false;

        // What they looked at from where they were would turn them away again.
        who.Gaze = null;
        who.Put(Ground(place), yaw);
    }

    /// <summary>Puts whoever is not where they were sent there at once, whether they are still on the way or were pushed aside. Nobody may be in the picture, neither where they are nor where they go.</summary>
    /// <param name="all">Who.</param>
    public void Gather(params Actor[] all)
    {
        foreach (Actor who in all)
        {
            if (sent.TryGetValue(who, out (Vector3 Goal, float? Yaw) way) && who.WayTo(way.Goal).Length() > 0.5f)
            {
                Put(who, way.Goal, way.Yaw ?? who.Yaw);
            }
        }
    }

    /// <summary>Finds the ground below a place.</summary>
    /// <param name="place">The place, at most two meters above or below the ground.</param>
    /// <returns>The place on the ground.</returns>
    public Vector3 Ground(Vector3 place)
        => World.Ray(place + new Vector3(0, 2, 0), place - new Vector3(0, 3, 0)) is { } found ? found.Place + new Vector3(0, 0.02f, 0) : place;

    /// <summary>Sends somebody somewhere, and does not wait.</summary>
    /// <param name="who">Who.</param>
    /// <param name="goal">Where to.</param>
    /// <param name="speed">How fast.</param>
    /// <param name="yaw">Which way they look once they are there, or null for the way they came.</param>
    public void Send(Actor who, Vector3 goal, float speed, float? yaw = null)
    {
        if (IsSkipping)
        {
            Put(who, goal, yaw ?? who.Yaw);
            return;
        }

        who.Send(goal, speed);
        sent[who] = (goal, yaw);
        who.Gaze = yaw is { } turn ? goal + (new Vector3(MathF.Sin(turn), 0, MathF.Cos(turn)) * 20) : null;
    }

    /// <summary>Sends somebody somewhere, and waits until they are there.</summary>
    /// <param name="who">Who.</param>
    /// <param name="goal">Where to.</param>
    /// <param name="speed">How fast.</param>
    /// <param name="yaw">Which way they look once they are there, or null for the way they came.</param>
    /// <returns>A task that ends then.</returns>
    public async Task Go(Actor who, Vector3 goal, float speed, float? yaw = null)
    {
        Send(who, goal, speed, yaw);
        await Until(() => who.Errand is null);
        sent.Remove(who);

        if (IsSkipping)
        {
            Put(who, goal, yaw ?? who.Yaw);
        }
    }

    /// <summary>Lets somebody leap, climb or fall in a scene, and does not wait.</summary>
    /// <param name="who">Who.</param>
    /// <param name="legs">The lines they follow, one after the other.</param>
    public void Fly(Actor who, params Flight[] legs)
    {
        if (IsSkipping)
        {
            who.Put(legs[^1].Goal, who.Yaw);
            return;
        }

        who.Fly(legs);
        sent[who] = (legs[^1].Goal, null);
    }

    /// <summary>Lets time pass slower for a moment of a scene, or as fast as usual again.</summary>
    /// <param name="pace">How fast, where one is as usual.</param>
    public void Slow(float pace)
        => World.Pace = IsSkipping ? 1 : pace;

    /// <summary>Lets everybody look at something.</summary>
    /// <param name="at">What.</param>
    /// <param name="who">Who looks.</param>
    public void Look(Vector3 at, params Actor[] who)
    {
        foreach (Actor each in who)
        {
            each.Gaze = at;

            if (IsSkipping)
            {
                each.Face(at);
            }
        }
    }

    /// <summary>Lets people show what they feel about something they only see or hear.</summary>
    /// <param name="mood">What they feel.</param>
    /// <param name="who">Who feels it.</param>
    public void Feel(Mood mood, params Actor[] who)
    {
        foreach (Actor each in who)
        {
            each.Figure.Face.Mood = mood;
        }
    }

    /// <summary>Lets somebody do something, and waits until it is done.</summary>
    /// <param name="who">Who.</param>
    /// <param name="clip">What.</param>
    /// <param name="holds">Whether they stay as they are at the end of it.</param>
    /// <param name="speed">How fast.</param>
    /// <param name="fade">The seconds it takes to get into it.</param>
    /// <returns>A task that ends then.</returns>
    public Task Perform(Actor who, string clip, bool holds = false, float speed = 1, float fade = 0.15f)
    {
        Animator motion = who.Figure.Motion;

        if (IsSkipping)
        {
            if (holds)
            {
                motion.Perform(clip, 0, 1, MathF.Max(0, motion.LengthOf(clip) - 0.02f), -1, true);
            }

            return Task.CompletedTask;
        }

        if (!motion.Perform(clip, fade, speed, 0, -1, holds))
        {
            return Wait(0.6f);
        }

        float end = motion.LengthOf(clip) - 0.05f;
        return Until(() => motion.Act != clip || motion.ActTime >= end);
    }

    /// <summary>Lets somebody strike somebody else in a scene.</summary>
    /// <param name="from">Who strikes.</param>
    /// <param name="on">Who is struck.</param>
    /// <param name="fate">What comes of it.</param>
    /// <param name="clip">The blow, or null for their usual one.</param>
    /// <returns>A task that ends when the blow has landed.</returns>
    public async Task Strike(Actor from, Actor on, HitResult fate, string? clip = null)
    {
        Blow blow = from is Foe foe ? foe.Kind.First : new BlowBook().Swing;
        string name = clip ?? blow.Clip;
        float impact = clip is null ? blow.Impacts[0] : 0.5f;

        if (!IsSkipping)
        {
            from.Face(on.GlobalPosition);
            from.Figure.Motion.Perform(from.Figure.Motion.Knows(name) ? name : "Hook", 0.12f);
            Kit.Sounds.Play(from is Foe ? Noise.FoeAttack : Noise.ManEffort, from.GlobalPosition, 0, from.Member.Pitch);
            await Wait(impact);
        }

        Vector3 way = from.WayTo(on.GlobalPosition).Normalized();
        Land(on, way, fate);
    }

    /// <summary>Lets a blow land on somebody in a scene, wherever it came from.</summary>
    /// <param name="on">Who is struck.</param>
    /// <param name="way">Which way it goes.</param>
    /// <param name="fate">What comes of it.</param>
    /// <param name="fall">How one of the squad dies of it, or null for the usual way.</param>
    public void Land(Actor on, Vector3 way, HitResult fate, string? fall = null)
    {
        if (!IsSkipping)
        {
            World.Show(fate, on.Middle - (way * 0.3f), way, fate == HitResult.Killed);
            World.Camera.Shake(fate == HitResult.Killed ? 0.6f : 0.35f);
        }

        switch (fate)
        {
            case HitResult.Killed when on is Foe foe:
                foe.Suffer(new Hit(null, 1000, way, 5, true));
                break;

            case HitResult.Killed when on is Comrade comrade:
                comrade.Die(fall ?? "Fall");

                if (IsSkipping)
                {
                    comrade.LieDead(fall ?? "Fall");
                }

                break;

            case HitResult.Blocked when !IsSkipping:
                on.Figure.Motion.Perform(on.Figure.Motion.Knows("BlockHit") ? "BlockHit" : "Block", 0.05f, 1, 0, 0.35f);
                break;

            case HitResult.Landed when !IsSkipping:
                on.Figure.Motion.Perform("Hit", 0.06f);
                Kit.Sounds.Play(on is Foe ? Noise.FoeHurt : Noise.ManHurt, on.GlobalPosition, 0, on.Member.Pitch);
                break;
        }
    }

    /// <summary>Lets a crowd be heard for a while.</summary>
    /// <param name="place">Where it is.</param>
    /// <param name="volume">How much louder or softer than usual, in decibels.</param>
    public void Swarm(Vector3 place, float volume = 0)
    {
        if (!IsSkipping)
        {
            World.Add(new Din(World, Noise.FoeHorde, place, volume));
        }
    }

    /// <summary>Whether the player would see somebody who was brought to a place now.</summary>
    /// <param name="place">The place, at most two meters above or below the ground.</param>
    /// <returns>Whether they would be seen, which never happens while the picture is black.</returns>
    public bool IsWatched(Vector3 place)
        => veil.Openness > 0 && World.IsWatched(Ground(place));

    /// <summary>Brings minions in. Nobody may appear before the eyes of the player, so whoever calls this has made sure that the places are not in the picture: <see cref="Arrive"/> and <see cref="Reinforce"/> do so while the game goes on, and a scene turns its picture away first.</summary>
    /// <param name="who">Which kind and where, with the way they look.</param>
    /// <returns>The minions, who do nothing yet.</returns>
    public Foe[] Bring(params (CastId Kind, Vector3 Place, float Yaw)[] who)
        => [.. who.Select(each => World.Bring(World.Kinds[each.Kind], Ground(each.Place), each.Yaw))];

    /// <summary>Brings minions in where there is no ground: they hang on a wall or crouch in an opening, and stay there until they climb or leap in.</summary>
    /// <param name="who">Which kind and where, with the way they look.</param>
    /// <returns>The minions, who do nothing yet.</returns>
    public Foe[] Hang(params (CastId Kind, Vector3 Place, float Yaw)[] who)
    {
        Foe[] foes = [.. who.Select(each => World.Bring(World.Kinds[each.Kind], each.Place, each.Yaw))];

        foreach (Foe foe in foes)
        {
            foe.IsFrozen = true;
        }

        return foes;
    }

    /// <summary>Brings minions in while the game goes on, as soon as none of their places is in the picture. Whoever goes on watching those places is shown something else for a moment.</summary>
    /// <param name="who">Which kind and where, with the way they look.</param>
    /// <returns>The minions, who do nothing yet.</returns>
    public async Task<Foe[]> Arrive(params (CastId Kind, Vector3 Place, float Yaw)[] who)
    {
        double patience = World.Clock.Now + 5;
        await World.Clock.Until(() => Hero.IsAlive && (World.Clock.Now >= patience || !who.Any(each => IsWatched(each.Place))));
        return who.Any(each => IsWatched(each.Place)) ? await Reinforce($"arrival at {who[0].Place}", Hero, null, who) : Bring(who);
    }

    /// <summary>Brings minions in during a short scene: the picture cuts to somebody from the side the minions come from, which leaves them behind it, and the game goes on looking their way. While the hero is to be seen and stands among their places, it waits until he has left them.</summary>
    /// <param name="name">The name of the scene.</param>
    /// <param name="watcher">Who is seen, and sees them come.</param>
    /// <param name="words">What is said about it, or null for nothing.</param>
    /// <param name="who">Which kind and where, with the way they look.</param>
    /// <returns>The minions, who do nothing yet.</returns>
    public async Task<Foe[]> Reinforce(string name, Actor watcher, string? words, params (CastId Kind, Vector3 Place, float Yaw)[] who)
    {
        if (watcher == Hero)
        {
            // Among their places, a picture of him would show them.
            await World.Clock.Until(() => Hero.IsAlive && who.All(each => Hero.WayTo(each.Place).Length() > 3.2f));
        }

        Vector3 middle = who.Aggregate(Vector3.Zero, (sum, each) => sum + each.Place) / who.Length;
        Vector3 way = watcher.WayTo(middle).Normalized();
        float yaw = MathF.Atan2(way.X, way.Z);
        Open(name);
        Look(middle, watcher);
        watcher.Face(middle);
        Shot shot = Face(watcher.GlobalPosition, yaw, 0.25f, 2.2f) with { Blend = 0 };

        // A wall at his side does not get between him and the picture.
        if (World.Ray(shot.At, shot.From) is { } wall)
        {
            Vector3 from = shot.At.Lerp(wall.Place, 0.85f);
            shot = shot with { From = from, To = from };
        }

        Film(shot);
        Foe[] foes = Bring(who);
        await (words is null ? Wait(0.9f) : Say(watcher, words, Mood.Grim));
        Close(0, yaw);
        return foes;
    }

    /// <summary>Brings in those who stand in wait somewhere, unless they are there already. It is called while the place cannot be seen, which may be well before the part of the story they belong to.</summary>
    /// <param name="plan">Who, and where.</param>
    /// <returns>The minions together.</returns>
    public Ambush Post(AmbushPlan plan)
        => posted.TryGetValue(plan, out Ambush? there) ? there : posted[plan] = World.Add(new Ambush(World, Bring([.. plan.Who]), plan.Sight));

    /// <summary>Lets minions go for somebody.</summary>
    /// <param name="foes">The minions.</param>
    /// <param name="prey">Whom.</param>
    /// <param name="isShown">Whether they stop to show it.</param>
    public void Rouse(IEnumerable<Foe> foes, Actor? prey = null, bool isShown = false)
    {
        foreach (Foe foe in foes)
        {
            foe.Stay();
            foe.IsFrozen = false;
            foe.Wake(prey ?? Hero, isShown);
        }
    }

    /// <summary>Leaves a minion to the hero for a while, for the squad is so quick that he would have nothing to learn from.</summary>
    /// <param name="foe">The minion.</param>
    /// <param name="isDone">Tells whether he has learned it.</param>
    /// <param name="seconds">For how long at most.</param>
    /// <returns>A task that ends when all of them go for it.</returns>
    public async Task Spare(Foe foe, Func<bool> isDone, float seconds)
    {
        foe.IsSpared = true;
        double end = World.Clock.Now + seconds;
        await World.Clock.Until(() => World.Clock.Now >= end || isDone());
        foe.IsSpared = false;
    }

    /// <summary>Lets the squad fight, or stand back.</summary>
    /// <param name="isFighting">Whether they fight.</param>
    /// <param name="who">Who, or nobody for all of them.</param>
    public void Command(bool isFighting, params CastId[] who)
    {
        foreach (Comrade comrade in World.Comrades.Where(comrade => comrade.IsAlive && (who.Length == 0 || who.Contains(comrade.Member.Id))))
        {
            comrade.IsFighting = isFighting;
        }
    }

    /// <summary>Lets the squad follow the hero, one behind the other.</summary>
    /// <param name="who">Who, the first of them nearest to him.</param>
    public void Follow(params CastId[] who)
    {
        for (int index = 0; index < who.Length; index++)
        {
            Comrade comrade = this[who[index]];
            comrade.IsActing = false;
            comrade.Place = new Vector2(2 + (index * 1.15f), index % 2 == 0 ? -0.75f : 0.75f);
        }
    }

    /// <summary>Lets the squad go ahead of the hero, until he has come far enough or a scene begins.</summary>
    /// <param name="march">Who goes, and which way.</param>
    /// <param name="isThere">Tells whether he has come far enough, from where he is.</param>
    /// <param name="calls">What is called out to him, one after the other, when they have to wait and nobody talks. Nothing where they talk on the way.</param>
    /// <returns>A task that ends then.</returns>
    public async Task Lead(March march, Func<Vector3, bool> isThere, params (CastId Who, string Text)[] calls)
    {
        int called = 0;
        double callAt = 0;
        await World.Clock.Until(() =>
        {
            if (IsScene)
            {
                return true;
            }

            march.Advance();

            if (march.IsWaiting && !IsTalking && calls.Length > 0 && World.Clock.Now >= callAt)
            {
                (CastId who, string text) = calls[called++ % calls.Length];
                Call(this[who], text);
                callAt = World.Clock.Now + 7;
            }

            return Hero.IsAlive && isThere(Hero.GlobalPosition);
        });
    }

    /// <summary>Lets some of the squad stay where they are.</summary>
    /// <param name="who">Who.</param>
    public void Stay(params CastId[] who)
    {
        foreach (CastId each in who)
        {
            this[each].Place = null;
        }
    }

    /// <summary>Keeps the hero from going somewhere for now.</summary>
    /// <param name="place">The middle of the foot of the border.</param>
    /// <param name="size">How large it is.</param>
    /// <param name="words">What is said to him when he tries.</param>
    /// <param name="who">Who says it, or null when he thinks it himself.</param>
    public void Bar(Vector3 place, Vector3 size, string words, Actor? who = null)
        => fences.Add((World.Add(new Fence(place, size)), words, who));

    /// <summary>Lets him go everywhere again.</summary>
    public void Unbar()
    {
        fences.ForEach(each => World.Remove(each.Fence));
        fences.Clear();
    }

    /// <summary>Explains the controls.</summary>
    /// <param name="what">What the keys do.</param>
    /// <param name="keys">The actions they belong to.</param>
    public void Hint(string what, params StringName[] keys)
        => Overlay.Hints.Explain(what, keys);

    /// <summary>Stops explaining.</summary>
    public void Unhint()
        => Overlay.Hints.Hush();

    /// <summary>Explains the controls until something has happened, or for some time.</summary>
    /// <param name="what">What the keys do.</param>
    /// <param name="isDone">Tells whether the player has understood.</param>
    /// <param name="seconds">For how long at most.</param>
    /// <param name="keys">The actions they belong to.</param>
    /// <returns>A task that ends then.</returns>
    public async Task Teach(string what, Func<bool> isDone, float seconds, params StringName[] keys)
    {
        Hint(what, keys);
        double end = World.Clock.Now + seconds;
        await World.Clock.Until(() => IsScene || World.Clock.Now >= end || isDone());

        if (Overlay.Hints.Explained == what)
        {
            Unhint();
        }
    }

    /// <summary>Offers the hero something to do, and waits until he does it.</summary>
    /// <param name="place">Where the offer is shown.</param>
    /// <param name="reach">How near he must be, over the ground.</param>
    /// <param name="what">What there is to do.</param>
    /// <returns>A task that ends then.</returns>
    public async Task Offer(Vector3 place, float reach, string what)
    {
        await World.Clock.Until(() =>
        {
            Vector3 way = Hero.WayTo(place);
            bool isNear = Hero.IsAlive && way.Length() < reach && MathF.Abs(place.Y - Hero.Middle.Y) < 2.5f && !IsScene;

            if (isNear)
            {
                Overlay.Hints.Offer(place, what);
            }
            else if (Overlay.Hints.Offered == what)
            {
                Overlay.Hints.Withdraw();
            }

            return isNear && Hero.HasActed;
        });
        Overlay.Hints.Withdraw();
        Kit.Sounds.Play(Noise.UiAccept);
    }

    /// <summary>Notes that a safe point has been reached: it is saved, and he is whole again.</summary>
    /// <param name="point">The safe point.</param>
    public void Save(StoryPoint point)
    {
        Hero.Health = Hero.MaxHealth;
        Saved?.Invoke(point);
    }

    /// <summary>Names the place the hero has come to.</summary>
    /// <param name="point">The safe point that is called like it.</param>
    public void Title(StoryPoint point)
        => Overlay.Notes.Title(Kit.Places[point]);

    /// <summary>Tells that the story is over for now, and waits until the player wants to go on anyway.</summary>
    /// <returns>A task that ends then.</returns>
    public async Task End()
    {
        isUp = false;
        isEnding = true;

        // However the scene was left, its last picture stays while the player decides.
        if (IsSkipping || isLeaving)
        {
            IsSkipping = false;
            isLeaving = false;
            Overlay.Bars.Settle();
            veil.Open(0.5f);
        }

        Ended?.Invoke();
        await World.Clock.Until(() => isUp);
        isEnding = false;
    }

    /// <summary>Goes on after the end.</summary>
    public void Rise()
        => isUp = true;

    private void Attend(Actor? who)
    {
        answered = who is null ? null : speaker == who ? answered : speaker;
        speaker = who;
    }

    // Everybody looks at whoever talks, and whoever talks at the one he was told to look at or at the one he answers. What is neither near nor a person is looked at all the same when the story says so.
    private Vector3? Watched(Actor who)
    {
        if (!who.IsAlive || !IsScene)
        {
            return null;
        }

        // What lies far away is only a way to stand.
        Actor? other = null;

        if (who.Gaze is { } gaze && who.WayTo(gaze).Length() < 12)
        {
            other = World.Friends.Concat(World.Foes).Where(each => each != who && each.IsAlive && each.GlobalPosition.DistanceTo(gaze) < 1.1f).MinBy(each => each.GlobalPosition.DistanceTo(gaze));

            if (other is null or Foe)
            {
                return other?.Figure.HeadPlace ?? gaze;
            }
        }

        other = who == speaker ? other ?? answered : speaker ?? other;
        return other is { IsAlive: true } && GodotObject.IsInstanceValid(other) && who.WayTo(other.GlobalPosition).Length() < 12 ? other.Figure.HeadPlace : null;
    }

    // Whoever is still on the way somewhere is there.
    private void Settle()
    {
        foreach ((Actor who, (Vector3 goal, float? yaw)) in sent.ToArray())
        {
            if (IsSkipping && GodotObject.IsInstanceValid(who) && (who.Errand is not null || who.IsFlying))
            {
                who.Put(Ground(goal), yaw ?? who.Yaw);
            }
        }

        sent.Clear();
    }

    private async Task Gossip(int number, Task before, (Actor Who, string Text)[] lines)
    {
        try
        {
            await before;

            foreach ((Actor who, string text) in lines)
            {
                if (chats != number || IsScene || !GodotObject.IsInstanceValid(who) || !who.IsAlive)
                {
                    return;
                }

                Bubble bubble = Overlay.Bubbles.Say(who, text.Trim('(', ')'), text.StartsWith('(') ? BubbleShape.Thought : BubbleShape.Remark);
                await World.Clock.Until(() => bubble.IsOver || chats != number);
                bubble.End();
                await World.Clock.Wait(0.25f);
            }
        }
        catch (OperationCanceledException)
        {
            // The world they talked in is gone.
        }
    }
}
