namespace Markwardt.KingdomAction;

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

    /// <summary>A bubble keeps off the faces of others when there is room elsewhere.</summary>
    [Test]
    public void KeepsOffOtherFaces()
    {
        BubbleAnchor anchor = new(new Vector2(800, 450), 40, true);
        Rect2 first = new BubbleSeat().Find(size, anchor, [], room, 0.016f);
        Rect2 other = new(first.GetCenter() - new Vector2(40, 40), new Vector2(80, 80));
        new BubbleSeat().Find(size, anchor, [other], room, 0.016f).Intersects(other).ShouldBeFalse();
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
