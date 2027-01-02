namespace Markwardt.MaximumMight;

/// <summary>Tests the story in the real temple.</summary>
/// <param name="testScene">The scene the tests run in.</param>
internal sealed class StoryTests(Node testScene) : TestClass(testScene)
{
    // In the air over the deepest part of it.
    private readonly Vector3 chasm = new(66, -6, -213);
    private Playhouse house = null!;
    private Veil veil = null!;
    private double pressing;

    /// <summary>Opens the house and hurries time.</summary>
    [SetupAll]
    public void SetupAll()
    {
        house = new Playhouse();
        veil = new Veil();
        TestScene.AddChild(veil);
        Engine.TimeScale = 3;
    }

    /// <summary>Leaves everything as it was found.</summary>
    [CleanupAll]
    public void CleanupAll()
    {
        Input.ActionRelease(house.Keys.Next);
        Engine.TimeScale = 1;
        veil.QueueFree();
    }

    /// <summary>The story goes on from every safe point: the hero stands on the ground, in the right body, with a camera on him.</summary>
    [Test]
    public async Task BeginsAtEverySafePoint()
    {
        ErrorWatch watch = new();
        OS.AddLogger(watch);

        foreach (StoryPoint point in Enum.GetValues<StoryPoint>())
        {
            Session session = new(house.Kit, new ScriptedPilot(), house.At(point), [], veil);
            TestScene.AddChild(session);
            await house.Until(TestScene, () => session.World.Clock.Now > 0.6, 20);
            Hero hero = session.World.Hero;
            session.Beat.ShouldNotBeNull().Point.ShouldBe(point);
            hero.IsAlive.ShouldBeTrue(point.ToString());
            hero.IsChampion.ShouldBe(point > StoryPoint.Relic, point.ToString());
            session.World.HasGround(hero.GlobalPosition, 0.6f).ShouldBeTrue(point.ToString());
            hero.Health.ShouldBe(100, point.ToString());
            session.Close();
            TestScene.RemoveChild(session);
            session.QueueFree();
        }

        OS.RemoveLogger(watch);
        watch.Found.ShouldBeEmpty();
    }

    /// <summary>The story opens at the campfire: the camera leaves the hero for the burning capital, which lies before him all the time, and comes back to him once the squad is there. Nothing jumps on the way.</summary>
    [Test]
    public async Task OpensAtTheFireAboveTheCapital()
    {
        ErrorWatch watch = new();
        OS.AddLogger(watch);
        Session session = new(house.Kit, new ScriptedPilot(), house.At(StoryPoint.Fall), [], veil);
        TestScene.AddChild(session);
        World world = session.World;
        (await house.Until(TestScene, () => world.Clock.Now > 0.6, 20)).ShouldBeTrue();
        Capital capital = world.FindChildren("*", nameof(Node3D), true, false).OfType<Capital>().Single();
        MultiMeshInstance3D[] things = [.. capital.FindChildren("*", nameof(MultiMeshInstance3D), true, false).OfType<MultiMeshInstance3D>()];
        things.Where(thing => thing.Name.ToString().StartsWith("House", StringComparison.Ordinal)).Sum(thing => thing.Multimesh.InstanceCount).ShouldBeGreaterThan(1000);
        things.Count(thing => thing.Name == "Blaze" && thing.IsVisibleInTree()).ShouldBe(1);
        Vector3 fire = session.Stage.Dressing.Camp.Hearth;
        world.Hero.Stance.ShouldBe("Sit");
        world.Hero.Ahead.Dot((capital.GlobalPosition - fire).Normalized()).ShouldBeLessThan(-0.9f);
        world.Hero.Ahead.Dot(((world.Camera.GlobalPosition - world.Hero.GlobalPosition) with { Y = 0 }).Normalized()).ShouldBeGreaterThan(0.9f);
        world.Camera.GlobalPosition.DistanceTo(fire).ShouldBeLessThan(12);
        world.Comrades.ShouldAllBe(comrade => !comrade.Visible);
        float farthest = 0;
        float longest = 0;
        Vector3 last = world.Camera.GlobalPosition;
        (await house.Until(TestScene, () =>
        {
            Vector3 place = world.Camera.GlobalPosition;
            farthest = MathF.Max(farthest, place.DistanceTo(fire));
            longest = MathF.Max(longest, place.DistanceTo(last));
            last = place;
            return farthest > 300 && place.DistanceTo(fire) < 6;
        }, 200)).ShouldBeTrue();
        longest.ShouldBeLessThan(60);
        world.Comrades.ShouldAllBe(comrade => comrade.Visible);
        session.Stage.IsScene.ShouldBeTrue();
        OS.RemoveLogger(watch);
        watch.Found.ShouldBeEmpty();
        session.Close();
        TestScene.RemoveChild(session);
        session.QueueFree();
    }

