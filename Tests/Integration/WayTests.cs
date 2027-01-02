namespace Markwardt.MaximumMight;

/// <summary>Tests that nobody gets stuck in the temple: that its ways are known, and that minions and comrades really get along them, around corners and over stairs.</summary>
/// <param name="testScene">The scene the tests run in.</param>
internal sealed class WayTests(Node testScene) : TestClass(testScene)
{
    private readonly Vector3 camp = new(-10, -8, 57);
    private readonly Vector3 stairTop = new(3, -6, -82);
    private readonly Vector3 balcony = new(9, -18, -105);
    private readonly Vector3 stairFoot = new(-4, -30, -99);
    private readonly Vector3 bridge = new(0, -30, -150);
    private readonly Vector3 water = new(-6, -34, -238);
    private readonly Vector3 bones = new(36, -34, -232);
    private readonly Vector3 relic = new(34, -36, -281);
    private Playhouse house = null!;

    /// <summary>Opens the house and hurries time.</summary>
    [SetupAll]
    public void SetupAll()
    {
        house = new Playhouse();
        Engine.TimeScale = 5;
    }

    /// <summary>Leaves time as it was found.</summary>
    [CleanupAll]
    public void CleanupAll()
        => Engine.TimeScale = 1;

    /// <summary>One can walk all the way from the camp to the relic, but not over the bridge once it is gone, nor through the rocks that bury the way to the bones.</summary>
    [Test]
    public async Task KnowsWhereOneCanWalk()
    {
        World world = Build(VaultState.Before);
        (await house.Until(TestScene, () => world.Ways.Find(camp, relic).Length > 0, 30)).ShouldBeTrue();
        world.Ways.Find(camp, bones).Length.ShouldBeGreaterThan(8);
        world.Shell.Enter(VaultArea.Causeway, VaultState.After);
        (await house.Until(TestScene, () => world.Ways.Find(stairFoot, water).Length == 0, 30)).ShouldBeTrue();
        world.Ways.Find(water, bones).Length.ShouldBeGreaterThan(0);
        world.Shell.Enter(VaultArea.Undercroft, VaultState.After);
        (await house.Until(TestScene, () => world.Ways.Find(water, bones).Length == 0, 30)).ShouldBeTrue();
        world.Ways.Find(bones, relic).Length.ShouldBeGreaterThan(0);
        Close(world);
    }

    /// <summary>A way leads around the logs at the camp, since nobody can step over one.</summary>
    [Test]
    public async Task LeadsAroundTheLogs()
    {
        World world = Build(VaultState.Before);
        (await house.Until(TestScene, () => world.Ways.Find(camp, relic).Length > 0, 30)).ShouldBeTrue();

        foreach (string log in new[] { "Log_1", "Log_2" })
        {
            Transform3D place = world.Shell.Mark(log);
            Vector3 across = place.Basis.Z.Normalized() * 1.2f;
            Vector3[] way = world.Ways.Find(place.Origin + across, place.Origin - across);
            way.Length.ShouldBeGreaterThan(2, log);
            way.Zip(way.Skip(1)).Min(leg => Geometry3D.GetClosestPointToSegment(place.Origin, leg.First, leg.Second).DistanceTo(place.Origin)).ShouldBeGreaterThan(1, log);
        }

        Close(world);
    }

    /// <summary>A minion that hunts somebody on another floor, or around a few corners, gets to him.</summary>
    [Test]
    [Timeout(600000)]
    public async Task HuntsAroundCornersAndOverStairs()
    {
        World world = Build(VaultState.Before);
        await Chase(world, camp, new Vector3(0, 0, 8));
        await Chase(world, new Vector3(3, 0, -20), new Vector3(0, -6, -60));
        await Chase(world, stairTop, balcony);
        await Chase(world, stairFoot, balcony);
        await Chase(world, balcony, stairFoot);
        await Chase(world, bridge, new Vector3(0, -34, -226));
        await Chase(world, water, bones);
        await Chase(world, bones, relic);
        Close(world);
        world = Build(VaultState.After);
        await Chase(world, new Vector3(59.2f, -35, -335.4f), new Vector3(71, -35, -319));
        await Chase(world, new Vector3(63.6f, -35, -306.6f), new Vector3(72, -35, -322));
        await Chase(world, new Vector3(53.8f, 6, -118.4f), new Vector3(66, 6, -129));
        await Chase(world, new Vector3(83, 6, -115.4f), new Vector3(66, 6, -129));
        Close(world);
    }

