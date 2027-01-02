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
}