    /// <summary>Whoever falls into the chasm of the masons is back above it a moment later, a little hurt.</summary>
    [Test]
    public async Task ComesBackFromTheChasm()
    {
        Session session = new(house.Kit, new ScriptedPilot(), house.At(StoryPoint.Gallery), [], veil);
        TestScene.AddChild(session);
        Hero hero = session.World.Hero;
        await house.Until(TestScene, () => session.World.Clock.Now > 0.6 && !session.Stage.IsScene, 60);
        await house.Until(TestScene, () => hero.IsOnFloor(), 20);
        Vector3 start = hero.GlobalPosition;
        hero.Put(chasm, Compass.South);
        (await house.Until(TestScene, () => hero.Health < 100, 20)).ShouldBeTrue();
        await house.Until(TestScene, () => hero.IsOnFloor(), 20);
        hero.GlobalPosition.DistanceTo(start).ShouldBeLessThan(3);
        hero.Health.ShouldBeInRange(50, 99);
        session.Close();
        TestScene.RemoveChild(session);
        session.QueueFree();
    }

    /// <summary>A scene that begins while the hero falls into the depths gets him back on firm ground, but the player does not get him before it is over.</summary>
    [Test]
    public async Task KeepsWhoeverFallsIntoAScene()
    {
        Session session = new(house.Kit, new ScriptedPilot(), house.At(StoryPoint.Gallery), [], veil);
        TestScene.AddChild(session);
        Hero hero = session.World.Hero;
        veil.Open(0.1f);
        (await house.Until(TestScene, () => session.World.Clock.Now > 0.6 && hero.IsOnFloor() && veil.Openness >= 1, 60)).ShouldBeTrue();
        Vector3 start = hero.GlobalPosition;
        hero.Put(chasm, Compass.South);
        (await house.Until(TestScene, () => veil.IsClosing, 20)).ShouldBeTrue();
        session.Stage.Open("a scene");
        (await house.Until(TestScene, () => !veil.IsClosing && veil.Openness >= 1, 20)).ShouldBeTrue();
        hero.State.ShouldBe(HeroState.Acting);
        hero.GlobalPosition.DistanceTo(start).ShouldBeLessThan(3);
        session.Stage.Close();
        (await house.Until(TestScene, () => hero.State == HeroState.Free && hero.IsOnFloor(), 5)).ShouldBeTrue();
        session.Close();
        TestScene.RemoveChild(session);
        session.QueueFree();
    }

    /// <summary>However the game begins again in the tunnels of the masons, whoever walks back finds the chamber as he has left it.</summary>
    [Test]
    public async Task FindsTheChamberAsHeLeftIt()
    {
        foreach (StoryPoint point in new[] { StoryPoint.Masons, StoryPoint.Shaft, StoryPoint.Gallery, StoryPoint.Quarry, StoryPoint.Leap })
        {
            Session session = new(house.Kit, new ScriptedPilot(), house.At(point), [], veil);
            TestScene.AddChild(session);
            await house.Until(TestScene, () => session.World.Clock.Now > 0.1, 20);
            session.Stage.Dressing.Door.IsBroken.ShouldBeTrue(point.ToString());
            session.Stage.Dressing.Entrance.IsShut.ShouldBeTrue(point.ToString());
            session.Stage.Dressing.Relic.GlobalPosition.Y.ShouldBeLessThan(-34.5f, point.ToString());
            session.Close();
            TestScene.RemoveChild(session);
            session.QueueFree();
        }
    }

    /// <summary>A fight in the workshop may lead the bot behind the unfinished statue, from where no straight line leads on.</summary>
    [Test]
    public async Task GetsAroundTheStatue()
    {
        ScriptedPilot pilot = new();
        Walker walker = new();
        Session session = new(house.Kit, pilot, house.At(StoryPoint.Shaft), [], veil);
        TestScene.AddChild(session);
        World world = session.World;
        Hero hero = world.Hero;
        await house.Until(TestScene, () => world.Clock.Now > 0.6 && hero.IsOnFloor(), 20);
        hero.Put(new Vector3(74, -35, -315), Compass.North);

        // It has its next goal in mind while the fight leads it away.
        foreach (Vector3 place in new Vector3[] { new(70.4f, -35, -318), new(70.4f, -35, -326.6f), new(75, -35, -326.6f) })
        {
            (await house.Until(TestScene, () =>
            {
                walker.Watch(session.Stage);
                walker.Read(world);
                pilot.Held = new Intent { Move = hero.WayTo(place).Normalized() };
                return hero.WayTo(place).Length() < 0.4f;
            }, 20)).ShouldBeTrue($"{place}, {hero.GlobalPosition}");
        }

        (await house.Until(TestScene, () =>
        {
            pilot.Held = walker.Read(world);
            return hero.GlobalPosition.Z > -312;
        }, 60)).ShouldBeTrue($"{hero.GlobalPosition}, {walker.Aim}");
        session.Close();
        TestScene.RemoveChild(session);
        session.QueueFree();
    }

