namespace Markwardt.MaximumMight;

/// <summary>Tests the way the squad follows the hero on.</summary>
/// <param name="testScene">The scene the tests run in.</param>
internal sealed class TroddenTests(Node testScene) : TestClass(testScene)
{
    /// <summary>Whoever follows goes around the corner the hero went around, not across it.</summary>
    [Test]
    public void LeadsAroundCorners()
    {
        Trodden way = new();
        way.Begin(Vector3.Zero, Vector3.Right);

        for (float far = 0; far <= 6; far += 0.02f)
        {
            way.Add(new Vector3(far, 0, 0));
        }

        for (float far = 0; far <= 4; far += 0.02f)
        {
            way.Add(new Vector3(6, 0, far));
        }

        (Vector3 place, Vector3 along) = way.Behind(7);
        place.Z.ShouldBe(0, 0.5f);
        place.X.ShouldBe(3, 0.8f);
        along.Dot(Vector3.Right).ShouldBeGreaterThan(0.9f);
    }

    /// <summary>There is a way behind the hero before he has taken a step.</summary>
    [Test]
    public void BeginsBehindTheHero()
    {
        Trodden way = new();
        way.Behind(3).Along.IsNormalized().ShouldBeTrue();
        way.Begin(new Vector3(0, 0, 10), Vector3.Forward);
        way.Behind(4).Place.ShouldBe(new Vector3(0, 0, 14));
    }

    /// <summary>The place behind somebody who goes evenly goes on as evenly, so that whoever follows does not hurry and wait in turns.</summary>
    [Test]
    public void LeadsEvenly()
    {
        Trodden way = new();
        way.Begin(Vector3.Zero, Vector3.Right);
        float before = way.Behind(2).Place.X;

        for (int step = 1; step < 200; step++)
        {
            way.Add(new Vector3(step * 0.03f, 0, 0));
            float now = way.Behind(2).Place.X;
            (now - before).ShouldBe(0.03f, 0.005f);
            before = now;
        }
    }
}
