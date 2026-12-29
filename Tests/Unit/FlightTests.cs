namespace Markwardt.MaximumMight;

/// <summary>Tests the lines along which somebody leaps, climbs or falls.</summary>
/// <param name="testScene">The scene the tests run in.</param>
internal sealed class FlightTests(Node testScene) : TestClass(testScene)
{
    /// <summary>A leap begins and ends where it should, and rises exactly as far above the higher end as it was told to.</summary>
    [Test]
    public void LeapsInAnArc()
    {
        Vector3 from = new(1, -36, 2);
        Flight leap = new(new Vector3(5, -35, 2), 1) { Height = 1.5f };
        leap.At(from, 0).DistanceTo(from).ShouldBeLessThan(0.001f);
        leap.At(from, 1).DistanceTo(leap.Goal).ShouldBeLessThan(0.001f);
        Enumerable.Range(0, 1001).Max(part => leap.At(from, part / 1000f).Y).ShouldBe(-33.5f, 0.01f);
    }

    /// <summary>A fall gets faster all the way down.</summary>
    [Test]
    public void FallsFasterAndFaster()
    {
        Vector3 from = new(0, 0, 0);
        Flight fall = new(new Vector3(0, -20, 0), 1);
        fall.At(from, 0.5f).Y.ShouldBe(-5, 0.01f);
        fall.At(from, 1).Y.ShouldBe(-20, 0.01f);
    }

    /// <summary>A climb goes up as fast at its end as at its beginning, and whoever stays on one height does not leave it.</summary>
    [Test]
    public void ClimbsSteadily()
    {
        new Flight(new Vector3(0, 4, 0), 2) { IsSteady = true }.At(Vector3.Zero, 0.25f).Y.ShouldBe(1, 0.001f);
        new Flight(new Vector3(3, 0, 0), 1).At(Vector3.Zero, 0.5f).ShouldBe(new Vector3(1.5f, 0, 0));
    }
}
