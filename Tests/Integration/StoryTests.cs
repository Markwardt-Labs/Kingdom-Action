namespace Markwardt.MaximumMight;

/// <summary>Tests the story in the real temple.</summary>
/// <param name="testScene">The scene the tests run in.</param>
internal sealed class StoryTests(Node testScene) : TestClass(testScene)
{
    private Playhouse house = null!;
    private Veil veil = null!;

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

    /// <summary>The story opens on the capital itself, first in peace and then under siege, each in its own air, and nothing of it is left once the squad is seen.</summary>
    [Test]
    public async Task OpensOnTheCapital()
    {
        ErrorWatch watch = new();
        OS.AddLogger(watch);
        Session session = new(house.Kit, new ScriptedPilot(), house.At(StoryPoint.Fall), [], veil);
        TestScene.AddChild(session);
        World world = session.World;
        (await house.Until(TestScene, () => world.Clock.Now > 0.6, 20)).ShouldBeTrue();
        Capital capital = world.GetChildren().OfType<Capital>().Single();
        MultiMeshInstance3D[] things = [.. capital.FindChildren("*", nameof(MultiMeshInstance3D), true, false).OfType<MultiMeshInstance3D>()];
        capital.IsBesieged.ShouldBeFalse();
        world.Sky.Air.ShouldBe(world.Airs.Peace);
        world.Camera.GlobalPosition.DistanceTo(Capital.Site).ShouldBeLessThan(1000);
        things.Where(thing => thing.Name.ToString().StartsWith("House", StringComparison.Ordinal)).Sum(thing => thing.Multimesh.InstanceCount).ShouldBeGreaterThan(1000);
        things.Count(thing => thing.Name == "Sheep" && thing.IsVisibleInTree()).ShouldBe(1);
        things.Any(thing => thing.Name == "Blaze" && thing.IsVisibleInTree()).ShouldBeFalse();
        (await house.Until(TestScene, () => capital.IsBesieged, 60)).ShouldBeTrue();
        world.Sky.Air.ShouldBe(world.Airs.Siege);
        things.Any(thing => thing.Name == "Sheep" && thing.IsVisibleInTree()).ShouldBeFalse();
        things.Count(thing => thing.Name == "Blaze" && thing.IsVisibleInTree()).ShouldBe(1);
        session.Stage.Leave();
        (await house.Until(TestScene, () => !GodotObject.IsInstanceValid(capital), 20)).ShouldBeTrue();
        world.Elsewhere.ShouldBeNull();
        world.Sky.Air.ShouldBe(world.Airs.Storm);
        session.Stage.IsScene.ShouldBeTrue();
        OS.RemoveLogger(watch);
        watch.Found.ShouldBeEmpty();
        session.Close();
        TestScene.RemoveChild(session);
        session.QueueFree();
    }

    /// <summary>Whoever falls into a pit is back above it a moment later, a little hurt, even though the pit has a floor to stand on.</summary>
    [Test]
    public async Task ComesBackFromThePits()
    {
        Session session = new(house.Kit, new ScriptedPilot(), house.At(StoryPoint.Carvings), [], veil);
        TestScene.AddChild(session);
        Hero hero = session.World.Hero;
        await house.Until(TestScene, () => session.World.Clock.Now > 0.6 && !session.Stage.IsScene, 60);
        hero.Put(new Vector3(1.8f, -5.4f, -44), Compass.South);
        (await house.Until(TestScene, () => hero.Health < 100, 20)).ShouldBeTrue();
        await house.Until(TestScene, () => hero.IsOnFloor(), 20);
        hero.GlobalPosition.Y.ShouldBe(-6, 0.5f);
        hero.Health.ShouldBeInRange(50, 99);
        session.World.IsSafe(new Vector3(1.8f, -11, -44)).ShouldBeFalse();
        session.Close();
        TestScene.RemoveChild(session);
        session.QueueFree();
    }