    /// <summary>Nobody walks on past the fight that the story waits for: the last soldier has to beat the one that was faster than the rocks, and there is only that one.</summary>
    [Test]
    public async Task StaysUntilTheDuelIsWon()
    {
        ScriptedPilot pilot = new();
        Session session = new(house.Kit, pilot, house.At(StoryPoint.Last), [], veil);
        TestScene.AddChild(session);
        World world = session.World;
        await house.Until(TestScene, () => world.Clock.Now > 0.6 && !session.Stage.IsScene, 60);
        world.Foes.Count.ShouldBe(1);
        world.Comrades.ShouldBeEmpty();
        world.Hero.Put(new Vector3(24, -34, -235), Compass.East);
        pilot.Held = new Intent { Move = Vector3.Right };
        double begin = world.Clock.Now;
        await house.Until(TestScene, () => world.Clock.Now > begin + 1.5, 20);
        world.Hero.GlobalPosition.X.ShouldBeLessThan(26.4f);
        world.Foes[0].Suffer(new Hit(null, 1000, Vector3.Right, 1));
        (await house.Until(TestScene, () => world.Hero.GlobalPosition.X > 29, 20)).ShouldBeTrue();
        session.Close();
        TestScene.RemoveChild(session);
        session.QueueFree();
    }

    /// <summary>Who talks in passing is heard out before the next begin, and only an alarm cuts in, after which nobody goes back to what was said before.</summary>
    [Test]
    public async Task HearsEverybodyOut()
    {
        Session session = new(house.Kit, new ScriptedPilot(), house.At(StoryPoint.HoldingTheLine), [], veil);
        TestScene.AddChild(session);
        Stage stage = session.Stage;
        (await house.Until(TestScene, () => stage.IsTalking, 20)).ShouldBeTrue();
        Comrade jory = stage[CastId.Jory];
        Comrade tam = stage[CastId.Tam];
        stage.Chat((jory, "First."), (jory, "Second."));
        Said().ShouldNotContain(jory);
        (await house.Until(TestScene, () => Said().Contains(jory), 30)).ShouldBeTrue();
        stage.IsTalking.ShouldBeTrue();
        stage.Alarm((tam, "Look out!"));
        Said().ShouldContain(tam);
        (await house.Until(TestScene, () => !stage.IsTalking, 30)).ShouldBeTrue();
        await stage.Listen();
        Said().ShouldNotContain(jory);
        session.Close();
        TestScene.RemoveChild(session);
        session.QueueFree();

        Actor[] Said()
            => [.. stage.Overlay.Bubbles.Bubbles.Where(bubble => !bubble.IsOver).Select(bubble => bubble.Who)];
    }

    /// <summary>The key that leaves a scene does nothing else: the hero does not jump with it afterwards.</summary>
    [Test]
    public async Task StandsStillAfterASceneIsLeft()
    {
        GameScreen game = new(house.Kit, veil, null, house.At(StoryPoint.Reborn));
        TestScene.AddChild(game);
        await house.Until(TestScene, () => game.Session.World.Clock.Now > 0.6, 20);
        game.Session.Stage.IsScene.ShouldBeTrue();
        InputEventKey space = new() { PhysicalKeycode = Key.Space, Keycode = Key.Space, Pressed = true };
        Input.ParseInputEvent(space);
        (await house.Until(TestScene, () => !game.Session.Stage.IsScene, 60)).ShouldBeTrue();
        Hero hero = game.Session.World.Hero;
        double begin = game.Session.World.Clock.Now;
        bool hasJumped = false;
        await house.Until(TestScene, () =>
        {
            hasJumped |= hero.State == HeroState.Air;
            return game.Session.World.Clock.Now > begin + 0.6;
        }, 20);
        Input.ParseInputEvent(new InputEventKey { PhysicalKeycode = Key.Space, Keycode = Key.Space });
        hasJumped.ShouldBeFalse();
        TestScene.RemoveChild(game);
        game.QueueFree();
    }

    /// <summary>On the way up to the temple the squad goes ahead, stops when the hero is left behind, calls to him, and goes on once he comes.</summary>
    [Test]
    public async Task WaitsForTheHero()
    {
        ScriptedPilot pilot = new();
        Session session = new(house.Kit, pilot, house.At(StoryPoint.Path), [], veil);
        TestScene.AddChild(session);
        Hero hero = session.World.Hero;
        Comrade fenn = session.Stage[CastId.Fenn];
        Vector3 start = fenn.GlobalPosition;
        double begin = session.World.Clock.Now;
        (await house.Until(TestScene, () => session.World.Clock.Now > begin + 9, 40)).ShouldBeTrue();
        Vector3 stopped = fenn.GlobalPosition;
        stopped.DistanceTo(start).ShouldBeGreaterThan(5);
        await house.Until(TestScene, () => session.World.Clock.Now > begin + 14, 40);
        fenn.GlobalPosition.DistanceTo(stopped).ShouldBeLessThan(0.3f);
        fenn.GlobalPosition.DistanceTo(hero.GlobalPosition).ShouldBeInRange(6, 16);
        hero.Put(fenn.GlobalPosition + new Vector3(-1.5f, 0.1f, 1), Compass.North);
        await house.Until(TestScene, () => session.World.Clock.Now > begin + 18, 40);
        fenn.GlobalPosition.DistanceTo(stopped).ShouldBeGreaterThan(3);
        session.Close();
        TestScene.RemoveChild(session);
        session.QueueFree();
    }

