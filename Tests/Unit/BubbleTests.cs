namespace Markwardt.MaximumMight;

/// <summary>Tests where speech bubbles sit and how their text is broken.</summary>
/// <param name="testScene">The scene the tests run in.</param>
internal sealed class BubbleTests(Node testScene) : TestClass(testScene)
{
    private readonly Rect2 room = new(20, 20, 1560, 860);
    private readonly Vector2 size = new(320, 90);

    /// <summary>A bubble is whole in the picture and off the face it belongs to, wherever that is.</summary>
    [Test]
    public void SitsInThePictureAndOffTheFace()
    {
        for (float x = 60; x < 1600; x += 170)
        {
            for (float y = 60; y < 900; y += 120)
            {
                BubbleAnchor anchor = new(new Vector2(x, y), 40, true);
                Rect2 found = new BubbleSeat().Find(size, anchor, [], room, 0.016f);
                room.Grow(0.01f).Encloses(found).ShouldBeTrue();
                found.Intersects(anchor.Face).ShouldBeFalse($"{x}, {y}");
            }
        }
    }

    /// <summary>A press writes the rest at once, the next one goes on, and a voice never rattles, however quickly it is written.</summary>
    [Test]
    public void IsWrittenAndHastened()
    {
        UiKit ui = new();
        string text = "The pilgrims slept down there, before they dared to knock on a door like this one.";

        foreach (float letters in new[] { 26f, 48, 96, 100000 })
        {
            Bubble bubble = new(null!, "Jory", text, BubbleShape.Speech, letters, ui);
            int voices = 0;
            float seconds = 0;

            for (; !bubble.IsWritten; seconds += 0.01f)
            {
                bubble.Advance(0.01f);
                voices += bubble.HasVoice ? 1 : 0;
            }

            seconds.ShouldBe(text.Length / letters, 0.05f);
            voices.ShouldBeLessThanOrEqualTo(1 + (int)(seconds * 14.5f));
            bubble.IsOver.ShouldBeFalse();
            bubble.Hasten();
            bubble.IsOver.ShouldBeTrue();
            bubble = new Bubble(null!, "Jory", text, BubbleShape.Speech, letters, ui);
            bubble.Hasten();
            bubble.IsWritten.ShouldBeTrue();
            bubble.IsOver.ShouldBeFalse();
        }
    }

    /// <summary>A shout is on a face for as long as it is written, and for a moment at least, however quickly that is. Nothing else is.</summary>
    [Test]
    public void IsShoutedForAMoment()
    {
        UiKit ui = new();

        foreach ((float letters, float least, float most) in new[] { (10f, 1.9f, 2.2f), (100000f, 1, 1.2f) })
        {
            Bubble bubble = new(null!, "Wat", "Come on, lad! Hurry!", BubbleShape.Shout, letters, ui);
            float seconds = 0;

            for (; bubble.IsShouted && seconds < 9; seconds += 0.01f)
            {
                bubble.Advance(0.01f);
            }

            seconds.ShouldBeInRange(least, most);
            bubble.IsOver.ShouldBeFalse();
        }

        new Bubble(null!, "Wat", "No.", BubbleShape.Remark, 48, ui).IsShouted.ShouldBeFalse();
    }

    /// <summary>The longest name a hero can have fits on the bubble of the shortest word.</summary>
    [Test]
    public void CarriesLongNames()
    {
        UiKit ui = new();
        string name = new('W', new CampaignRules().LongestName);
        float wide = ui.Title.GetStringSize(name, HorizontalAlignment.Left, -1, 21).X;
        new Bubble(null!, name, "No.", BubbleShape.Speech, 48, ui).Size.X.ShouldBeGreaterThan(wide + 40);
        new Bubble(null!, "Hob", "No.", BubbleShape.Speech, 48, ui).Size.X.ShouldBeLessThan(200);
    }

