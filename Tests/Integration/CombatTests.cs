namespace Markwardt.MaximumMight;

/// <summary>Tests how the hero moves and fights.</summary>
/// <param name="testScene">The scene the tests run in.</param>
internal sealed class CombatTests(Node testScene) : TestClass(testScene)
{
    private Playhouse house = null!;
    private Arena arena = null!;

    /// <summary>Opens the house and hurries time.</summary>
    [SetupAll]
    public void SetupAll()
    {
        house = new Playhouse();
        Engine.TimeScale = 2;
    }

    /// <summary>Takes the world of a test away.</summary>
    [Cleanup]
    public void Cleanup()
        => arena.Close();

    /// <summary>Lets time pass as usual again.</summary>
    [CleanupAll]
    public void CleanupAll()
        => Engine.TimeScale = 1;

    /// <summary>Three light blows of the champion fell a minion, and no fewer.</summary>
    [Test]
    public async Task FellsAMinionWithThreeLightBlows()
    {
        arena = new Arena(TestScene, house, true);
        Foe foe = arena.Face(CastId.Rusher);
        int blows = 0;
        arena.World.Hit += (who, result) => blows += who == foe && result is HitResult.Landed or HitResult.Killed ? 1 : 0;
        arena.Pilot.Held = new Intent { Light = true };
        (await arena.Until(() => !foe.IsAlive)).ShouldBeTrue();
        blows.ShouldBe(3);
    }

    /// <summary>Whoever keeps a distance does not do so from behind a border that the hero may not cross, where he could never get at them.</summary>
    [Test]
    public async Task ComesOverTheBorder()
    {
        arena = new Arena(TestScene, house, true);
        World world = arena.World;
        Fence fence = world.Add(new Fence(new Vector3(0, 0, -11.4f), new Vector3(16, 6, 0.6f)));
        world.Hero.IsKept = true;
        Foe foe = world.Bring(world.Kinds[CastId.Thrower], new Vector3(0, 0, -17), Compass.South);
        foe.Wake(world.Hero, false);
        arena.Pilot.Held = new Intent { Move = Vector3.Forward };
        (await arena.Until(() => foe.GlobalPosition.Z > fence.Position.Z, 20)).ShouldBeTrue($"{foe.GlobalPosition}");

        // It gives way before him, but not to where it came from.
        for (int index = 0; index < 8; index++)
        {
            await arena.Pass(1);
            foe.GlobalPosition.Z.ShouldBeGreaterThan(fence.Position.Z - 0.3f);
        }
    }

    /// <summary>A hero who stands right at a border is near enough to throw at, but whoever is behind it comes past him all the same.</summary>
    /// <returns>A task that ends with the test.</returns>
    [Test]
    public async Task ComesPastTheHeroAtTheBorder()
    {
        arena = new Arena(TestScene, house, true);
        World world = arena.World;
        Fence fence = world.Add(new Fence(new Vector3(0, 0, -11.4f), new Vector3(16, 6, 0.6f)));
        world.Hero.IsKept = true;
        arena.Pilot.Held = new Intent { Move = Vector3.Forward };
        (await arena.Until(() => fence.Stops(world.Hero), 3)).ShouldBeTrue();
        Foe foe = world.Bring(world.Kinds[CastId.Thrower], world.Hero.GlobalPosition + new Vector3(0, 0, -3), Compass.South);
        foe.Wake(world.Hero, false);
        (await arena.Until(() => foe.GlobalPosition.DistanceTo(world.Hero.GlobalPosition) < 1.8f, 2)).ShouldBeTrue($"{foe.GlobalPosition}");
        (await arena.Until(() => !world.IsBarred(foe.Middle, world.Hero.Middle), 10)).ShouldBeTrue($"{foe.GlobalPosition}");
    }

    /// <summary>A shield stops light blows from the front and falls to a heavy one, and whoever reels takes twice as much.</summary>
    [Test]
    public void BreaksShieldsWithHeavyBlows()
    {
        arena = new Arena(TestScene, house, true);
        Foe foe = arena.Face(CastId.Bearer);
        foe.Wake(arena.World.Hero, false);
        Vector3 way = arena.World.Hero.Ahead;
        foe.Suffer(new Hit(arena.World.Hero, 40, way, 1)).ShouldBe(HitResult.Blocked);
        foe.Health.ShouldBe(foe.MaxHealth);
        foe.Suffer(new Hit(arena.World.Hero, 60, way, 1, true)).ShouldBe(HitResult.Landed);
        foe.State.ShouldBe(FoeState.Stagger);
        foe.Health.ShouldBe(foe.MaxHealth - 21, 0.01f);
        foe.Suffer(new Hit(arena.World.Hero, 60, way, 1, true)).ShouldBe(HitResult.Killed);
    }

    /// <summary>A guard takes most of a blow from the front and nothing of one from behind.</summary>
    [Test]
    public async Task GuardsTheFront()
    {
        arena = new Arena(TestScene, house, false);
        Hero hero = arena.World.Hero;
        Foe foe = arena.Face(CastId.Rusher, 6);
        await arena.Pass(0.3f);
        arena.Pilot.Held = new Intent { IsBlock = true };
        (await arena.Until(() => hero.IsGuarding)).ShouldBeTrue();
        await arena.Pass(0.2f);
        hero.Suffer(new Hit(foe, 20, -hero.Ahead, 1)).ShouldBe(HitResult.Blocked);
        hero.Health.ShouldBe(97, 0.01f);
        hero.Suffer(new Hit(foe, 20, hero.Ahead, 1)).ShouldBe(HitResult.Landed);
        hero.Health.ShouldBe(77, 0.01f);
    }

    /// <summary>Whoever is struck from behind while he walks with his guard up does not go on holding it up afterwards.</summary>
    [Test]
    public async Task LowersTheGuardWhenHurt()
    {
        arena = new Arena(TestScene, house, false);
        Hero hero = arena.World.Hero;
        Foe foe = arena.Face(CastId.Rusher, 6);
        arena.Pilot.Held = new Intent { IsBlock = true, Move = Vector3.Forward };
        (await arena.Until(() => hero.Figure.Motion.IsOverlaid("Block"))).ShouldBeTrue();
        arena.Pilot.Held = new Intent();
        hero.Suffer(new Hit(foe, 20, hero.Ahead, 1)).ShouldBe(HitResult.Landed);
        hero.Figure.Motion.IsOverlaid("Block").ShouldBeFalse();
    }

    /// <summary>A picture of a scene shows on a narrow screen all that it shows from side to side on a usual one.</summary>
    [Test]
    public async Task KeepsTheWidthOfAPicture()
    {
        arena = new Arena(TestScene, house, true);
        ChaseCamera camera = arena.World.Camera;
        Window window = TestScene.GetWindow();
        Vector2I before = window.Size;
        camera.Film(new Shot(new Vector3(0, 2, 5), Vector3.Zero) { Fov = 42 });
        window.Size = new Vector2I(1600, 900);
        await arena.Pass(0.1f);
        camera.Fov.ShouldBe(42, 0.01f);
        window.Size = new Vector2I(2560, 1080);
        await arena.Pass(0.1f);
        camera.Fov.ShouldBe(42, 0.01f);

        // Once the bars of a scene would take their part, a wide window shows only what is left between them.
        camera.Framed = 1;
        await arena.Pass(0.1f);
        MathF.Tan(Mathf.DegToRad(camera.Fov) * 0.5f).ShouldBe(MathF.Tan(Mathf.DegToRad(42) * 0.5f) * 0.79f, 0.001f);
        window.Size = new Vector2I(1024, 768);
        await arena.Pass(0.1f);
        (MathF.Tan(Mathf.DegToRad(camera.Fov) * 0.5f) * 4 / 3).ShouldBe(MathF.Tan(Mathf.DegToRad(42) * 0.5f) * 16 / 9, 0.001f);
        window.Size = before;
    }