    /// <summary>In the temple the knight still goes ahead, all the way down to the balcony. The squad jogs like the hero, and nobody falls behind.</summary>
    [Test]
    [Timeout(600000)]
    public async Task IsLedThroughTheTemple()
    {
        Walker walker = new();
        GameScreen game = new(house.Kit, veil, null, house.At(StoryPoint.Doors), walker);
        TestScene.AddChild(game);
        Stage stage = game.Session.Stage;
        Hero hero = game.Session.World.Hero;
        Comrade fenn = stage[CastId.Fenn];
        CastId[] squad = [CastId.Fenn, CastId.Wat, CastId.Hob, CastId.Jory, CastId.Tam];
        List<float> leads = [];
        List<float> paces = [];
        Dictionary<CastId, float> farthest = squad.ToDictionary(who => who, _ => 0f);
        bool isMet = await house.Until(TestScene, () =>
        {
            walker.Watch(stage);
            walker.Point = game.Session.Beat?.Point;

            // Down the long hall of the carvings, where all of them have found their stride.
            if (!stage.IsScene && hero.GlobalPosition.Z is < -30 and > -76 && hero.GlobalPosition.Y > -7)
            {
                leads.Add(hero.GlobalPosition.Z - fenn.GlobalPosition.Z);
                paces.Add(fenn.Pace);
            }

            foreach (CastId who in squad.Where(_ => !stage.IsScene && hero.GlobalPosition.Z < -13))
            {
                farthest[who] = MathF.Max(farthest[who], stage[who].GlobalPosition.DistanceTo(hero.GlobalPosition));
            }

            return stage.IsScene && game.Session.Beat?.Point == StoryPoint.FirstBlood;
        }, 200);
        isMet.ShouldBeTrue($"{hero.GlobalPosition}, {fenn.GlobalPosition}, {walker.Aim}");
        leads.Min().ShouldBeGreaterThan(0.5f);
        paces.Average().ShouldBe(hero.JogSpeed, 0.8f);
        farthest.Values.Max().ShouldBeLessThan(17, string.Join(", ", farthest));
        TestScene.RemoveChild(game);
        game.QueueFree();
    }

    /// <summary>There is one fight on the way down the great stair, against two, and the squad fights it. At the foot of the stair the gate falls with everybody beyond it but the knight, who lies dead before it when the story goes on.</summary>
    [Test]
    [Timeout(600000)]
    public async Task ShutsTheKnightInWithTheHeadsman()
    {
        Walker walker = new();
        GameScreen game = new(house.Kit, veil, null, house.At(StoryPoint.FirstBlood), walker);
        TestScene.AddChild(game);
        Stage stage = game.Session.Stage;
        World world = game.Session.World;
        Portcullis gate = stage.Dressing.StairGate;
        HashSet<Foe> met = [];
        (await house.Until(TestScene, () =>
        {
            walker.Watch(stage);
            walker.Point = game.Session.Beat?.Point;
            met.UnionWith(world.Foes);
            return gate.IsShut && !stage.IsScene;
        }, 300)).ShouldBeTrue($"{world.Hero.GlobalPosition}, {walker.Aim}");

        met.Count(foe => foe.Kind.Who == CastId.Rusher).ShouldBe(2);
        float line = gate.GlobalPosition.Z;
        world.Hero.GlobalPosition.Z.ShouldBeLessThan(line);

        foreach (CastId who in new[] { CastId.Wat, CastId.Hob, CastId.Jory, CastId.Tam })
        {
            stage[who].GlobalPosition.Z.ShouldBeLessThan(line, who.ToString());
        }

        world.Foes.Single(foe => foe.Kind.Who == CastId.Headsman).GlobalPosition.Z.ShouldBeGreaterThan(line);
        stage[CastId.Fenn].IsAlive.ShouldBeFalse();
        stage[CastId.Fenn].GlobalPosition.Z.ShouldBeGreaterThan(line);
        TestScene.RemoveChild(game);
        game.QueueFree();
    }

    /// <summary>The whole story can be played from its beginning to the end, with every scene left at once, and nothing goes wrong on the way.</summary>
    [Test]
    [Timeout(900000)]
    public async Task CanBePlayedToItsEnd()
    {
        ErrorWatch watch = new();
        OS.AddLogger(watch);
        Walker walker = new();
        GameScreen game = new(house.Kit, veil, null, house.At(StoryPoint.Fall), walker);
        TestScene.AddChild(game);
        Engine.TimeScale = 14;
        int falls = 0;
        bool isOver = await house.Until(TestScene, () =>
        {
            walker.Watch(game.Session.Stage);
            walker.Point = game.Session.Beat?.Point;
            LeaveScenes(game.Session.Stage);

            if (game.Menu is DeathPanel && !veil.IsClosing)
            {
                falls++;
                game.Restart();
            }

            return game.Menu is EndPanel;
        }, 2400);
        Input.ActionRelease(house.Keys.Next);
        Engine.TimeScale = 3;
        OS.RemoveLogger(watch);
        isOver.ShouldBeTrue($"{game.Session.Beat?.Point}, {game.Session.World.Hero.GlobalPosition}, {walker.Aim}, {falls} falls");
        game.Campaign.Point.ShouldBe(StoryPoint.Camp);
        watch.Found.ShouldBeEmpty();
        TestScene.RemoveChild(game);
        game.QueueFree();
    }