    /// <summary>Nobody climbs on past a fight that the story waits for, not even with a jump.</summary>
    [Test]
    public async Task StaysUntilTheFightIsWon()
    {
        (StoryPoint Point, Vector3 At, Vector3 From, Vector3 Way)[] ways =
        [
            (StoryPoint.Stair, new(12.7f, -18, -101.5f), new(4.6f, -18, -101.8f), new(-1, 0, 0.7f)),
            (StoryPoint.Causeway, new(0, -30, -157), new(7.4f, -30, -143.8f), new(1, 0, 1))
        ];

        foreach ((StoryPoint point, Vector3 at, Vector3 from, Vector3 way) in ways)
        {
            ScriptedPilot pilot = new();
            Session session = new(house.Kit, pilot, house.At(point), [], veil);
            TestScene.AddChild(session);
            Hero hero = session.World.Hero;
            await house.Until(TestScene, () => session.World.Clock.Now > 0.6 && !session.Stage.IsScene, 60);
            hero.Put(at, Compass.South);
            double begin = session.World.Clock.Now;
            await house.Until(TestScene, () => session.World.Clock.Now > begin + 0.5, 20);
            hero.Put(from, Compass.South);
            pilot.Held = new Intent { Move = way.Normalized(), Jump = true, IsJumpHeld = true };
            float far = 0;
            await house.Until(TestScene, () =>
            {
                far = MathF.Max(far, hero.WayTo(from).Length());
                return session.World.Clock.Now > begin + 2;
            }, 20);
            far.ShouldBeInRange(0.5f, 3, point.ToString());
            session.Beat.ShouldNotBeNull().Point.ShouldBe(point);
            session.Close();
            TestScene.RemoveChild(session);
            session.QueueFree();
        }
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

    /// <summary>The gate falls with the whole squad beyond it and only the knight on the side of their headsman, and the two fight on without coming to harm.</summary>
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
        (await house.Until(TestScene, () =>
        {
            walker.Watch(stage);
            walker.Point = game.Session.Beat?.Point;
            return gate.IsShut && !stage.IsScene;
        }, 200)).ShouldBeTrue($"{world.Hero.GlobalPosition}, {walker.Aim}");

        float line = gate.GlobalPosition.Z;
        world.Hero.GlobalPosition.Z.ShouldBeGreaterThan(line);

        foreach (CastId who in new[] { CastId.Wat, CastId.Hob, CastId.Jory, CastId.Tam })
        {
            stage[who].GlobalPosition.Z.ShouldBeGreaterThan(line, who.ToString());
        }

        Foe headsman = world.Foes.Single(foe => foe.Kind.Who == CastId.Headsman);
        float health = headsman.Health;
        Vector3 watching = world.Hero.GlobalPosition;
        (await house.Until(TestScene, () =>
        {
            world.Hero.Put(watching, Compass.North);
            return world.FindChildren("*", nameof(Node3D), true, false).OfType<Duel>().Any(duel => duel.Blows >= 6);
        }, 60)).ShouldBeTrue();
        headsman.Health.ShouldBe(health);
        headsman.GlobalPosition.Z.ShouldBeLessThan(line);
        stage[CastId.Fenn].GlobalPosition.Z.ShouldBeLessThan(line);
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
        Input.ActionPress(house.Keys.Next);
        int falls = 0;
        bool isOver = await house.Until(TestScene, () =>
        {
            walker.Watch(game.Session.Stage);
            walker.Point = game.Session.Beat?.Point;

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

    /// <summary>Nobody appears where the player can see it happen: played to the end with every scene watched, each minion is brought in where the picture does not show them.</summary>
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

            return game.Menu is EndPanel;
        }, 2400);
        Engine.TimeScale = 3;
        window.Size = size;
        isOver.ShouldBeTrue($"{game.Session.Beat?.Point}, {game.Session.World.Hero.GlobalPosition}, {walker.Aim}, {falls} falls");
        known.Count.ShouldBeGreaterThan(60);
        watched.ShouldBeEmpty();
        TestScene.RemoveChild(game);
        game.QueueFree();
    }

    /// <summary>Whoever keeps watching the place where more minions are to come from is shown something else, and they come then.</summary>
    [Test]
    public async Task LooksAwayForWhoeverKeepsWatching()
    {
        Session session = new(house.Kit, new ScriptedPilot(), house.At(StoryPoint.Last), [], veil);
        TestScene.AddChild(session);
        veil.Open(0.1f);
        World world = session.World;
        (await house.Until(TestScene, () => veil.Openness >= 1 && world.Clock.Now > 0.6 && !session.Stage.IsScene, 60)).ShouldBeTrue();

        // Just short of where they are to come, he looks back the way he came.
        world.Hero.Put(new Vector3(31, -34, -235), Compass.West);
        world.Camera.Settle(Compass.West);
        double turned = world.Clock.Now;
        await house.Until(TestScene, () => world.Clock.Now > turned + 0.5, 20);
        session.Stage.IsWatched(new Vector3(20, -34, -234.4f)).ShouldBeTrue();
        world.Hero.Put(new Vector3(33, -34, -235), Compass.West);
        double begin = world.Clock.Now;
        (await house.Until(TestScene, () => world.Foes.Count > 0, 60)).ShouldBeTrue();
        (world.Clock.Now - begin).ShouldBeGreaterThan(4);
        session.Stage.IsScene.ShouldBeTrue();
        world.Foes.ShouldAllBe(foe => !world.IsWatched(foe.GlobalPosition));
        (await house.Until(TestScene, () => !session.Stage.IsScene, 60)).ShouldBeTrue();
        session.Close();
        TestScene.RemoveChild(session);
        session.QueueFree();
    }

    /// <summary>The scene at the camp can be skipped, the five swords stand all the same, and resting ends the story.</summary>
    [Test]
    public async Task EndsAtTheCampfire()
    {
        ScriptedPilot pilot = new();
        Session session = new(house.Kit, pilot, house.At(StoryPoint.Camp), [], veil);
        bool isOver = false;
        session.Stage.Ended += () => isOver = true;
        TestScene.AddChild(session);
        Input.ActionPress(house.Keys.Next);
        (await house.Until(TestScene, () => session.World.Clock.Now > 1 && !session.Stage.IsScene, 60)).ShouldBeTrue();
        session.World.FindChildren("*", nameof(Node3D), true, false).OfType<PlantedSword>().Select(sword => sword.Whose)
            .ShouldBe([CastId.Fenn, CastId.Hob, CastId.Wat, CastId.Jory, CastId.Tam], true);
        session.World.Hero.Put(session.Stage.Dressing.Camp.Hearth + new Vector3(0, 0, 2.4f), Compass.North);
        pilot.Held = new Intent { Act = true };
        (await house.Until(TestScene, () => isOver, 60)).ShouldBeTrue();
        Input.ActionRelease(house.Keys.Next);
        session.Close();
        TestScene.RemoveChild(session);
        session.QueueFree();
    }
}