    /// <summary>With a wall right behind him the camera looks over his head instead of into the back of it, and comes down again once there is room.</summary>
    [Test]
    public async Task LooksOverHimBeforeAWall()
    {
        arena = new Arena(TestScene, house, true);
        World world = arena.World;
        Hero hero = world.Hero;
        arena.Build(hero.GlobalPosition + new Vector3(0, 6, 1.2f), new Vector3(8, 6.5f, 1));
        world.Camera.Settle(Compass.North);
        await arena.Pass(1.5f);
        float above = world.Camera.GlobalPosition.Y - hero.Figure.HeadPlace.Y;
        above.ShouldBeGreaterThan(0.6f);
        world.Camera.IsPositionInFrustum(hero.Figure.HeadPlace).ShouldBeTrue();
        hero.Figure.Thinned.ShouldBeLessThan(0.1f);
        hero.Put(hero.GlobalPosition + new Vector3(0, 0, -6), Compass.North);
        await arena.Pass(1.5f);
        world.Camera.GlobalRotation.X.ShouldBe(-0.2f, 0.03f);
    }

    /// <summary>Whoever rolls back turns around on the way, and is not seen from behind and then from the front.</summary>
    [Test]
    public async Task TurnsIntoARoll()
    {
        arena = new Arena(TestScene, house, true);
        Hero hero = arena.World.Hero;
        await arena.Pass(0.3f);
        float yaw = hero.Yaw;
        double last = arena.World.Clock.Now;
        float most = 0;
        arena.Pilot.Tap(new Intent { Dodge = true, Move = Vector3.Back });
        (await arena.Until(() =>
        {
            // A computer that is busy may take several steps between two looks.
            most = arena.World.Clock.Now - last < 0.018 ? MathF.Max(most, MathF.Abs(Mathf.Wrap(hero.Yaw - yaw, -MathF.PI, MathF.PI))) : most;
            (yaw, last) = (hero.Yaw, arena.World.Clock.Now);
            return hero.State == HeroState.Dodge && hero.Ahead.Z > 0.99f;
        }, 2)).ShouldBeTrue();
        most.ShouldBeLessThan(1.6f);
    }

    /// <summary>Whoever stands still and sees the one foe that is left to the hero looks at it.</summary>
    [Test]
    public async Task WatchesTheFoeThatIsLeftToTheHero()
    {
        arena = new Arena(TestScene, house, true);
        Foe foe = arena.Face(CastId.Rusher, 4);
        foe.IsSpared = true;
        foe.Wake(arena.World.Hero, false);
        Comrade comrade = arena.World.Bring(CastId.Fenn, arena.World.Hero.GlobalPosition + new Vector3(2, 0, 1), Compass.South);
        comrade.IsFighting = true;
        await arena.Pass(2.5f);
        comrade.Ahead.Dot(comrade.WayTo(foe.GlobalPosition).Normalized()).ShouldBeGreaterThan(0.9f);
    }

    /// <summary>Comrades who wait for the hero do not stand in each other, nor in him.</summary>
    [Test]
    public async Task GivesEachOtherRoom()
    {
        arena = new Arena(TestScene, house, false);
        Hero hero = arena.World.Hero;
        Vector3 place = hero.GlobalPosition;
        Comrade[] squad = [.. new[] { (CastId.Wat, 0.5f, 0.7f), (CastId.Tam, -0.4f, 0.8f), (CastId.Jory, 0, 1.5f) }.Select(each => arena.World.Bring(each.Item1, place + new Vector3(each.Item2, 0, each.Item3), Compass.North))];

        for (int index = 0; index < squad.Length; index++)
        {
            squad[index].Place = new Vector2(2 + index, index % 2 == 0 ? -0.75f : 0.75f);
        }

        await arena.Pass(5);
        Actor[] all = [hero, .. squad];

        foreach ((Actor one, Actor other) in all.SelectMany((one, index) => all[(index + 1)..].Select(other => (one, other))))
        {
            one.WayTo(other.GlobalPosition).Length().ShouldBeGreaterThan(1, $"{one.Name}, {other.Name}");
        }

        squad.ShouldAllBe(comrade => comrade.Pace < 0.1f);
        hero.GlobalPosition.DistanceTo(place).ShouldBeLessThan(0.2f);
    }

    /// <summary>Whoever is ahead of the hero when he sets out runs on with him, and not back past him to the place behind him.</summary>
    [Test]
    public async Task RunsOnWithTheHero()
    {
        arena = new Arena(TestScene, house, false);
        Hero hero = arena.World.Hero;
        hero.Put(new Vector3(0, 0, -5), Compass.North);
        Comrade comrade = arena.World.Bring(CastId.Tam, new Vector3(0.8f, 0, -7), Compass.South);
        comrade.Place = new Vector2(2, 0.75f);
        await arena.Pass(0.3f);
        arena.Pilot.Held = new Intent { Move = Vector3.Forward };
        float back = 0;
        (await arena.Until(() =>
        {
            back = MathF.Max(back, comrade.Drive.Z);
            return hero.GlobalPosition.Z < comrade.GlobalPosition.Z - 1.5f;
        }, 4)).ShouldBeTrue();
        back.ShouldBeLessThan(0.5f);
        arena.Pilot.Held = new Intent();
        await arena.Pass(2);
        comrade.WayTo(hero.GlobalPosition).Length().ShouldBeInRange(1, 4);
    }

    /// <summary>In a fight the hero, the squad and the minions keep their eyes on each other. Whoever has noticed nobody yet looks at nobody, and nobody stares through a wall.</summary>
    [Test]
    public async Task KeepsAnEyeOnTheEnemy()
    {
        arena = new Arena(TestScene, house, true);
        Hero hero = arena.World.Hero;
        Foe foe = arena.Face(CastId.Rusher, 5);
        foe.IsSpared = true;
        Comrade comrade = arena.World.Bring(CastId.Fenn, hero.GlobalPosition + new Vector3(2, 0, 0), Compass.North);
        comrade.IsFighting = true;
        hero.IsAlert = true;
        await arena.Pass(1);
        foe.Figure.Watched.ShouldBeNull();
        hero.Figure.Watched.ShouldBeNull();
        foe.Wake(hero, false);
        await arena.Pass(1);
        IsWatching(foe, hero).ShouldBeTrue();
        IsWatching(hero, foe).ShouldBeTrue();
        IsWatching(comrade, foe).ShouldBeTrue();
        StaticBody3D wall = arena.Build(hero.GlobalPosition + (hero.Ahead * 2) + new Vector3(0, 6, 0), new Vector3(14, 8, 0.4f));
        (await arena.Until(() => foe.Figure.Watched is null && hero.Figure.Watched is null, 1.5f)).ShouldBeTrue();
        arena.World.RemoveChild(wall);
        wall.QueueFree();
    }