    /// <summary>Whoever is put somewhere within a scene keeps looking the way they were put, whatever they looked at before, and whoever is gathered is where they were sent.</summary>
    [Test]
    public async Task ForgetsWhatWasLookedAt()
    {
        Session session = new(house.Kit, new ScriptedPilot(), house.At(StoryPoint.Dawn), [], veil);
        TestScene.AddChild(session);
        Stage stage = session.Stage;
        Hero hero = stage.Hero;
        (await house.Until(TestScene, () => stage.IsScene && session.World.Clock.Now > 0.6, 20)).ShouldBeTrue();
        stage.Look(new Vector3(0, 0, -20), hero);
        stage.Put(hero, hero.GlobalPosition, Compass.South);
        double begin = session.World.Clock.Now;
        (await house.Until(TestScene, () => session.World.Clock.Now > begin + 0.5, 20)).ShouldBeTrue();
        stage.IsScene.ShouldBeTrue();
        hero.Yaw.ShouldBe(Compass.South, 0.05f);
        Vector3 goal = hero.GlobalPosition + new Vector3(3, 0, 6);
        stage.Send(hero, goal, 1, Compass.East);
        stage.Gather(hero);
        hero.Errand.ShouldBeNull();
        hero.GlobalPosition.DistanceTo(goal).ShouldBeLessThan(0.3f);
        hero.Yaw.ShouldBe(Compass.East, 0.05f);
        session.Close();
        TestScene.RemoveChild(session);
        session.QueueFree();
    }

    /// <summary>Nobody appears where the player can see it happen: played to the end with every scene watched, each minion is brought in where the picture does not show them. Nor does anybody slide through a scene in the pose of something they did before they were sent.</summary>
    [Test]
    [Timeout(900000)]
    public async Task BringsNobodyInWithinSight()
    {
        // A wide screen sees the most to the sides.
        Window window = TestScene.GetTree().Root;
        Vector2I size = window.Size;
        window.Size = new Vector2I(2100, 900);
        Walker walker = new();
        GameScreen game = new(house.Kit, veil, null, house.At(StoryPoint.Fall), walker);
        TestScene.AddChild(game);
        // Any faster, he fights too badly to get through on a slow machine.
        Engine.TimeScale = 6;
        int falls = 0;
        HashSet<World> worlds = [];
        Dictionary<Node, Transform3D> views = [];
        HashSet<Foe> known = [];
        List<string> watched = [];
        Dictionary<Actor, double> sliding = [];
        HashSet<string> slid = [];
        bool isOver = await house.Until(TestScene, () =>
        {
            walker.Watch(game.Session.Stage);
            walker.Point = game.Session.Beat?.Point;

            if (game.Menu is DeathPanel && !veil.IsClosing)
            {
                falls++;
                game.Restart();
            }

            World world = game.Session.World;

            if (worlds.Add(world))
            {
                world.ChildEnteredTree += child => views[child] = world.Camera.GlobalTransform;
            }

            foreach (Foe foe in world.Foes.Where(known.Add))
            {
                // One frame is long at this speed, so the picture may have turned to them since. Only who is in it both before and after has popped up in it.
                Transform3D view = world.Camera.GlobalTransform;
                bool isWatched = veil.Openness > 0 && world.IsShown(foe.Middle);
                world.Camera.GlobalTransform = views.GetValueOrDefault(foe, view);
                isWatched = isWatched && world.IsShown(foe.Middle);
                world.Camera.GlobalTransform = view;

                if (isWatched)
                {
                    watched.Add($"{game.Session.Beat?.Point}: {foe.Kind.Who} at {foe.GlobalPosition}");
                }
            }

            foreach (Actor actor in new Actor[] { world.Hero }.Concat(world.Comrades).Concat(world.Foes))
            {
                if (!game.Session.Stage.IsScene || !actor.IsAlive || actor.Errand is null || actor.IsFlying || actor.Pace < 0.5f || actor.Figure.Motion.Act is null)
                {
                    sliding.Remove(actor);
                }
                else if (world.Clock.Now > sliding.GetValueOrDefault(actor, world.Clock.Now) + 0.25)
                {
                    slid.Add($"{game.Session.Beat?.Point}: {actor.Member.Name} in {actor.Figure.Motion.Act}");
                }
                else
                {
                    sliding.TryAdd(actor, world.Clock.Now);
                }
            }

            return game.Menu is EndPanel;
        }, 2400);
        Engine.TimeScale = 3;
        window.Size = size;
        isOver.ShouldBeTrue($"{game.Session.Beat?.Point}, {game.Session.World.Hero.GlobalPosition}, {walker.Aim}, {falls} falls");
        known.Count.ShouldBeGreaterThan(60);
        watched.ShouldBeEmpty();
        slid.ShouldBeEmpty();
        TestScene.RemoveChild(game);
        game.QueueFree();
    }

