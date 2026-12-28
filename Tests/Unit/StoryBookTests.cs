namespace Markwardt.KingdomAction;

/// <summary>Tests the order of the story.</summary>
/// <param name="testScene">The scene the tests run in.</param>
internal sealed class StoryBookTests(Node testScene) : TestClass(testScene)
{
    private readonly StoryBook book = new();

    /// <summary>Every safe point has exactly one part of the story, in order, and a name.</summary>
    [Test]
    public void TellsEverySafePointOnceAndInOrder()
    {
        book.Beats.Select(beat => beat.Point).ShouldBe(Enum.GetValues<StoryPoint>());
        PlaceNames names = new();
        Enum.GetValues<StoryPoint>().Select(point => names[point]).ShouldBeUnique();
    }

    /// <summary>A campaign goes on where it was left, and at the last part when it is over.</summary>
    [Test]
    public void GoesOnFromASafePoint()
    {
        book.From(StoryPoint.Carvings).First().Point.ShouldBe(StoryPoint.Carvings);
        book.From((StoryPoint)9999).Single().Point.ShouldBe(StoryPoint.Camp);
    }

    /// <summary>The hero is changed at the relic, and the temple falls from then on.</summary>
    [Test]
    public void ChangesTheHeroAtTheRelic()
    {
        foreach (IBeat beat in book.Beats)
        {
            bool isAfter = beat.Point > StoryPoint.Relic;
            beat.Setting.IsChampion.ShouldBe(isAfter, beat.Point.ToString());
            beat.Setting.State.ShouldBe(isAfter ? VaultState.After : VaultState.Before, beat.Point.ToString());
        }
    }
}