    /// <summary>He watches whoever he strikes at or is locked on to, and nobody who has left the world.</summary>
    [Test]
    public async Task WatchesWhomeverHeIsLockedOnTo()
    {
        arena = new Arena(TestScene, house, true);
        Hero hero = arena.World.Hero;
        Foe near = arena.World.Bring(arena.World.Kinds[CastId.Rusher], hero.GlobalPosition + new Vector3(3.5f, 0, -3.5f), Compass.South);
        Foe far = arena.Face(CastId.Rusher, 8);
        near.IsTame = true;
        arena.World.Camera.Settle(Compass.North);
        await arena.Pass(0.3f);
        arena.World.Camera.ToggleLock();
        Foe locked = arena.World.Camera.Target.ShouldBeOfType<Foe>();
        (await arena.Until(() => IsWatching(hero, locked), 2)).ShouldBeTrue();
        arena.World.Camera.ToggleLock();
        near.Wake(hero, false);
        far.Wake(hero, false);
        hero.IsAlert = true;
        (await arena.Until(() => IsWatching(hero, near), 2)).ShouldBeTrue();
        far.Put(hero.GlobalPosition + (hero.Ahead * 1.6f), Compass.South);
        arena.Pilot.Tap(new Intent { Light = true });
        (await arena.Until(() => far.Health < far.MaxHealth, 2)).ShouldBeTrue();
        (await arena.Until(() => IsWatching(hero, far), 0.2f)).ShouldBeTrue();
        arena.World.Dismiss(near);
        arena.World.Dismiss(far);
        await arena.Pass(0.1f);
        hero.Figure.Watched.ShouldBeNull();
    }

    /// <summary>What the story lets somebody do is seen in the same picture, and not only in the one after.</summary>
    [Test]
    public async Task ShowsWhatIsToldAtOnce()
    {
        arena = new Arena(TestScene, house, true);
        Comrade comrade = arena.World.Bring(CastId.Fenn, arena.World.Hero.GlobalPosition + new Vector3(2, 0, -1), Compass.South);
        comrade.IsActing = true;
        bool isTold = false;
        _ = Tell();
        (await arena.Until(() => isTold, 3)).ShouldBeTrue();
        comrade.Figure.Motion.ActTime.ShouldBeGreaterThan(0);

        async Task Tell()
        {
            await arena.World.Clock.Wait(0.3f);
            comrade.Figure.Motion.Perform("Hit", 0);
            isTold = true;
        }
    }

    /// <summary>Whoever stands between the camera and the hero can be seen through, and nobody else. It comes and goes smoothly.</summary>
    [Test]
    public async Task KeepsTheHeroInSight()
    {
        arena = new Arena(TestScene, house, true);
        ChaseCamera camera = arena.World.Camera;
        Hero hero = arena.World.Hero;
        camera.Settle(hero.Yaw);
        Foe foe = arena.Face(CastId.Rusher, 2.5f);
        await arena.Pass(0.3f);
        foe.Figure.Thinned.ShouldBe(0);
        Vector3 way = camera.GlobalPosition - hero.GlobalPosition;
        foe.Put(hero.GlobalPosition + ((way with { Y = 0 }).Normalized() * 1.9f), Compass.North);
        List<float> seen = [foe.Figure.Thinned];
        (await arena.Until(() =>
        {
            seen.Add(foe.Figure.Thinned);
            return foe.Figure.Thinned > 0.4f;
        }, 2)).ShouldBeTrue();
        seen.ShouldContain(thinned => thinned > 0.02f && thinned < 0.38f);
        foe.Put(foe.GlobalPosition + new Vector3(1.6f, 0, 0), Compass.North);
        await arena.Pass(0.4f);
        foe.Figure.Thinned.ShouldBe(0);
    }

    /// <summary>A quick turn to one side while locked on changes over to the enemy there, and a slow one does not.</summary>
    [Test]
    public async Task ChangesOverToTheNextEnemy()
    {
        arena = new Arena(TestScene, house, true);
        Foe middle = arena.Face(CastId.Rusher, 4);
        Foe right = arena.World.Bring(arena.World.Kinds[CastId.Rusher], middle.GlobalPosition + new Vector3(3, 0, 0), Compass.South);
        right.IsTame = true;
        ChaseCamera camera = arena.World.Camera;
        camera.Settle(Compass.North);
        await arena.Pass(0.5f);
        camera.ToggleLock();
        camera.Target.ShouldBe(middle);
        camera.Turn(new Vector2(-0.1f, 0));
        await arena.Pass(0.5f);
        camera.Target.ShouldBe(middle);
        camera.Turn(new Vector2(-0.6f, 0));
        await arena.Pass(0.2f);
        camera.Target.ShouldBe(right);
        camera.Turn(new Vector2(0.6f, 0));
        await arena.Pass(0.6f);
        camera.Turn(new Vector2(0.6f, 0));
        await arena.Pass(0.2f);
        camera.Target.ShouldBe(middle);
    }

    /// <summary>The stick is flicked as well as ever when the camera is set to turn slowly with it.</summary>
    [Test]
    public async Task ChangesOverWithASlowStick()
    {
        arena = new Arena(TestScene, house, true);
        Foe middle = arena.Face(CastId.Rusher, 4);
        Foe right = arena.World.Bring(arena.World.Kinds[CastId.Rusher], middle.GlobalPosition + new Vector3(3, 0, 0), Compass.South);
        right.IsTame = true;
        ChaseCamera camera = arena.World.Camera;
        camera.Settle(Compass.North);
        await arena.Pass(0.5f);
        camera.ToggleLock();
        camera.Target.ShouldBe(middle);
        house.Settings.StickSpeed = 0.2f;
        PlayerPilot player = new(house.Keys, house.Settings);
        Input.ActionPress(house.Keys.LookRight);
        bool isOver = await arena.Until(() =>
        {
            player.Look(arena.World, (float)TestScene.GetProcessDeltaTime());
            return camera.Target == right;
        }, 1);
        Input.ActionRelease(house.Keys.LookRight);
        house.Settings.StickSpeed = 1;
        isOver.ShouldBeTrue();
    }

    /// <summary>Nobody is locked on to through a wall, which would give away whoever waits behind it.</summary>
    [Test]
    public async Task LocksOnToNobodyBehindAWall()
    {
        arena = new Arena(TestScene, house, true);
        Foe foe = arena.Face(CastId.Rusher, 6);
        StaticBody3D wall = new() { Position = arena.World.Hero.GlobalPosition + (arena.World.Hero.Ahead * 3) };
        wall.AddChild(new CollisionShape3D { Shape = new BoxShape3D { Size = new Vector3(8, 8, 0.4f) } });
        arena.World.AddChild(wall);
        arena.World.Camera.Settle(Compass.North);
        await arena.Pass(0.3f);
        arena.World.Camera.ToggleLock();
        arena.World.Camera.Target.ShouldBeNull();
        arena.World.RemoveChild(wall);
        wall.QueueFree();
        await arena.Pass(0.2f);
        arena.World.Camera.ToggleLock();
        arena.World.Camera.Target.ShouldBe(foe);
    }

    /// <summary>With nobody to lock on to, the camera comes around to where the hero looked, and does not chase him while he is steered by it.</summary>
    [Test]
    public async Task ComesAroundOnce()
    {
        arena = new Arena(TestScene, house, true);
        ChaseCamera camera = arena.World.Camera;
        camera.Settle(Compass.North);
        await Steer(0.4f);
        float home = arena.World.Hero.Yaw + MathF.PI;
        camera.ToggleLock();
        await Steer(0.45f);
        MathF.Abs(Mathf.Wrap(camera.Yaw - home, -MathF.PI, MathF.PI)).ShouldBeLessThan(0.2f);

        // To the right, as the camera sees it.
        async Task Steer(float seconds)
        {
            double end = arena.World.Clock.Now + seconds;
            await arena.Until(() =>
            {
                arena.Pilot.Held = new Intent { Move = new Vector3(MathF.Cos(camera.Yaw), 0, -MathF.Sin(camera.Yaw)) };
                return arena.World.Clock.Now >= end;
            }, 10);
        }
    }