    /// <summary>Whoever keeps watching the place where minions are to come from is shown something else, and they come then.</summary>
    [Test]
    public async Task LooksAwayForWhoeverKeepsWatching()
    {
        Session session = new(house.Kit, new ScriptedPilot(), house.At(StoryPoint.Alone), [], veil);
        TestScene.AddChild(session);
        veil.Open(0.1f);
        World world = session.World;
        (await house.Until(TestScene, () => veil.Openness >= 1 && world.Clock.Now > 0.6 && !session.Stage.IsScene, 60)).ShouldBeTrue();

        // Right before the door they are to come out of, he looks into it.
        world.Hero.Put(new Vector3(6, -34, -235), Compass.East);
        world.Camera.Settle(Compass.East);

        // The story may look before the camera has followed him.
        world.Camera.LookAtFromPosition(new Vector3(3, -32, -235), new Vector3(12, -33, -235));
        double begin = world.Clock.Now;
        (await house.Until(TestScene, () => world.Foes.Count > 0, 60)).ShouldBeTrue();
        (world.Clock.Now - begin).ShouldBeGreaterThan(4);
        session.Stage.IsScene.ShouldBeTrue();
        world.Foes.Count.ShouldBe(2);
        world.Foes.ShouldAllBe(foe => !world.IsWatched(foe.GlobalPosition));
        (await house.Until(TestScene, () => !session.Stage.IsScene, 60)).ShouldBeTrue();
        session.Close();
        TestScene.RemoveChild(session);
        session.QueueFree();
    }

    /// <summary>A scene that is left just while it goes dark by itself goes on all the same, and whoever waited for the black sheet first is told too.</summary>
    [Test]
    public async Task LeavesASceneWhileItDarkens()
    {
        Session session = new(house.Kit, new ScriptedPilot(), house.At(StoryPoint.Gallery), [], veil);
        TestScene.AddChild(session);
        await house.Until(TestScene, () => session.World.Clock.Now > 0.3, 20);
        session.Stage.Open("a scene");
        Task dark = session.Stage.Darken(0.5f);
        session.Stage.Leave();
        (await house.Until(TestScene, () => dark.IsCompletedSuccessfully, 5)).ShouldBeTrue();
        session.Stage.IsSkipping.ShouldBeTrue();
        session.Stage.Close();
        (await house.Until(TestScene, () => veil.Openness >= 1, 5)).ShouldBeTrue();
        session.Close();
        TestScene.RemoveChild(session);
        session.QueueFree();
    }

    /// <summary>Whoever leaves a scene at the moment in which it ends does not leave the next one instead, and what somebody feels stays with them although nobody has heard them say it.</summary>
    [Test]
    public async Task LeavesOnlyTheSceneItIs()
    {
        Session session = new(house.Kit, new ScriptedPilot(), house.At(StoryPoint.Gallery), [], veil);
        TestScene.AddChild(session);
        Stage stage = session.Stage;
        veil.Open(0.1f);
        (await house.Until(TestScene, () => session.World.Clock.Now > 0.5 && !stage.IsScene && veil.Openness >= 1, 20)).ShouldBeTrue();
        stage.Open("one scene");
        stage.Leave();
        stage.Close();
        stage.Open("another scene");
        await house.Until(TestScene, () => false, 0.6f);
        stage.IsSkipping.ShouldBeFalse();
        veil.Openness.ShouldBe(1);
        stage.Leave();
        (await house.Until(TestScene, () => stage.IsSkipping, 5)).ShouldBeTrue();
        await stage.Say(stage.Hero, "I am furious.", Mood.Grim);
        stage.Hero.Figure.Face.Mood.ShouldBe(Mood.Grim);
        stage.Close();
        session.Close();
        TestScene.RemoveChild(session);
        session.QueueFree();
    }

    /// <summary>Whoever listens looks at whoever talks, a shout leaves the face with its last word, no scene is still on a face after it, and the dead close their eyes.</summary>
    [Test]
    public async Task ShowsOnFacesWhatIsSaid()
    {
        Session session = new(house.Kit, new ScriptedPilot(), house.At(StoryPoint.Path), [], veil);
        TestScene.AddChild(session);
        Stage stage = session.Stage;
        (await house.Until(TestScene, () => session.World.Clock.Now > 0.5, 20)).ShouldBeTrue();
        Comrade wat = stage[CastId.Wat];
        Comrade tam = stage[CastId.Tam];
        stage.Open("faces");
        stage.Feel(Mood.Sad, wat, tam);
        Task first = stage.Say(tam, "Over here.");
        (await house.Until(TestScene, () => first.IsCompleted, 20)).ShouldBeTrue();
        Task shout = stage.Shout(wat, "Everybody look at me now!");
        wat.Figure.Face.Mood.ShouldBe(Mood.Roaring);
        (await house.Until(TestScene, () => wat.Figure.Face.IsTalking, 5)).ShouldBeTrue();
        tam.Figure.Watched.ShouldNotBeNull().DistanceTo(wat.Figure.HeadPlace).ShouldBeLessThan(0.3f);
        wat.Figure.Watched.ShouldNotBeNull().DistanceTo(tam.Figure.HeadPlace).ShouldBeLessThan(0.3f);
        (await house.Until(TestScene, () => wat.Figure.Face.Mood != Mood.Roaring, 10)).ShouldBeTrue();
        shout.IsCompleted.ShouldBeFalse();
        wat.Figure.Face.Mood.ShouldBe(Mood.Sad);
        (await house.Until(TestScene, () => shout.IsCompleted, 10)).ShouldBeTrue();
        stage.Close();
        (await house.Until(TestScene, () => wat.Figure.Face.Mood == Mood.Calm && wat.Figure.Watched is null, 5)).ShouldBeTrue();
        tam.Die();
        (await house.Until(TestScene, () => tam.Figure.Face.Mood == Mood.Asleep, 10)).ShouldBeTrue();
        session.Close();
        TestScene.RemoveChild(session);
        session.QueueFree();
    }

