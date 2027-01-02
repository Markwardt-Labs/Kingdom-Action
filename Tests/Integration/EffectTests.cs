namespace Markwardt.MaximumMight;

/// <summary>Tests what flies, flashes and hangs in the air in a fight.</summary>
/// <param name="testScene">The scene the tests run in.</param>
internal sealed class EffectTests(Node testScene) : TestClass(testScene)
{
    private Playhouse house = null!;

    /// <summary>Opens the house.</summary>
    [SetupAll]
    public void Setup()
        => house = new Playhouse();

    /// <summary>A blade that is drawn back leaves nothing behind, and one that is swung begins where it turned.</summary>
    [Test]
    public void LeavesATrailOnlyOfTheSwing()
    {
        Arena arena = new(TestScene, house, true);
        BladeTrail trail = new(arena.World.Hero.Figure, Colors.White);
        float step = 1 / 60f;
        float turn = 0;

        for (int index = 0; index < 6; index++)
        {
            turn -= 0.05f;
            trail.Follow(Vector3.Zero, Vector3.Forward.Rotated(Vector3.Up, turn), step);
        }

        int drawn = trail.Length;

        for (int index = 0; index < 4; index++)
        {
            turn -= 0.3f;
            trail.Follow(Vector3.Zero, Vector3.Forward.Rotated(Vector3.Up, turn), step);
        }

        int fast = trail.Length;
        trail.Follow(Vector3.Zero, Vector3.Forward.Rotated(Vector3.Up, turn + 0.3f), step);
        int turned = trail.Length;
        trail.Free();
        arena.Close();
        drawn.ShouldBe(1);
        fast.ShouldBe(5);
        turned.ShouldBe(2);
    }

    /// <summary>Where the story slows time down, sparks and explosions slow down with everything else.</summary>
    /// <returns>A task that ends with the test.</returns>
    [Test]
    public async Task SlowsWhatFlies()
    {
        Arena arena = new(TestScene, house, true);
        Blast blast = arena.World.Add(new Blast(arena.World, new Vector3(0, 1, -20)));
        arena.World.Effects.Play(Burst.Sparks, new Vector3(0, 1, -12), Vector3.Up);
        arena.World.Pace = 0.25f;
        await arena.Pass(0.1f);
        arena.World.Effects.Play(Burst.Chips, new Vector3(0, 1, -12), Vector3.Up);
        double[] paces = [.. blast.GetChildren().Concat(arena.World.Effects.GetChildren()).OfType<GpuParticles3D>().Select(each => each.SpeedScale)];
        arena.Close();
        paces.Length.ShouldBeGreaterThan(3);
        paces.ShouldAllBe(pace => pace == 0.25);
    }

    /// <summary>What the shaders move goes by the time of the world: slow when that is slow, and not at all in a pause.</summary>
    /// <returns>A task that ends with the test.</returns>
    [Test]
    public async Task MovesTheShadersWithTheWorld()
    {
        Arena arena = new(TestScene, house, true);
        World world = arena.World;
        Fire fire = world.Add(world.Fires.Light(FireKind.Torch));
        world.Pace = 0.25f;
        await arena.Pass(0.1f);
        (double clock, double shaders) = (world.Clock.Now, world.Sky.Seconds);
        await arena.Pass(0.5f);
        double share = (world.Sky.Seconds - shaders) / (world.Clock.Now - clock);
        double sparks = fire.GetChildren().OfType<GpuParticles3D>().Single().SpeedScale;
        TestScene.GetTree().Paused = true;
        double before = world.Sky.Seconds;
        await house.Until(TestScene, () => false, 0.3f);
        double after = world.Sky.Seconds;
        TestScene.GetTree().Paused = false;
        arena.Close();
        share.ShouldBe(1, 0.15);
        sparks.ShouldBe(0.25);
        after.ShouldBe(before);
    }