    /// <summary>Full hands do not swing: whoever carries a stone walks with it.</summary>
    [Test]
    public async Task WalksWithAStone()
    {
        arena = new Arena(TestScene, house, true);
        Hero hero = arena.World.Hero;
        hero.Act(true);
        hero.Stance = "CarryStone";
        hero.Send(hero.GlobalPosition + new Vector3(0, 0, -3), 1.5f);
        (await arena.Until(() => hero.Figure.Motion.Loop == "CarryWalk", 2)).ShouldBeTrue();
    }

    /// <summary>Nobody goes on watching, hunting or fighting somebody who has left the world.</summary>
    [Test]
    public async Task ForgetsWhoeverLeaves()
    {
        arena = new Arena(TestScene, house, true);
        Foe foe = arena.Face(CastId.Rusher, 4);
        Comrade comrade = arena.World.Bring(CastId.Tam, new Vector3(2, 0, -8), Compass.North);
        comrade.Foe = foe;
        foe.Wake(comrade, false);
        arena.World.Camera.Settle(Compass.North);
        await arena.Pass(0.3f);
        arena.World.Camera.ToggleLock();
        arena.World.Camera.Target.ShouldBe(foe);
        arena.World.Dismiss(comrade);
        foe.Prey.ShouldNotBe(comrade);
        arena.World.Dismiss(foe);
        arena.World.Camera.Target.ShouldBeNull();
        await arena.Pass(0.3f);
    }

    /// <summary>A crowd surrounds the hero instead of standing in one place. How near each other they come differs from fight to fight, so that only a few fights together tell.</summary>
    [Test]
    [Timeout(120000)]
    public async Task KeepsACrowdApart()
    {
        List<float> gaps = [];

        for (int fight = 0; fight < 3; fight++)
        {
            if (fight > 0)
            {
                arena.Close();
            }

            arena = new Arena(TestScene, house, true);
            arena.World.Hero.Health = 100000;
            Foe[] crowd = [.. Enumerable.Range(0, 5).Select(index => arena.World.Bring(arena.World.Kinds[CastId.Rusher], new Vector3((index - 2) * 0.9f, 0, -18), Compass.South))];

            foreach (Foe foe in crowd)
            {
                foe.Wake(arena.World.Hero, false);
            }

            await arena.Pass(4);

            for (int look = 0; look < 50; look++)
            {
                await arena.Pass(0.2f);
                gaps.Add(crowd.Average(foe => crowd.Where(other => other != foe).Min(other => other.WayTo(foe.GlobalPosition).Length())));
            }
        }

        gaps.Average().ShouldBeGreaterThan(1.25f);
    }

    /// <summary>A crowd below the hero that cannot get up to him does not keep the one beside him from striking.</summary>
    [Test]
    public async Task WaitsForNobodyWhoCannotCome()
    {
        arena = new Arena(TestScene, house, true);
        Hero hero = arena.World.Hero;
        hero.Health = 100000;
        arena.Build(new Vector3(0, 4, -14), new Vector3(7, 0.5f, 7));
        hero.Put(new Vector3(0, 4.05f, -14), Compass.North);
        await arena.Pass(0.3f);

        for (int index = 0; index < 5; index++)
        {
            arena.World.Bring(arena.World.Kinds[CastId.Rusher], new Vector3((index - 2) * 0.9f, 0, -14), Compass.South).Wake(hero, false);
        }

        await arena.Pass(2);
        Foe foe = arena.World.Bring(arena.World.Kinds[CastId.Rusher], new Vector3(2.8f, 4.05f, -11.2f), Compass.North);
        foe.Wake(hero, false);
        (await arena.Until(() => foe.State == FoeState.Attack, 20)).ShouldBeTrue();
    }

    /// <summary>A minion that does not flinch goes on with its blow.</summary>
    [Test]
    public async Task StopsABlowOnlyByAFlinch()
    {
        arena = new Arena(TestScene, house, false);
        arena.World.Hero.Health = 100000;
        Foe foe = arena.Face(CastId.Rusher, 2);
        foe.IsTame = false;
        foe.Wake(arena.World.Hero, false);

        for (int round = 0; round < 6; round++)
        {
            foe.Health = foe.MaxHealth;
            (await arena.Until(() => foe.State == FoeState.Attack, 15)).ShouldBeTrue();
            foe.Suffer(new Hit(arena.World.Hero, 1, arena.World.Hero.Ahead, 0)).ShouldBe(HitResult.Landed);
            bool hasFlinched = foe.State == FoeState.Hurt;
            await arena.Pass(0.05f);
            foe.State.ShouldBe(hasFlinched ? FoeState.Hurt : FoeState.Attack);
            (await arena.Until(() => foe.State == FoeState.Hunt)).ShouldBeTrue();
        }
    }

    /// <summary>A heavy blow after any light one is the finisher, also after the third.</summary>
    [Test]
    public async Task FinishesAfterEveryLightBlow()
    {
        arena = new Arena(TestScene, house, true);
        List<string> clips = [];
        arena.World.Hero.Struck += blow => clips.Add(blow.Clip);
        arena.Pilot.Held = new Intent { Light = true };
        (await arena.Until(() => clips.Count == 3)).ShouldBeTrue();
        arena.Pilot.Held = new Intent { Heavy = true };
        (await arena.Until(() => clips.Count == 4)).ShouldBeTrue();
        arena.Pilot.Held = new Intent();
        clips.ShouldBe(["Light1", "Light2", "Light3", "Heavy2"]);
    }

    /// <summary>Every blow is heard, also the one after a blow that was broken off just before it landed.</summary>
    [Test]
    public async Task HearsTheBlowAfterABrokenOne()
    {
        arena = new Arena(TestScene, house, true);
        Hero hero = arena.World.Hero;
        List<Noise> heard = house.Sounds.Heard;
        await arena.Pass(0.3f);
        heard.Clear();
        arena.Pilot.Tap(new Intent { Light = true });
        (await arena.Until(() => heard.Contains(Noise.Swing))).ShouldBeTrue();
        hero.Suffer(new Hit(null, 1, Vector3.Back, 0)).ShouldBe(HitResult.Landed);
        (await arena.Until(() => hero.State == HeroState.Free)).ShouldBeTrue();
        heard.Clear();
        arena.Pilot.Tap(new Intent { Light = true });
        (await arena.Until(() => hero.State == HeroState.Attack)).ShouldBeTrue();
        (await arena.Until(() => hero.State == HeroState.Free)).ShouldBeTrue();
        heard.ShouldContain(Noise.Swing);
    }

    /// <summary>Whoever is knocked off an edge falls like somebody who falls.</summary>
    [Test]
    public async Task FallsWhenKnockedOffAnEdge()
    {
        arena = new Arena(TestScene, house, true);
        Hero hero = arena.World.Hero;
        await arena.Pass(0.3f);
        hero.Suffer(new Hit(null, 5, Vector3.Right, 0)).ShouldBe(HitResult.Landed);
        hero.Position += new Vector3(0, 9, 0);
        (await arena.Until(() => hero.State == HeroState.Air)).ShouldBeTrue();
        hero.Figure.Motion.Loop.ShouldBe("Airborne");
    }

    /// <summary>A wall stops a blow, from whichever side it comes.</summary>
    [Test]
    public async Task DoesNotStrikeThroughAWall()
    {
        arena = new Arena(TestScene, house, true);
        Hero hero = arena.World.Hero;
        Foe foe = arena.Face(CastId.Rusher);
        StaticBody3D wall = arena.Build(hero.GlobalPosition.Lerp(foe.GlobalPosition, 0.5f) + new Vector3(0, 3, 0), new Vector3(3, 3, 0.2f));
        await arena.Pass(0.2f);
        Blow blow = foe.Kind.First with { Reach = 3 };
        arena.World.Strike(hero, blow).ShouldBe(0);
        arena.World.Strike(foe, blow).ShouldBe(0);
        wall.Free();
        await arena.Pass(0.2f);
        arena.World.Strike(hero, blow).ShouldBe(1);
    }