    /// <summary>While the player plays, whoever talks and whoever is meant look at each other and the hero at whoever talks before him, on the run only for a moment. Nobody looks over his shoulder.</summary>
    [Test]
    public async Task LooksAtWhoeverTalksInPassing()
    {
        ScriptedPilot pilot = new();
        Session session = new(house.Kit, pilot, house.At(StoryPoint.Alone), [], veil);
        TestScene.AddChild(session);
        Stage stage = session.Stage;
        Hero hero = stage.Hero;
        (await house.Until(TestScene, () => session.World.Clock.Now > 0.5 && !stage.IsScene, 20)).ShouldBeTrue();
        Comrade tam = stage[CastId.Tam];
        Comrade jory = stage[CastId.Jory];
        session.World.Comrades.ToList().ForEach(comrade => comrade.IsActing = true);
        Vector3 place = hero.GlobalPosition;
        hero.Put(place, Compass.North);
        tam.Put(place + new Vector3(-1.5f, 0, -3), Compass.East);
        jory.Put(place + new Vector3(1.5f, 0, -3), Compass.West);
        stage.Alarm((tam, "Are you there, and can you hear me?"), (jory, "I can hear you, and so can all of them."));
        (await house.Until(TestScene, () => IsWatching(tam, jory) && IsWatching(jory, tam) && IsWatching(hero, tam), 3)).ShouldBeTrue();
        (await house.Until(TestScene, () => IsWatching(hero, jory), 10)).ShouldBeTrue();
        (await house.Until(TestScene, () => !stage.IsTalking && tam.Figure.Watched is null && jory.Figure.Watched is null, 10)).ShouldBeTrue();

        // He hears who calls behind him, and does not turn his head around for it.
        hero.Put(place, Compass.South);
        stage.Call(tam, "Come on, over here with you!");
        tam.Figure.Face.IsShouting.ShouldBeFalse();
        (await house.Until(TestScene, () => tam.Figure.Face.IsShouting, 2)).ShouldBeTrue();
        tam.Figure.Face.Mood.ShouldNotBe(Mood.Roaring);
        hero.Figure.Watched.ShouldBeNull();
        (await house.Until(TestScene, () => !tam.Figure.Face.IsShouting, 5)).ShouldBeTrue();

        // Whoever runs looks where he goes again long before the other has finished.
        hero.Put(place, Compass.North);
        tam.Put(place + new Vector3(-1, 0, -14), Compass.South);
        pilot.Held = new Intent { Move = Vector3.Forward };
        await house.Until(TestScene, () => hero.Drive.Length() > 3, 2);
        stage.Call(tam, "Come on, over here with you, and mind the step!");
        (await house.Until(TestScene, () => IsWatching(hero, tam), 1)).ShouldBeTrue();
        double begin = session.World.Clock.Now;
        (await house.Until(TestScene, () => hero.Figure.Watched is null, 5)).ShouldBeTrue();
        (session.World.Clock.Now - begin).ShouldBeLessThan(1.6);
        session.Close();
        TestScene.RemoveChild(session);
        session.QueueFree();
    }

    /// <summary>Minions in a scene keep their eyes on whom they go for. Those who only stand there have seen nobody yet.</summary>
    [Test]
    public async Task WatchesThePreyInAScene()
    {
        Session session = new(house.Kit, new ScriptedPilot(), house.At(StoryPoint.Gallery), [], veil);
        TestScene.AddChild(session);
        Stage stage = session.Stage;
        Hero hero = stage.Hero;
        (await house.Until(TestScene, () => session.World.Clock.Now > 0.5 && !stage.IsScene, 20)).ShouldBeTrue();
        stage.Open("prey");
        Vector3 place = hero.GlobalPosition + (hero.Ahead * 6);
        Foe[] foes = stage.Bring((CastId.Rusher, place + new Vector3(1, 0, 0), hero.Yaw + MathF.PI), (CastId.Rusher, place - new Vector3(1, 0, 0), hero.Yaw + MathF.PI));
        stage.Look(hero.GlobalPosition, foes[0]);
        (await house.Until(TestScene, () => IsWatching(foes[0], hero), 2)).ShouldBeTrue();
        foes[1].Figure.Watched.ShouldBeNull();
        stage.Close();
        session.Close();
        TestScene.RemoveChild(session);
        session.QueueFree();
    }

