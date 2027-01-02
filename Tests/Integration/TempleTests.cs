namespace Markwardt.MaximumMight;

/// <summary>Tests that nobody gets out of the way of the story, or stuck in the temple.</summary>
/// <param name="testScene">The scene the tests run in.</param>
internal sealed class TempleTests(Node testScene) : TestClass(testScene)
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
        Engine.TimeScale = 2;
    }

    /// <summary>Leaves everything as it was found.</summary>
    [CleanupAll]
    public void CleanupAll()
    {
        Input.ActionRelease(house.Keys.Next);
        Engine.TimeScale = 1;
        veil.QueueFree();
    }

    /// <summary>There is nothing to hold on to in the stone over the masons' door, or he would climb right through the wall and leave the door whole.</summary>
    [Test]
    public void LeavesNoWayOverTheMasonsDoor()
    {
        Arena arena = new(TestScene, house, true, VaultArea.RelicChamber, VaultArea.MasonsStair);
        arena.World.Shell.Enter(VaultState.After);
        Transform3D door = arena.World.Shell.Mark("MasonsDoor");
        Vector3 way = -door.Basis.Z.Normalized();
        Vector3 aside = door.Basis.X.Normalized();
        List<Vector3> found = [];

        for (float side = -1.2f; side < 1.25f; side += 0.2f)
        {
            for (float near = 0.35f; near < 1.4f; near += 0.1f)
            {
                for (float high = 0.6f; high < 2.6f; high += 0.1f)
                {
                    Vector3 feet = door.Origin - (way * near) + (aside * side) + new Vector3(0, high, 0);

                    if (arena.World.FindLedge(feet, way, 2.42f) is not null)
                    {
                        found.Add(feet);
                    }
                }
            }
        }

        arena.Close();
        found.ShouldBeEmpty();
    }

    /// <summary>The doorway of the relic chamber belongs to the chamber and not to the masons' stair, or the hall behind it would vanish while he walks through.</summary>
    [Test]
    public void TellsTheChamberFromTheMasonsStair()
    {
        Arena arena = new(TestScene, house, true);
        VaultArea door = arena.World.Shell.AreaOf(new Vector3(33, -36, -269.05f));
        VaultArea stair = arena.World.Shell.AreaOf(new Vector3(50, -35, -318));
        arena.Close();
        door.ShouldBe(VaultArea.RelicChamber);
        stair.ShouldBe(VaultArea.MasonsStair);
    }

    /// <summary>The fires of the temple are lit once, however often it changes.</summary>
    [Test]
    public async Task LightsEveryFireOnce()
    {
        Arena arena = new(TestScene, house, true, [.. Enum.GetValues<VaultArea>().Where(area => area != VaultArea.Gatehall)]);
        Dressing dressing = new(arena.World);
        dressing.Put(VaultState.After);
        int once = Burning();
        dressing.Put(VaultState.Before);
        dressing.Put(VaultState.After);
        await arena.Pass(0.1f);
        int again = Burning();
        arena.Close();
        once.ShouldBeGreaterThan(50);
        again.ShouldBe(once);

        int Burning()
            => arena.World.FindChildren("*", nameof(Node3D), true, false).OfType<Fire>().Count();
    }

    /// <summary>Whoever looks through two doors in one line sees a room behind the second, not the sky.</summary>
    [Test]
    public void DrawsTheRoomBehindTheNext()
    {
        Arena arena = new(TestScene, house, false);
        VaultShell shell = arena.World.Shell;
        bool[] seen =
        [
            shell.IsNear(VaultArea.Carvings, VaultArea.Outside),
            shell.IsNear(VaultArea.GreatStair, VaultArea.Gatehall),
            shell.IsNear(VaultArea.Gatehall, VaultArea.GreatStair),
            shell.IsNear(VaultArea.Undercroft, VaultArea.GreatStair)
        ];
        arena.Close();
        seen.ShouldAllBe(isSeen => isSeen);
    }

    /// <summary>Whoever is caught in a gap that is too narrow to fall through and too steep to stand in is noticed.</summary>
    [Test]
    public async Task NoticesWhoeverIsWedged()
    {
        Arena arena = new(TestScene, house, false);
        World world = arena.World;
        Vector3 corner = new(0, 3, -14);
        StaticBody3D gap = new() { Position = corner, CollisionLayer = 1, CollisionMask = 0 };
        gap.AddChild(new CollisionShape3D { Shape = new BoxShape3D { Size = new Vector3(4, 2, 0.6f) }, Position = new Vector3(0, 0, -0.3f) });
        gap.AddChild(new CollisionShape3D { Shape = new BoxShape3D { Size = new Vector3(0.5f, 3, 4) }, Position = new Vector3(0.7f, -0.6f, 2) });
        Vector3[] near = [new(-1.5f, 0, 0), new(-0.5f, 0, 0), new(0.5f, 0, 0)];
        Vector3[] far = [new(-1.5f, 1.73f, 1), new(-0.5f, 1.62f, 1), new(0.5f, -0.36f, 1)];
        Vector3[] last = [new(-1.5f, 3.35f, 2), new(-0.5f, 1.2f, 2), new(0.5f, -0.73f, 2)];
        ConcavePolygonShape3D slope = new() { BackfaceCollision = true };
        slope.SetFaces([.. new[] { (near, far), (far, last) }.SelectMany(rows => new[] { 0, 1 }.SelectMany(i => new[] { rows.Item1[i], rows.Item2[i], rows.Item2[i + 1], rows.Item1[i], rows.Item2[i + 1], rows.Item1[i + 1] }))]);
        gap.AddChild(new CollisionShape3D { Shape = slope });
        world.AddChild(gap);
        bool isLost = false;
        world.Lost += () => isLost = true;
        await arena.Pass(0.7f);
        isLost.ShouldBeFalse();
        world.Hero.Put(corner + new Vector3(0.02f, 0.4f, 0.43f), Compass.South);
        (await arena.Until(() => isLost, 4)).ShouldBeTrue();
        world.Hero.IsWedged.ShouldBeTrue();
        world.Hero.Return(world.Hero.Safe);
        world.Hero.IsWedged.ShouldBeFalse();
        arena.Close();
    }

    /// <summary>Nobody gets caught between the forecourt or its steps and the slope of the mountain beside them, wherever he comes down there.</summary>
    [Test]
    public async Task LetsNobodyGetCaughtBesideTheForecourt()
    {
        Arena arena = new(TestScene, house, false, VaultArea.Outside);
        Hero hero = arena.World.Hero;
        foreach (Vector3 place in new Vector3[] { new(-13, 2.2f, 24.4f), new(-10, 2.2f, 24.4f), new(-7.5f, 2, 24.4f), new(-6.48f, 1.4f, 24.43f), new(-6.4f, 1, 25.5f), new(-6.4f, 0.8f, 26.5f), new(-6.4f, 0.5f, 27.5f), new(-6.4f, 0.4f, 28.4f) })
        {
            hero.Put(place, Compass.South);
            await arena.Pass(1.5f);
            hero.IsWedged.ShouldBeFalse($"caught at {hero.GlobalPosition} after coming down at {place}");
        }

        arena.Close();
    }

    /// <summary>A slab that has broken away bears him again as soon as it looks as if it did.</summary>
    [Test]
    public async Task TrustsASlabThatIsBack()
    {
        Arena arena = new(TestScene, house, true);
        World world = arena.World;
        Hero hero = world.Hero;
        Vector3 top = new(0, 3, -16);
        Slab slab = world.Add(new Slab(world, new Transform3D(Basis.Identity, top)));
        hero.Put(top + new Vector3(0, 0.1f, 0), Compass.North);
        (await arena.Until(() => !slab.IsThere, 4)).ShouldBeTrue();
        hero.Put(new Vector3(0, 0, -10), Compass.North);
        await arena.Pass(3.95f);
        slab.IsThere.ShouldBeFalse();
        hero.Put(top + new Vector3(0, 0.3f, 0), Compass.North);
        await arena.Pass(0.35f);
        hero.GlobalPosition.Y.ShouldBe(top.Y, 0.1f);
        slab.IsThere.ShouldBeTrue();
        arena.Close();
    }

    /// <summary>A long fall leads back to where it began, even if he reaches the bottom before the picture is black.</summary>
    [Test]
    public async Task ComesBackUpFromTheBottomOfTheShaft()
    {
        Session session = new(house.Kit, new ScriptedPilot(), house.At(StoryPoint.Shaft), [], veil);
        TestScene.AddChild(session);
        World world = session.World;
        Hero hero = world.Hero;
        await house.Until(TestScene, () => world.Clock.Now > 0.6 && !session.Stage.IsScene && hero.IsOnFloor(), 60);
        Vector3 start = hero.GlobalPosition;
        Vector3[] around = [Vector3.Zero, Vector3.Right, Vector3.Left, Vector3.Forward, Vector3.Back];
        Vector3 bottom = Enumerable.Range(0, 200)
            .Select(index => new Vector3(68 + (index % 10 * 1.2f), start.Y, -304 + (index / 10 * 0.8f)))
            .First(place => place.DistanceTo(start) > 5 && world.IsSafe(place) && around.All(aside => world.Ray(place + aside + new Vector3(0, 13, 0), place + aside + new Vector3(0, 0.6f, 0)) is null));
        hero.Put(bottom + new Vector3(0, 12, 0), Compass.South);
        (await house.Until(TestScene, () => hero.Health < 100, 20)).ShouldBeTrue();
        await house.Until(TestScene, () => hero.IsOnFloor(), 20);
        hero.GlobalPosition.DistanceTo(start).ShouldBeLessThan(1);
        session.Close();
        TestScene.RemoveChild(session);
        session.QueueFree();
    }

    /// <summary>Whoever skips the morning while the gate still falls in finds it shut behind him.</summary>
    [Test]
    public async Task ShutsTheGateBehindWhoeverSkips()
    {
        Session session = new(house.Kit, new ScriptedPilot(), house.At(StoryPoint.Dawn), [], veil);
        TestScene.AddChild(session);
        (await house.Until(TestScene, () => session.World.Clock.Now > 0.1 && session.Stage.IsScene, 20)).ShouldBeTrue();
        Input.ActionPress(house.Keys.Next);
        (await house.Until(TestScene, () => !session.Stage.IsScene, 20)).ShouldBeTrue();
        Input.ActionRelease(house.Keys.Next);
        session.World.Clock.Now.ShouldBeLessThan(2.1);
        session.Stage.Dressing.Gate.IsShut.ShouldBeTrue();
        session.Close();
        TestScene.RemoveChild(session);
        session.QueueFree();
    }
}