    /// <summary>A blow leans toward an enemy beyond a gap, but does not carry the hero into it.</summary>
    [Test]
    public async Task DoesNotStepOffAnEdgeWithABlow()
    {
        arena = new Arena(TestScene, house, true);
        Hero hero = arena.World.Hero;
        arena.Build(new Vector3(0, 6, -8), new Vector3(4, 0.5f, 4));
        arena.Build(new Vector3(0, 6, -14), new Vector3(4, 0.5f, 4));
        hero.Put(new Vector3(0, 6.05f, -9.6f), Compass.North);
        arena.Face(CastId.Rusher, 3);
        await arena.Pass(0.3f);
        arena.Pilot.Held = new Intent { Light = true };
        (await arena.Until(() => hero.State == HeroState.Attack)).ShouldBeTrue();
        await arena.Pass(2);
        hero.GlobalPosition.Y.ShouldBe(6, 0.1f);
        hero.GlobalPosition.Z.ShouldBeGreaterThan(-10.1f);
    }

    /// <summary>Nobody runs after the hero into the pit he hangs over.</summary>
    [Test]
    public async Task DoesNotFollowHimOverTheEdge()
    {
        arena = new Arena(TestScene, house, true);
        Hero hero = arena.World.Hero;
        arena.Build(new Vector3(0, 6, -14), new Vector3(8, 0.5f, 10));
        Foe[] hunters = [.. Enumerable.Range(0, 3).Select(index => arena.World.Bring(arena.World.Kinds[CastId.Rusher], new Vector3((index * 2) - 2, 6.05f, -14 - index), Compass.South))];
        hero.Put(new Vector3(0, 4.6f, -8.5f), Compass.North);
        arena.Pilot.Held = new Intent { Move = Vector3.Forward };
        (await arena.Until(() => hero.State == HeroState.Hang, 2)).ShouldBeTrue();
        arena.Pilot.Held = new Intent();
        hunters.ToList().ForEach(foe => foe.Wake(hero, false));
        await arena.Pass(8);
        hero.State.ShouldBe(HeroState.Hang);
        hunters.ShouldAllBe(foe => foe.IsAlive && foe.GlobalPosition.Y > 5.9f);
    }

    /// <summary>A minion that would like to stand farther away than a wall lets it does not walk on the spot in its corner.</summary>
    [Test]
    public async Task DoesNotWalkAgainstAWall()
    {
        arena = new Arena(TestScene, house, true);
        Hero hero = arena.World.Hero;
        hero.Health = 100000;
        arena.Build(new Vector3(0, 6, -12), new Vector3(16, 0.5f, 10));
        arena.Build(new Vector3(6, 9, -12), new Vector3(0.4f, 3, 4));
        arena.Build(new Vector3(5, 9, -12.85f), new Vector3(3, 3, 0.4f));
        arena.Build(new Vector3(5, 9, -11.15f), new Vector3(3, 3, 0.4f));
        hero.Put(new Vector3(0, 6.05f, -12), Compass.East);
        Foe foe = arena.World.Bring(arena.World.Kinds[CastId.Thrower], new Vector3(5, 6.05f, -12), Compass.West);
        foe.Wake(hero, false);
        double end = arena.World.Clock.Now + 6;
        int looks = 0;
        int pushing = 0;
        (await arena.Until(() =>
        {
            looks += foe.State == FoeState.Hunt ? 1 : 0;
            pushing += foe.State == FoeState.Hunt && foe.Drive.Length() > 0.5f && foe.Pace < foe.Drive.Length() * 0.5f ? 1 : 0;
            return arena.World.Clock.Now > end;
        }, 20)).ShouldBeTrue();
        looks.ShouldBeGreaterThan(20);
        pushing.ShouldBeLessThan(looks * 3 / 10);
    }

    /// <summary>A minion hops over a sill that is too high to step over.</summary>
    [Test]
    public async Task HopsOverASill()
    {
        arena = new Arena(TestScene, house, true);
        Hero hero = arena.World.Hero;
        arena.Build(hero.GlobalPosition + new Vector3(0, 0.4f, -5), new Vector3(30, 0.4f, 0.6f));
        Foe foe = arena.World.Bring(arena.World.Kinds[CastId.Rusher], hero.GlobalPosition + new Vector3(0, 0.05f, -9), Compass.South);
        foe.Wake(hero, false);
        (await arena.Until(() => foe.GlobalPosition.Z > hero.GlobalPosition.Z - 4, 6)).ShouldBeTrue();
    }

    /// <summary>A jump that comes a little late still gets him onto a stage close above, not under it, and the grab does not jolt him.</summary>
    [Test]
    public async Task JumpsOntoAStageCloseAbove()
    {
        arena = new Arena(TestScene, house, true);
        Hero hero = arena.World.Hero;
        arena.Build(new Vector3(0, 3, -8), new Vector3(3, 0.5f, 4));
        arena.Build(new Vector3(0, 6, -12.2f), new Vector3(3, 0.5f, 3));
        hero.Put(new Vector3(0, 3.05f, -9), Compass.North);
        await arena.Pass(0.3f);
        arena.Pilot.Held = new Intent { Move = Vector3.Forward };
        (await arena.Until(() => hero.GlobalPosition.Z < -10.25f)).ShouldBeTrue();
        arena.Pilot.Held = new Intent { Move = Vector3.Forward, Jump = true, IsJumpHeld = true };
        Vector3 before = hero.Figure.GlobalPosition;
        float jolt = 0;
        float fall = 0;
        double then = arena.World.Clock.Now;
        (await arena.Until(() =>
        {
            // On a slow machine he may fall a good way in one frame, which is none.
            fall = MathF.Max(fall, -hero.Velocity.Y);
            jolt = MathF.Max(jolt, before.Y - hero.Figure.GlobalPosition.Y - (fall * (float)(arena.World.Clock.Now - then)));
            before = hero.Figure.GlobalPosition;
            then = arena.World.Clock.Now;
            return hero.State is HeroState.Hang or HeroState.Climb;
        }, 2)).ShouldBeTrue();
        jolt.ShouldBeLessThan(0.3f);
        (await arena.Until(() => hero.State == HeroState.Free && hero.GlobalPosition.Y > 5.9f, 3)).ShouldBeTrue();
        hero.Figure.Position.ShouldBe(Vector3.Zero);
    }

    /// <summary>Whoever comes back after a fall with the stick still held does not run off at once, but does as soon as it is pushed anew.</summary>
    [Test]
    public async Task WaitsAfterAFall()
    {
        arena = new Arena(TestScene, house, true);
        Hero hero = arena.World.Hero;
        await arena.Pass(0.2f);
        arena.Pilot.Held = new Intent { Move = Vector3.Forward };
        hero.Return((new Vector3(0, 0, -10), Compass.North));
        await arena.Pass(0.35f);
        hero.GlobalPosition.Z.ShouldBe(-10, 0.05f);
        arena.Pilot.Held = new Intent();
        await arena.Pass(0.1f);
        arena.Pilot.Held = new Intent { Move = Vector3.Forward };
        (await arena.Until(() => hero.GlobalPosition.Z < -10.5f, 0.6f)).ShouldBeTrue();
    }