    /// <summary>Whoever is left standing looks at somebody or something now and then, and no longer as soon as he goes on.</summary>
    [Test]
    public async Task LooksAroundWhileHeWaits()
    {
        ScriptedPilot pilot = new();
        Session session = new(house.Kit, pilot, house.At(StoryPoint.Gallery), [], veil);
        TestScene.AddChild(session);
        Stage stage = session.Stage;
        Hero hero = stage.Hero;
        (await house.Until(TestScene, () => session.World.Clock.Now > 0.5 && !stage.IsScene, 20)).ShouldBeTrue();
        hero.Put(stage.Ground(stage.Dressing.Relic.GlobalPosition + new Vector3(0, 0, 9)), Compass.North);
        double begin = session.World.Clock.Now;
        (await house.Until(TestScene, () => hero.Figure.Watched is not null, 12)).ShouldBeTrue();
        (session.World.Clock.Now - begin).ShouldBeGreaterThan(3);
        pilot.Held = new Intent { Move = Vector3.Back };
        (await house.Until(TestScene, () => hero.Figure.Watched is null, 0.3f)).ShouldBeTrue();
        session.Close();
        TestScene.RemoveChild(session);
        session.QueueFree();
    }

    /// <summary>Whoever leaves the change in the middle of its light finds the vault as bright as ever, and the music of the battle begins at its beginning.</summary>
    [Test]
    public async Task LeavesTheLightBehind()
    {
        Session session = new(house.Kit, new ScriptedPilot(), house.At(StoryPoint.Relic), [], veil);
        TestScene.AddChild(session);
        World world = session.World;
        (await house.Until(TestScene, () => LeaveScenes(session.Stage) && world.Clock.Now > 1 && !session.Stage.IsScene, 20)).ShouldBeTrue();
        world.Hero.Put(new Vector3(34, -36, -282), Compass.North);
        world.Hero.Health = 10;
        (await house.Until(TestScene, () => session.Stage.IsScene, 30)).ShouldBeTrue();
        house.Sounds.Asked.Clear();
        (await house.Until(TestScene, () => world.Sky.Glare > 3, 60)).ShouldBeTrue();
        (await house.Until(TestScene, () => world.Sky.Glare < 2.8f, 10)).ShouldBeTrue();
        session.Stage.Leave();
        (await house.Until(TestScene, () => session.Beat!.Point == StoryPoint.Reborn, 20)).ShouldBeTrue();
        world.Sky.Glare.ShouldBe(1);
        house.Sounds.Asked.ShouldBe([Tune.Transformation, null, Tune.Champion]);
        session.Close();
        TestScene.RemoveChild(session);
        session.QueueFree();
    }

    /// <summary>The scene at the camp can be skipped, the five stones stand all the same, and resting ends the story.</summary>
    [Test]
    public async Task EndsAtTheCampfire()
    {
        ScriptedPilot pilot = new();
        Session session = new(house.Kit, pilot, house.At(StoryPoint.Camp), [], veil);
        bool isOver = false;
        session.Stage.Ended += () => isOver = true;
        TestScene.AddChild(session);

        // A button that was held before the scene began does not end it.
        Input.ActionPress(house.Keys.Next);
        await house.Until(TestScene, () => session.World.Clock.Now > 2, 20);
        session.Stage.IsScene.ShouldBeTrue();
        session.Stage.IsSkipping.ShouldBeFalse();
        veil.IsClosing.ShouldBeFalse();
        (await house.Until(TestScene, () => LeaveScenes(session.Stage) && session.World.Clock.Now > 1 && !session.Stage.IsScene, 60)).ShouldBeTrue();
        session.World.Hero.Figure.Position.ShouldBe(Vector3.Zero);
        session.Stage.Dressing.Camp.Named
            .ShouldBe([CastId.Fenn, CastId.Hob, CastId.Wat, CastId.Jory, CastId.Tam], true);
        session.World.Hero.Put(session.Stage.Dressing.Camp.Hearth + new Vector3(0, 0, 2.4f), Compass.North);
        pilot.Held = new Intent { Act = true };
        (await house.Until(TestScene, () => LeaveScenes(session.Stage) && isOver, 60)).ShouldBeTrue();

        // The question whether to go on is not asked behind the black sheet.
        (await house.Until(TestScene, () => LeaveScenes(session.Stage) && !veil.IsClosing && veil.Openness >= 1, 5)).ShouldBeTrue();
        await house.Until(TestScene, () => !LeaveScenes(session.Stage) || veil.IsClosing, 3);
        veil.IsClosing.ShouldBeFalse();
        session.Stage.Rise();
        pilot.Held = new Intent();
        (await house.Until(TestScene, () => !session.Stage.IsScene, 5)).ShouldBeTrue();
        Input.ActionRelease(house.Keys.Next);
        session.Close();
        TestScene.RemoveChild(session);
        session.QueueFree();
    }

    // Holds the button to leave a scene, and lets go now and then, since a new scene wants a new press.
    private bool LeaveScenes(Stage stage)
    {
        pressing = stage.IsScene && !stage.IsSkipping ? (pressing + Math.Min(TestScene.GetProcessDeltaTime(), 0.1)) % 1.7 : 0;

        if (pressing > 0.25)
        {
            Input.ActionPress(house.Keys.Next);
        }
        else
        {
            Input.ActionRelease(house.Keys.Next);
        }

        return true;
    }

    private bool IsWatching(Actor who, Actor whom)
        => who.Figure.Watched is { } place && place.DistanceTo(whom.Figure.HeadPlace) < 0.3f;
}