    /// <summary>Larger letters make a larger bubble with the same lines, and the text told in a scene still takes two lines at most, which its bar has room for.</summary>
    [Test]
    public void GrowsWithItsLetters()
    {
        Playhouse house = new();
        string text = "The pilgrims slept down there, before they dared to knock on a door like this one.";
        string told = "And me? I'm Bartholomew. Just a soldier. I'm no captain, and I'm definitely no hero. On a good day, I'm decent with a sword.";
        using BarsPanel bars = new(house.Kit);
        Bubble usual = new(null!, "Jory", text, BubbleShape.Speech, 48, house.Kit.Ui);

        foreach (float scale in new[] { 1, 1.25f, 1.5f })
        {
            Bubble large = new(null!, "Jory", text, BubbleShape.Speech, 48, house.Kit.Ui, scale);
            large.Lines.Count.ShouldBe(usual.Lines.Count);
            (large.Size / usual.Size).X.ShouldBe(scale, 0.06f);
            (large.Size / usual.Size).Y.ShouldBe(scale, 0.06f);
            house.Settings.TextSize = scale;
            bars.Flow.Break(told).Count.ShouldBe(2);
            bars.Flow.Break(told).ShouldAllBe(line => bars.Flow.WidthOf(line) < 1400);
        }
    }

    /// <summary>A mouth moves for as long as it takes to say the words, also where they are written all at once, and rests once somebody has gone on.</summary>
    [Test]
    public void IsSaidNoFasterThanItCanBe()
    {
        string text = "The pilgrims slept down there, before they dared to knock on a door like this one.";

        foreach ((float letters, float pace) in new[] { (26f, 26f), (48, 48), (96, 48), (100000, 48) })
        {
            Bubble bubble = new(null!, "Jory", text, BubbleShape.Speech, letters, new UiKit());
            float seconds = 0;

            for (; !bubble.IsSaid; seconds += 0.01f)
            {
                bubble.Advance(0.01f);
            }

            seconds.ShouldBe(text.Length / pace, 0.05f);
            bubble = new Bubble(null!, "Jory", text, BubbleShape.Speech, letters, new UiKit());
            bubble.Hasten();
            bubble.IsSaid.ShouldBeTrue();
        }
    }

    /// <summary>A bubble keeps off the faces of others when there is room elsewhere.</summary>
    [Test]
    public void KeepsOffOtherFaces()
    {
        BubbleAnchor anchor = new(new Vector2(800, 450), 40, true);
        Rect2 first = new BubbleSeat().Find(size, anchor, [], room, 0.016f);
        Rect2 other = new(first.GetCenter() - new Vector2(40, 40), new Vector2(80, 80));
        new BubbleSeat().Find(size, anchor, [other], room, 0.016f).Intersects(other).ShouldBeFalse();
    }

    /// <summary>A bubble stays on its side while the face drifts, and never slides across it when it has to change over.</summary>
    [Test]
    public void StaysOffTheFaceWhileItDrifts()
    {
        BubbleSeat seat = new();

        for (float x = 700; x < 1500; x += 4)
        {
            BubbleAnchor anchor = new(new Vector2(x, 300), 70, true);
            Rect2 found = seat.Find(new Vector2(510, 140), anchor, [], room, 0.016f);
            Rect2 both = found.Intersection(anchor.Face);
            (both.Area / anchor.Face.Area).ShouldBeLessThan(0.12f, $"{x}");
        }
    }

    /// <summary>Lines fit the width, lose no word, and are of about the same length.</summary>
    [Test]
    public void BreaksTextIntoEvenLines()
    {
        TextFlow flow = new(ResourceLoader.Load<Font>("res://Assets/Interface/Fonts/AlegreyaSans-Medium.ttf"), 24, 340);
        string text = "The pilgrims slept down there, before they dared to knock on a door like this one.";
        IReadOnlyList<string> lines = flow.Break(text);
        string.Join(' ', lines).ShouldBe(text);
        lines.Count.ShouldBeGreaterThan(1);
        lines.ShouldAllBe(line => flow.WidthOf(line) <= 340);
        flow.WidthOf(lines[^1]).ShouldBeGreaterThan(flow.WidthOf(lines[0]) * 0.4f);
        flow.Break("Jory.").ShouldBe(["Jory."]);
    }
}
