namespace Markwardt.KingdomAction;

/// <summary>Tests what the command line asks for.</summary>
/// <param name="testScene">The scene the tests run in.</param>
internal sealed class LaunchOptionsTests(Node testScene) : TestClass(testScene)
{
    /// <summary>Without options nothing is asked for.</summary>
    [Test]
    public void AsksForNothingByDefault()
    {
        LaunchOptions options = new([]);
        options.Auto.ShouldBeNull();
        options.Point.ShouldBeNull();
        options.Only.ShouldBeNull();
        options.Seconds.ShouldBeNull();
        options.Pace.ShouldBe(1);
        options.Places.ShouldBeEmpty();
    }

    /// <summary>Everything that can be asked for is read, and the last of two counts.</summary>
    [Test]
    public void ReadsEverything()
    {
        LaunchOptions options = new(["stray", "--auto=look", "--point=relic", "--only=Before", "--pace=2", "--pace=1.5", "--seconds=20", "--out=/tmp/x", "--at=1,2,3,90;4,5,6,-90"]);
        options.Auto.ShouldBe("look");
        options.Point.ShouldBe(StoryPoint.Relic);
        options.Only.ShouldBe("Before");
        options.Pace.ShouldBe(1.5f);
        options.Seconds.ShouldBe(20);
        options.Out.ShouldBe("/tmp/x");
        options.Places.Count.ShouldBe(2);
        options.Places[1].Place.ShouldBe(new Vector3(4, 5, 6));
        options.Places[0].Yaw.ShouldBe(MathF.PI / 2, 0.0001f);
    }

    /// <summary>A safe point that does not exist is none.</summary>
    [Test]
    public void KnowsOnlyRealSafePoints()
    {
        new LaunchOptions(["--point=Nowhere"]).Point.ShouldBeNull();
        new LaunchOptions(["--point=77"]).Point.ShouldBeNull();
    }
}