    /// <summary>The mountain that falls in behind the hero lets nobody back, and does not pile up rocks without end while he waits.</summary>
    [Test]
    public async Task LetsNobodyBackThroughTheRocks()
    {
        arena = new Arena(TestScene, house, true);
        Hero hero = arena.World.Hero;
        arena.Build(new Vector3(0, 6, -10), new Vector3(8, 0.5f, 40));
        hero.Put(new Vector3(0, 6.05f, -8), Compass.South);
        CaveIn fall = arena.World.Add(new CaveIn(arena.World, [new Vector3(0, 6, -28), new Vector3(0, 6, 8)], 4.6f));
        (await arena.Until(() => fall.Front > 10.5f)).ShouldBeTrue();
        await arena.Pass(1);
        int rocks = fall.GetChildCount();
        await arena.Pass(6);
        fall.GetChildCount().ShouldBeLessThan(rocks + 8);
        arena.Pilot.Held = new Intent { Move = Vector3.Forward };
        await arena.Pass(3);
        hero.GlobalPosition.Z.ShouldBeGreaterThan(-11);
    }

    /// <summary>A trigger tells of every bit of its way, which is one press all the same, on whichever gamepad.</summary>
    [Test]
    public void PullsATriggerOnce()
    {
        arena = new Arena(TestScene, house, true);
        PlayerPilot player = new(house.Keys, house.Settings);
        house.Keys.Rebind(house.Keys.Light, new InputEventJoypadMotion { Axis = JoyAxis.TriggerLeft, AxisValue = 1 });
        int blows = 0;

        foreach (float value in new[] { 0.3f, 0.6f, 1, 0.6f, 0.3f, 0, 0.5f, 1 })
        {
            player.Notice(new InputEventJoypadMotion { Axis = JoyAxis.TriggerLeft, AxisValue = value, Device = 1 });
            blows += player.Read(arena.World).Light ? 1 : 0;
        }

        house.Keys.Overrides = "";
        blows.ShouldBe(2);
    }

    /// <summary>The soldier keeps to the ground. The champion clears more than a man's height.</summary>
    [Test]
    public async Task JumpsOnlyAsTheChampion()
    {
        arena = new Arena(TestScene, house, false);
        (await Leap()).ShouldBeLessThan(0.1f);
        arena.World.Hero.Rise();
        (await Leap()).ShouldBeGreaterThan(1.9f);
    }

    /// <summary>The soldier walks and jogs as fast as the champion does, but only the champion can sprint and dodge.</summary>
    [Test]
    public async Task GoesAsFastBeforeTheChangeAsAfterIt()
    {
        arena = new Arena(TestScene, house, false);
        Hero hero = arena.World.Hero;
        float walk = await Speed(new Intent { IsWalk = true });
        float jog = await Speed(new Intent());
        jog.ShouldBe(hero.JogSpeed, 0.1f);
        walk.ShouldBeInRange(1.5f, 2.5f);
        (await Speed(new Intent { IsSprint = true })).ShouldBe(jog, 0.1f);
        (await Speed(new Intent { IsSprint = true, IsWalk = true })).ShouldBe(walk, 0.1f);
        arena.Pilot.Tap(new Intent { Dodge = true });
        await arena.Pass(0.2f);
        hero.State.ShouldBe(HeroState.Free);

        hero.Rise();
        (await Speed(new Intent { IsWalk = true })).ShouldBe(walk, 0.1f);
        (await Speed(new Intent())).ShouldBe(jog, 0.1f);
        float sprint = await Speed(new Intent { IsSprint = true });
        sprint.ShouldBeGreaterThan(jog + 1);
        (await Speed(new Intent { IsSprint = true, IsWalk = true })).ShouldBe(sprint, 0.1f);
    }

    /// <summary>One press of the key changes over to walking, the next one back to jogging, and a menu in between changes nothing.</summary>
    [Test]
    public void ChangesOverToWalking()
    {
        arena = new Arena(TestScene, house, false);
        PlayerPilot player = new(house.Keys, house.Settings);
        InputEventKey key = new() { PhysicalKeycode = Key.C, Pressed = true };
        player.Read(arena.World).IsWalk.ShouldBeFalse();
        player.Notice(key);
        player.Read(arena.World).IsWalk.ShouldBeTrue();
        player.Clear();
        player.Read(arena.World).IsWalk.ShouldBeTrue();
        player.Notice(key);
        player.Read(arena.World).IsWalk.ShouldBeFalse();
    }

    /// <summary>A dodge carries the champion out of reach, and nothing touches him meanwhile.</summary>
    [Test]
    public async Task DodgesOutOfReach()
    {
        arena = new Arena(TestScene, house, true);
        Hero hero = arena.World.Hero;
        await arena.Pass(0.3f);
        Vector3 before = hero.GlobalPosition;
        arena.Pilot.Tap(new Intent { Dodge = true, Move = Vector3.Right });
        (await arena.Until(() => hero.State == HeroState.Dodge)).ShouldBeTrue();
        hero.Suffer(new Hit(null, 20, Vector3.Left, 1)).ShouldBe(HitResult.Missed);
        (await arena.Until(() => hero.State != HeroState.Dodge)).ShouldBeTrue();
        hero.GlobalPosition.DistanceTo(before).ShouldBeGreaterThan(2);
        hero.Health.ShouldBe(100);
    }

    /// <summary>A minion that is woken comes and strikes, and is heard before it does.</summary>
    [Test]
    public async Task IsAttackedByMinions()
    {
        arena = new Arena(TestScene, house, false);
        Foe foe = arena.Face(CastId.Rusher, 5);
        foe.IsTame = false;
        foe.Wake(arena.World.Hero);
        (await arena.Until(() => arena.World.Hero.Health < 100, 15)).ShouldBeTrue();
        arena.World.Hero.Health.ShouldBe(80, 0.01f);
        house.Sounds.Heard.ShouldContain(Noise.FoeAttack);
    }

    /// <summary>A minion that has got behind the wall of the stair finds back to the hero, so that no fight waits for one that cannot come.</summary>
    [Test]
    public async Task FindsBackFromBehindAWall()
    {
        arena = new Arena(TestScene, house, true, VaultArea.Carvings);
        Hero hero = arena.World.Hero;
        hero.Put(new Vector3(0, 0, -20), Compass.North);
        arena.World.Camera.Settle(Compass.South);
        Foe foe = arena.World.Bring(arena.World.Kinds[CastId.Thrower], new Vector3(0, -2.7f, -28.4f), Compass.South);
        foe.Wake(hero, false);
        await arena.Pass(0.5f);
        arena.World.Sees(foe, hero).ShouldBeTrue();
        foe.Put(new Vector3(-7.9f, -5.98f, -34.5f), Compass.South);
        await arena.Pass(0.5f);
        arena.World.Sees(foe, hero).ShouldBeFalse();
        (await arena.Until(() => arena.World.Sees(foe, hero), 20)).ShouldBeTrue();
    }

    /// <summary>Only as many of a crowd strike at once as the difficulty allows, and never two in the same moment.</summary>
    [Test]
    public void LetsOnlyAFewStrikeAtOnce()
    {
        arena = new Arena(TestScene, house, true);
        Foe[] crowd = [arena.Face(CastId.Rusher), arena.Face(CastId.Rusher, 2.5f), arena.Face(CastId.Rusher, 3.5f)];
        AttackRing ring = new(2);
        ring.Ask(crowd[0], 1).ShouldBeTrue();
        ring.Ask(crowd[1], 1.1).ShouldBeFalse();
        ring.Ask(crowd[1], 1.5).ShouldBeTrue();
        ring.Ask(crowd[2], 2).ShouldBeFalse();
        ring.Leave(crowd[0]);
        ring.Ask(crowd[2], 2).ShouldBeTrue();

        // Whoever never gives the turn back loses it.
        ring.Ask(crowd[0], 9).ShouldBeTrue();
    }

