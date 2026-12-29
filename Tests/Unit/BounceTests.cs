namespace Markwardt.KingdomAction;

/// <summary>Tests the spring of what bounces.</summary>
/// <param name="testScene">The scene the tests run in.</param>
internal sealed class BounceTests(Node testScene) : TestClass(testScene)
{
    private readonly float step = 1f / 60;

    /// <summary>A jump of the place leaves the weight behind, after which it swings past and comes to rest.</summary>
    [Test]
    public void LagsSwingsPastAndRests()
    {
        Bounce bounce = new(2.5f, 0.25f, 0.03f);
        bounce.Follow(Vector3.Zero, step);
        Vector3 up = Vector3.Up * 0.02f;

        bounce.Follow(up, step).Y.ShouldBeLessThan(0);
        Enumerable.Range(0, 60).Select(_ => bounce.Follow(up, step).Y).Max().ShouldBeGreaterThan(0.001f);
        Enumerable.Range(0, 180).Select(_ => bounce.Follow(up, step).Length()).Last().ShouldBeLessThan(0.0005f);
    }

    /// <summary>Whoever goes on steadily carries the weight along without it hanging back.</summary>
    [Test]
    public void KeepsUpWithASteadyWay()
    {
        Bounce bounce = new(2.5f, 0.25f, 0.03f);
        Enumerable.Range(0, 240).Select(frame => bounce.Follow(Vector3.Right * (frame * step * 6), step).Length()).Last().ShouldBeLessThan(0.001f);
    }

    /// <summary>However hard it is shaken, the weight stays within its reach, and a leap takes it along.</summary>
    [Test]
    public void StaysWithinReach()
    {
        Bounce bounce = new(2.5f, 0.1f, 0.03f);
        Enumerable.Range(0, 120).Select(frame => bounce.Follow(Vector3.Up * (frame % 20 < 10 ? 0 : 0.3f), step).Length()).Max().ShouldBeLessThanOrEqualTo(0.0301f);
        bounce.Follow(Vector3.Right * 40, step).ShouldBe(Vector3.Zero);
    }
}