    /// <summary>A comrade who is sent somewhere gets there, and so does the whole squad when it is sent through the same door at once.</summary>
    [Test]
    [Timeout(600000)]
    public async Task SendsComradesAnywhere()
    {
        World world = Build(VaultState.Before);
        world.Hero.Put(new Vector3(0, 0, 8), Compass.North);
        await house.Until(TestScene, () => world.Ways.Find(camp, relic).Length > 0, 30);

        foreach ((Vector3 from, Vector3 to) in new[] { (stairTop, stairFoot), (stairFoot, stairTop), (water, bones) })
        {
            CastId[] squad = [CastId.Wat, CastId.Hob, CastId.Jory, CastId.Tam];
            Comrade[] sent = [.. squad.Select((who, index) => world.Bring(who, from + new Vector3((index % 2) - 0.5f, 0.1f, (index / 2) - 0.5f), 0))];

            for (int index = 0; index < sent.Length; index++)
            {
                // Or whoever is there first goes off to the hero while the others are still on their way.
                sent[index].IsActing = true;
                sent[index].Send(to + new Vector3((index % 2 * 1.4f) - 0.7f, 0, (index / 2 * 1.4f) - 0.7f), world.Hero.JogSpeed);
            }

            double begin = world.Clock.Now;
            bool isThere = await house.Until(TestScene, () => sent.All(who => who.Errand is null) || world.Clock.Now > begin + 60, 60);
            isThere.ShouldBeTrue();
            // Four of them crowd around one spot, and whoever is kept out by the others stops beside it.
            sent.ShouldAllBe(who => who.GlobalPosition.DistanceTo(to) < 2.5f, $"{from} to {to}: {string.Join(", ", sent.Select(who => who.GlobalPosition))}");
            sent.ToList().ForEach(world.Dismiss);
        }

        Close(world);
    }

    private World Build(VaultState state)
    {
        World world = new(house.Kit, new ScriptedPilot(), new HeroLook(), state == VaultState.After, state, house.Kit.Levels[Difficulty.Knight], Enum.GetValues<VaultArea>());
        TestScene.AddChild(world);
        world.Hero.IsKept = true;
        return world;
    }

    private void Close(World world)
    {
        TestScene.RemoveChild(world);
        world.QueueFree();
    }

    private async Task Chase(World world, Vector3 from, Vector3 to)
    {
        await house.Until(TestScene, () => world.Ways.Find(from, to).Length > 0, 30);
        float length = world.Ways.Find(from, to) is { Length: > 1 } way ? Enumerable.Range(1, way.Length - 1).Sum(index => way[index].DistanceTo(way[index - 1])) : 0;
        length.ShouldBeGreaterThan(0, $"no way from {from} to {to}");
        world.Hero.Put(to + new Vector3(0, 0.1f, 0), 0);
        world.Camera.Settle(0);
        Foe foe = world.Bring(world.Kinds[CastId.Rusher], from + new Vector3(0, 0.1f, 0), 0);
        foe.IsTame = true;
        foe.Wake(world.Hero, false);
        double begin = world.Clock.Now;
        bool isThere = await house.Until(TestScene, () => foe.GlobalPosition.DistanceTo(world.Hero.GlobalPosition) < 6.5f, 60);
        isThere.ShouldBeTrue($"from {from} to {to}, now at {foe.GlobalPosition}");

        // Without standing about on the way.
        (world.Clock.Now - begin).ShouldBeLessThan((length / foe.Kind.Speed * 1.35f) + 2, $"from {from} to {to}");
        world.Dismiss(foe);
    }
}