    /// <summary>A world that stands still stands still in everything.</summary>
    [Test]
    public async Task StandsStill()
    {
        arena = new Arena(TestScene, house, true);
        await arena.Pass(0.3f);
        arena.World.IsStill = true;
        double now = arena.World.Clock.Now;
        Vector3 place = arena.World.Hero.GlobalPosition;
        arena.Pilot.Held = new Intent { Move = Vector3.Right };

        for (int frame = 0; frame < 10; frame++)
        {
            await TestScene.ToSignal(TestScene.GetTree(), SceneTree.SignalName.ProcessFrame);
        }

        arena.World.Clock.Now.ShouldBe(now);
        arena.World.Hero.GlobalPosition.ShouldBe(place);
    }

    /// <summary>Whoever does not strike keeps a distance in the open, where nothing is in the way, instead of running up against the hero.</summary>
    [Test]
    public async Task KeepsItsDistance()
    {
        arena = new Arena(TestScene, house, true);
        await arena.Pass(0.3f);
        Foe foe = arena.Face(CastId.Rusher, 6);
        foe.Wake(arena.World.Hero, false);
        float least = 6;
        double end = arena.World.Clock.Now + 4;
        await arena.Until(() =>
        {
            least = MathF.Min(least, foe.WayTo(arena.World.Hero.GlobalPosition).Length());
            return arena.World.Clock.Now > end;
        }, 20);
        least.ShouldBeGreaterThan(3);
    }

    /// <summary>A minion that stands behind the camera comes into the picture before it strikes.</summary>
    [Test]
    public async Task StrikesWhereItIsSeen()
    {
        arena = new Arena(TestScene, house, true);
        ChaseCamera camera = arena.World.Camera;
        Hero hero = arena.World.Hero;
        Foe foe = arena.Face(CastId.Rusher, 3.4f);
        Vector3 place = foe.GlobalPosition;
        foe.Wake(hero, false);
        camera.Settle(Compass.South);

        // Until it has rested enough to strike at once.
        await arena.Pass(2);
        foe.Put(place, Compass.South);
        camera.IsPositionInFrustum(foe.Middle).ShouldBeFalse();
        foe.IsTame = false;
        (await arena.Until(() => foe.State == FoeState.Attack)).ShouldBeTrue();
        camera.IsPositionInFrustum(foe.Middle).ShouldBeTrue();
    }

    /// <summary>The guard turns to the enemy he is pushed toward, and stays with the one before him when he steps back.</summary>
    [Test]
    public async Task GuardsWhereHeIsPushed()
    {
        arena = new Arena(TestScene, house, true);
        Hero hero = arena.World.Hero;
        arena.Face(CastId.Rusher, 1.6f);
        Foe beside = arena.Face(CastId.Rusher);
        beside.Put(hero.GlobalPosition + new Vector3(3, 0, 0), Compass.West);
        await arena.Pass(0.3f);
        arena.Pilot.Held = new Intent { IsBlock = true, Move = Vector3.Back };
        await arena.Pass(0.4f);
        hero.Ahead.Dot(Vector3.Forward).ShouldBeGreaterThan(0.9f);
        arena.Pilot.Held = new Intent { IsBlock = true, Move = Vector3.Right };
        await arena.Pass(0.5f);
        hero.Ahead.Dot(Vector3.Right).ShouldBeGreaterThan(0.9f);
    }

    /// <summary>Whoever steps back from a blow with his guard up does not turn his back to it, even when another enemy stands behind him.</summary>
    [Test]
    public async Task GuardsAgainstWhoeverStrikes()
    {
        arena = new Arena(TestScene, house, true);
        Hero hero = arena.World.Hero;
        Foe ahead = arena.Face(CastId.Rusher, 1.6f);
        Foe behind = arena.Face(CastId.Rusher);
        behind.Put(hero.GlobalPosition + new Vector3(0, 0, 3.4f), Compass.North);
        arena.Pilot.Held = new Intent { IsBlock = true };
        ahead.Wake(hero, false);
        await arena.Pass(2);
        ahead.IsTame = false;
        (await arena.Until(() => ahead.State == FoeState.Attack)).ShouldBeTrue();
        arena.Pilot.Held = new Intent { IsBlock = true, Move = Vector3.Back };
        await arena.Pass(0.5f);
        ahead.State.ShouldBe(FoeState.Attack);
        hero.Ahead.Dot(hero.WayTo(ahead.GlobalPosition).Normalized()).ShouldBeGreaterThan(0.9f);
    }

    /// <summary>A longer or shorter warning does not change how far a minion leaps with its blow.</summary>
    [Test]
    public async Task LeapsAsFarOnEveryLevel()
    {
        foreach (Difficulty level in Enum.GetValues<Difficulty>())
        {
            arena?.Close();
            arena = new Arena(TestScene, house, true);
            arena.World.Rules = house.Kit.Levels[level];
            Hero hero = arena.World.Hero;
            Foe foe = arena.Face(CastId.Rusher, 3.3f);
            Vector3 place = foe.GlobalPosition;
            foe.Wake(hero, false);

            // Until it has rested enough to strike at once.
            await arena.Pass(2);
            foe.Put(place, Compass.South);
            foe.IsTame = false;
            (await arena.Until(() => foe.State == FoeState.Attack)).ShouldBeTrue();
            Blow blow = foe.Figure.Motion.Act == foe.Kind.First.Clip ? foe.Kind.First : foe.Kind.Second;
            Vector3 start = foe.GlobalPosition;
            float wanted = Math.Clamp(foe.WayTo(hero.GlobalPosition).Length() - (blow.Reach * 0.62f), 0, blow.Stride);
            (await arena.Until(() => foe.Figure.Motion.ActTime >= blow.Impacts[0])).ShouldBeTrue();
            foe.GlobalPosition.DistanceTo(start).ShouldBe(wanted, 0.25f, level.ToString());
        }
    }

    /// <summary>A blow that was asked for just before the guard is not struck in its place.</summary>
    [Test]
    public async Task RaisesTheGuardInPlaceOfAnotherBlow()
    {
        arena = new Arena(TestScene, house, false);
        Hero hero = arena.World.Hero;
        int blows = 0;
        hero.Struck += _ => blows++;
        await arena.Pass(0.3f);
        arena.Pilot.Tap(new Intent { Light = true });
        await arena.Pass(0.65f);
        arena.Pilot.Tap(new Intent { Light = true });
        await arena.Pass(0.05f);
        arena.Pilot.Held = new Intent { IsBlock = true };
        (await arena.Until(() => hero.IsGuarding, 0.4f)).ShouldBeTrue();
        blows.ShouldBe(1);
    }

    /// <summary>A roll that is asked for in the middle of a blow is not forgotten, but follows once the blow has landed.</summary>
    [Test]
    public async Task RollsOnceTheBlowHasLanded()
    {
        arena = new Arena(TestScene, house, true);
        Hero hero = arena.World.Hero;
        await arena.Pass(0.3f);
        arena.Pilot.Tap(new Intent { Heavy = true });
        (await arena.Until(() => hero.State == HeroState.Attack)).ShouldBeTrue();
        await arena.Pass(0.36f);
        arena.Pilot.Tap(new Intent { Dodge = true });
        (await arena.Until(() => hero.State == HeroState.Dodge, 0.5f)).ShouldBeTrue();
    }

    /// <summary>A blow that is asked for just before he lands is struck on the ground.</summary>
    [Test]
    public async Task StrikesAfterLanding()
    {
        arena = new Arena(TestScene, house, true);
        Hero hero = arena.World.Hero;
        Foe foe = arena.Face(CastId.Rusher);
        await arena.Pass(0.3f);
        float ground = hero.GlobalPosition.Y;
        arena.Pilot.Tap(new Intent { Jump = true });
        (await arena.Until(() => hero.State == HeroState.Air && hero.Fall < 0 && hero.GlobalPosition.Y < ground + 0.6f)).ShouldBeTrue();
        arena.Pilot.Tap(new Intent { Light = true });
        (await arena.Until(() => foe.Health < foe.MaxHealth, 1.2f)).ShouldBeTrue();
    }