    /// <summary>No shader moves by the clock of the engine, which does not stand still with the world.</summary>
    [Test]
    public void KeepsShadersOffTheClockOfTheEngine()
    {
        string folder = "res://Shaders/";
        string[] files = [.. DirAccess.GetFilesAt(folder).Where(file => file.EndsWith(".gdshader", StringComparison.Ordinal) || file.EndsWith(".gdshaderinc", StringComparison.Ordinal))];
        files.ShouldNotBeEmpty();
        files.Where(file => FileAccess.GetFileAsString(folder + file).Split([.. " \t\n*+-/(),;"]).Contains("TIME")).ShouldBeEmpty();
        Godot.ProjectSettings.HasSetting("shader_globals/world_time").ShouldBeTrue();
    }

    /// <summary>A heavy blow makes one ring, however many it hits. It lies along the slope of the ground, and there is none where there is no ground.</summary>
    /// <returns>A task that ends with the test.</returns>
    [Test]
    public async Task LaysRingsOnTheGround()
    {
        Arena arena = new(TestScene, house, true);
        World world = arena.World;
        Foe[] foes = [.. new[] { -0.8f, 0, 0.8f }.Select(aside => world.Bring(world.Kinds[CastId.Rusher], world.Hero.GlobalPosition + (world.Hero.Ahead * 1.4f) + new Vector3(aside, 0, 0), Compass.South))];
        Array.ForEach(foes, foe => foe.IsTame = true);
        StaticBody3D slope = arena.Build(new Vector3(60, 0, 0), new Vector3(8, 0.5f, 8));
        slope.Rotation = new Vector3(0.4f, 0, 0);
        await arena.Pass(0.2f);
        int struck = world.Strike(world.Hero, new Blow("", [0], 1) { Reach = 4, Arc = 360, IsHeavy = true });
        int after = Rings().Length;
        world.Shock(slope.GlobalPosition + new Vector3(0, 0.3f, 0), 4, Colors.White, 5);
        MeshInstance3D[] laid = Rings();
        world.Shock(new Vector3(90, 0, 0), 4, Colors.White, 5);
        int last = Rings().Length;
        float lean = laid[^1].Basis.Y.Normalized().Dot(slope.Basis.Y);
        arena.Close();
        struck.ShouldBe(3);
        after.ShouldBe(1);
        laid.Length.ShouldBe(2);
        lean.ShouldBe(1, 0.001f);
        last.ShouldBe(2);

        MeshInstance3D[] Rings()
            => [.. world.Effects.GetChildren().OfType<MeshInstance3D>().Where(ring => ring.Mesh is BoxMesh)];
    }

    /// <summary>The powder throws everybody away from it, but no two alike.</summary>
    /// <returns>A task that ends with the test.</returns>
    [Test]
    public async Task ThrowsEverybodyAnotherWay()
    {
        Arena arena = new(TestScene, house, false);
        World world = arena.World;
        PowderKeg keg = world.Add(new PowderKeg(world, new Vector3(0, 0, -6)));
        Foe[] foes = [.. Enumerable.Range(0, 6).Select(index => world.Bring(world.Kinds[CastId.Rusher], new Vector3((index * 0.7f) - 1.75f, 0, -9), Compass.North))];
        Array.ForEach(foes, foe => foe.IsTame = true);
        await arena.Pass(0.1f);
        Vector3[] starts = [.. foes.Select(foe => foe.GlobalPosition)];
        keg.Burst();
        await arena.Pass(0.5f);
        Vector3[] ways = [.. foes.Select((foe, index) => foe.GlobalPosition - starts[index])];
        float[] leans = [.. foes.Select(foe => foe.Figure.Basis.Y.Normalized().Y)];
        arena.Close();
        ways.ShouldAllBe(way => way.Z < 0);
        (ways.Max(way => way.Y) - ways.Min(way => way.Y)).ShouldBeGreaterThan(0.5f);
        leans.Max().ShouldBeLessThan(0.999f);
        (leans.Max() - leans.Min()).ShouldBeGreaterThan(0.1f);
    }
}
