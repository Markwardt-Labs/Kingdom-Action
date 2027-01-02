namespace Markwardt.MaximumMight;

/// <summary>Tests how campaigns are named and written down.</summary>
/// <param name="testScene">The scene the tests run in.</param>
internal sealed class CampaignTests(Node testScene) : TestClass(testScene)
{
    private readonly CampaignRules rules = new();
    private readonly CampaignText text = new();

    /// <summary>A name keeps what belongs in one and nothing else.</summary>
    [Test]
    public void CleansNames()
    {
        rules.Clean("  Alden  the   Bold ").ShouldBe("Alden the Bold");
        rules.Clean("D'Arcy-Hale").ShouldBe("D'Arcy-Hale");
        rules.Clean("[b]Ed\n{0}").ShouldBe("bEd0");
        rules.Clean("Ünal").ShouldBe("Ünal");
        rules.Clean("กิตติ").ShouldBe("กิตติ");
        rules.Clean(" \t ").ShouldBeEmpty();
        rules.Clean("Al\uFFFEden\uFDD0").ShouldBe("Alden");
        rules.Clean(new string('a', 60)).Length.ShouldBe(rules.LongestName);
    }

    /// <summary>What is read is what was written.</summary>
    [Test]
    public void KeepsEverything()
    {
        Campaign campaign = new()
        {
            Name = "Maren",
            Look = new HeroLook(5, 3, 8),
            Difficulty = Difficulty.Warlord,
            Point = StoryPoint.Shaft,
            Seconds = 1234.5,
            Falls = 3,
            Saved = DateTimeOffset.UnixEpoch,
            Turn = 12
        };
        text.Read(text.Write(campaign), rules).ShouldBe(campaign);
    }

    /// <summary>What was tampered with or written by another version is brought back into bounds.</summary>
    [Test]
    public void RepairsWhatIsOutOfBounds()
    {
        Campaign read = text.Read("""{"name":" \n ","look":{"skin":1},"point":72,"difficulty":9,"seconds":-5,"falls":-2,"turn":-8}""", rules)!;
        read.Name.ShouldBe("Soldier");
        read.Look.Skin.ShouldBe(1);
        read.Point.ShouldBe(StoryPoint.Reborn);
        read.Difficulty.ShouldBe(Difficulty.Knight);
        read.Seconds.ShouldBe(0);
        read.Falls.ShouldBe(0);
        read.Turn.ShouldBe(0);
    }

    /// <summary>Of campaigns from before they were numbered, the one with the last date counts as the latest. Any number counts more than a date.</summary>
    [Test]
    public void FindsTheLatest()
    {
        Campaign old = new() { Name = "Alden", Look = new HeroLook(), Saved = DateTimeOffset.UnixEpoch };
        (int Slot, Campaign Campaign)[] kept = [(0, old), (1, old with { Saved = DateTimeOffset.UnixEpoch.AddDays(2) }), (2, old with { Saved = DateTimeOffset.UnixEpoch.AddDays(1) })];
        kept.Latest.ShouldBe(1);
        kept.NextTurn.ShouldBe(1);
        kept[0].Campaign = old with { Turn = 1 };
        kept.Latest.ShouldBe(0);
        kept.NextTurn.ShouldBe(2);
        Array.Empty<(int, Campaign)>().Latest.ShouldBeNull();
    }

    /// <summary>Safe points are written as numbers, and the names of older campaigns are still read.</summary>
    [Test]
    public void WritesSafePointsAsNumbers()
    {
        text.Write(new Campaign { Name = "Alden", Look = new HeroLook(), Point = StoryPoint.Shaft }).ShouldContain("\"point\": 114");
        text.Read("{\"name\":\"Alden\",\"look\":{},\"point\":\"holdingTheLine\"}", rules)!.Point.ShouldBe(StoryPoint.HoldingTheLine);
        text.Read("{\"name\":\"Alden\",\"look\":{},\"point\":900}", rules)!.Point.ShouldBe(StoryPoint.Camp);
        text.Read("{\"name\":\"Alden\",\"look\":{},\"point\":\"city\"}", rules).ShouldBeNull();
    }

    /// <summary>What is no campaign is none.</summary>
    [Test]
    public void ReadsNothingFromRubbish()
    {
        text.Read("", rules).ShouldBeNull();
        text.Read("{", rules).ShouldBeNull();
        text.Read("null", rules).ShouldBeNull();
        text.Read("{\"name\":\"Alden\"}", rules).ShouldBeNull();
    }
}
