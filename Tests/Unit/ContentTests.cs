namespace Markwardt.MaximumMight;

/// <summary>Tests the books the game is filled from.</summary>
/// <param name="testScene">The scene the tests run in.</param>
internal sealed class ContentTests(Node testScene) : TestClass(testScene)
{
    private readonly CastBook cast = new();

    /// <summary>Everybody is in the book once, and the hall of heroes can say something about each.</summary>
    [Test]
    public void KnowsEverybody()
    {
        cast.All.Select(member => member.Id).ShouldBe(Enum.GetValues<CastId>().Where(id => id != CastId.None), true);
        cast.All.ShouldAllBe(member => member.Name.Length > 0 && member.Title.Length > 0 && member.About.Length > 0);
        cast.All.Select(member => member.File).ShouldBeUnique();
        cast.All.Where(member => member.Group == CastGroup.Companions && member.Id != CastId.Tiger).ShouldAllBe(member => member.Greeting.Length > 0);
    }

    /// <summary>The difficulties differ in the way their names promise.</summary>
    [Test]
    public void OrdersDifficulties()
    {
        DifficultyBook book = new();
        DifficultyRules[] rules = [.. Enum.GetValues<Difficulty>().Select(level => book[level])];
        rules.Select(rule => rule.Harm).ShouldBeInOrder();
        rules.Select(rule => rule.Attackers).ShouldBeInOrder();
        rules.Select(rule => rule.Warning).ShouldBeInOrder(SortDirection.Descending);
    }

    /// <summary>A name that is picked is a new one, and fits.</summary>
    [Test]
    public void PicksAnotherName()
    {
        NameBook names = new();
        CampaignRules rules = new();
        Random dice = new(4);

        for (int index = 0; index < 60; index++)
        {
            string name = names.Pick(dice, "Alden");
            name.ShouldNotBe("Alden");
            rules.Clean(name).ShouldBe(name);
        }
    }

    /// <summary>The colors the hero starts with exist.</summary>
    [Test]
    public void HasTheUsualColors()
    {
        Palette palette = new();
        HeroLook look = new();
        look.Skin.ShouldBeInRange(0, palette.Skins.Count - 1);
        look.Hair.ShouldBeInRange(0, palette.Hairs.Count - 1);
        look.Eyes.ShouldBeInRange(0, palette.Eyes.Count - 1);
        palette.Skins.Concat(palette.Hairs).Concat(palette.Eyes).ShouldAllBe(swatch => swatch.Name.Length > 0);
    }

    /// <summary>Clips are named for people.</summary>
    [Test]
    public void NamesClips()
    {
        ClipBook clips = new();
        clips.Title("SitTalk").ShouldBe("Sit talk");
        clips.Title("Attack2").ShouldBe("Attack 2");
        clips.Title("Heavy2").ShouldBe("Heavy finisher");
        clips.IsLoop("Walk").ShouldBeTrue();
        clips.IsLoop("Heavy1").ShouldBeFalse();
        clips.IsBare("Sit").ShouldBeTrue();
        clips.IsBare("Ready").ShouldBeFalse();
    }

    /// <summary>Lengths of time are written in words.</summary>
    [Test]
    public void WritesTimes()
    {
        SpanText span = new();
        span.Long(-4).ShouldBe("0 min");
        span.Long(125).ShouldBe("2 min");
        span.Long(3900).ShouldBe("1 h 5 min");
    }
}