    /// <summary>Whoever holds his guard up by the time he lands gets it at once, instead of the blow that the ground has cut short.</summary>
    [Test]
    public async Task GuardsAfterLanding()
    {
        arena = new Arena(TestScene, house, true);
        Hero hero = arena.World.Hero;
        await arena.Pass(0.3f);
        float ground = hero.GlobalPosition.Y;
        arena.Pilot.Tap(new Intent { Jump = true });
        (await arena.Until(() => hero.State == HeroState.Air && hero.Fall < 0 && hero.GlobalPosition.Y < ground + 0.6f)).ShouldBeTrue();
        arena.Pilot.Tap(new Intent { Light = true });
        arena.Pilot.Held = new Intent { IsBlock = true };
        int blows = 0;
        hero.Struck += _ => blows++;
        (await arena.Until(() => hero.IsGuarding, 1)).ShouldBeTrue();
        blows.ShouldBe(0);
    }

    /// <summary>A blow leans toward somebody he can reach, not toward somebody nearer behind a wall.</summary>
    [Test]
    public async Task AimsAtNobodyBehindAWall()
    {
        arena = new Arena(TestScene, house, true);
        Hero hero = arena.World.Hero;
        Foe hidden = arena.World.Bring(arena.World.Kinds[CastId.Rusher], hero.GlobalPosition + new Vector3(0.95f, 0, -1.8f), Compass.South);
        Foe seen = arena.World.Bring(arena.World.Kinds[CastId.Rusher], hero.GlobalPosition + new Vector3(-1.2f, 0, -2.6f), Compass.South);
        StaticBody3D wall = arena.Build(hero.GlobalPosition + new Vector3(1.35f, 3, -1), new Vector3(2, 3, 0.2f));
        await arena.Pass(0.2f);
        arena.World.Aim(hero, hero.Ahead, 4).ShouldBe(seen);
        wall.Free();
        await arena.Pass(0.2f);
        arena.World.Aim(hero, hero.Ahead, 4).ShouldBe(hidden);
    }

    /// <summary>What a broken guard has cost counts as being hurt, so that it is shown.</summary>
    [Test]
    public void CountsABrokenGuardAsHurt()
    {
        arena = new Arena(TestScene, house, true);
        Foe foe = arena.Face(CastId.Bearer);
        foe.Wake(arena.World.Hero, false);
        foe.Suffer(new Hit(arena.World.Hero, 60, arena.World.Hero.Ahead, 1, true)).ShouldBe(HitResult.Landed);
        foe.SinceHurt.ShouldBe(0);
    }

    /// <summary>Whoever is struck down with his back to a wall lies before it, not half inside.</summary>
    [Test]
    public async Task FallsBeforeAWall()
    {
        arena = new Arena(TestScene, house, true);
        Foe foe = arena.Face(CastId.Thrower);
        arena.Build(foe.GlobalPosition + new Vector3(0, 3, -0.9f), new Vector3(6, 3, 0.6f));
        float wall = foe.GlobalPosition.Z - 0.6f;
        await arena.Pass(0.3f);
        foe.Suffer(new Hit(arena.World.Hero, 1000, Vector3.Forward, 9, true)).ShouldBe(HitResult.Killed);
        await arena.Pass(2.2f);

        foreach (string bone in new[] { "Head", "Hips", "LeftFoot", "RightFoot" })
        {
            foe.Figure.Joint(bone).Origin.Z.ShouldBeGreaterThan(wall - 0.1f, bone);
        }
    }

    /// <summary>A body in a gap that is narrower than it is long comes to rest, instead of being thrown to and fro between the walls.</summary>
    [Test]
    public async Task LiesStillBetweenTwoWalls()
    {
        arena = new Arena(TestScene, house, true);
        Foe foe = arena.Face(CastId.Rusher, 2.5f);

        foreach (float side in new[] { -1f, 1f })
        {
            arena.Build(foe.GlobalPosition + new Vector3(0, 3, side * 1.1f), new Vector3(8, 3, 0.6f));
        }

        await arena.Pass(0.3f);
        foe.Suffer(new Hit(arena.World.Hero, 1000, Vector3.Forward, 5, true)).ShouldBe(HitResult.Killed);
        await arena.Pass(1.8f);
        Vector3 before = foe.GlobalPosition;
        float moved = 0;
        double end = arena.World.Clock.Now + 0.5;
        await arena.Until(() =>
        {
            moved += foe.GlobalPosition.DistanceTo(before);
            before = foe.GlobalPosition;
            return arena.World.Clock.Now > end;
        }, 10);
        moved.ShouldBeLessThan(0.1f);
    }

    private async Task<float> Speed(Intent how)
    {
        Hero hero = arena.World.Hero;
        hero.Put(new Vector3(0, 0.1f, -8), Compass.North);
        arena.Pilot.Held = how with { Move = Vector3.Forward };
        await arena.Pass(0.6f);
        float speed = hero.Pace;
        arena.Pilot.Held = new Intent();
        await arena.Pass(0.4f);
        return speed;
    }

    private async Task<float> Leap()
    {
        await arena.Pass(0.4f);
        float ground = arena.World.Hero.GlobalPosition.Y;
        float top = 0;
        arena.Pilot.Tap(new Intent { Jump = true, IsJumpHeld = true });
        arena.Pilot.Held = new Intent { IsJumpHeld = true };
        await arena.Until(() =>
        {
            top = MathF.Max(top, arena.World.Hero.GlobalPosition.Y - ground);
            return false;
        }, 1.4f);
        arena.Pilot.Held = new Intent();
        return top;
    }

    /// <summary>Steps splash in the flooded undercroft, and nowhere else.</summary>
    [Test]
    public async Task WadesThroughTheUndercroft()
    {
        arena = new Arena(TestScene, house, false, VaultArea.Undercroft);
        Hero hero = arena.World.Hero;
        List<Noise> heard = house.Sounds.Heard;
        await arena.Pass(0.3f);
        heard.Clear();
        arena.Pilot.Held = new Intent { Move = Vector3.Forward };
        (await arena.Until(() => heard.Contains(Noise.StepStone))).ShouldBeTrue();
        heard.ShouldNotContain(Noise.StepWater);
        hero.Put(new Vector3(0, -34, -228), Compass.North);
        await arena.Pass(0.1f);
        heard.Clear();
        (await arena.Until(() => heard.Contains(Noise.StepWater))).ShouldBeTrue();
        heard.ShouldNotContain(Noise.StepStone);
    }

    /// <summary>A shield that was broken just before a scene began is up again when the fight goes on.</summary>
    [Test]
    public void RaisesTheShieldAfterAScene()
    {
        arena = new Arena(TestScene, house, true);
        Foe foe = arena.Face(CastId.Bearer);
        foe.Wake(arena.World.Hero, false);
        Vector3 way = arena.World.Hero.Ahead;
        foe.Suffer(new Hit(arena.World.Hero, 10, way, 1, true)).ShouldBe(HitResult.Landed);
        foe.Calmly();
        foe.Wake(arena.World.Hero, false);
        foe.Suffer(new Hit(arena.World.Hero, 10, way, 1)).ShouldBe(HitResult.Blocked);
    }

    private bool IsWatching(Actor who, Actor whom)
        => who.Figure.Watched is { } place && place.DistanceTo(whom.Figure.HeadPlace) < 0.3f;
}
