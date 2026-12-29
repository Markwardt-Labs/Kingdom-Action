namespace Markwardt.MaximumMight;

/// <summary>Tests that the grass outside the temple is there, and that the player's settings thin it.</summary>
/// <param name="testScene">The scene the tests run in.</param>
internal sealed class MeadowTests(Node testScene) : TestClass(testScene)
{
    private Playhouse house = null!;
    private Node3D model = null!;
    private Meadow meadow = null!;

    /// <summary>Lets the meadow grow.</summary>
    [Setup]
    public void Setup()
    {
        house = new Playhouse();
        model = house.Kit.Scenery.Make(house.Kit.Scenery.PathOf(VaultArea.Outside))!;
        Meadow.IsIn(model).ShouldBeTrue();
        meadow = new Meadow(model, house.Kit.Graphics);
        TestScene.AddChild(meadow);
    }

    /// <summary>Takes it away.</summary>
    [Cleanup]
    public void Cleanup()
    {
        meadow.Free();
        model.Free();
    }

    /// <summary>Every mark in the model becomes a plant, and none of the marks is left over to be drawn itself.</summary>
    [Test]
    public void GrowsWhereItIsSown()
    {
        meadow.Count.ShouldBeGreaterThan(20000);
        meadow.Shown.ShouldBe(meadow.Count);
        Meadow.IsIn(model).ShouldBeFalse();
        model.FindChild("Kind_*", true, false).ShouldBeNull();
    }

    /// <summary>Only the area with a meadow has one.</summary>
    [Test]
    public void GrowsOnlyOutside()
    {
        Node3D hall = house.Kit.Scenery.Make(house.Kit.Scenery.PathOf(VaultArea.Gatehall))!;
        Meadow.IsIn(hall).ShouldBeFalse();
        hall.Free();
    }

    /// <summary>Lower effects leave plants out, and higher ones bring them back.</summary>
    [Test]
    public void ThinsWithTheEffects()
    {
        house.Settings.Effect = Detail.Low;
        house.Kit.Graphics.Apply(TestScene.GetViewport());
        int few = meadow.Shown;
        few.ShouldBeInRange(meadow.Count / 3, meadow.Count / 2);
        house.Settings.Effect = Detail.Medium;
        house.Kit.Graphics.Apply(TestScene.GetViewport());
        meadow.Shown.ShouldBeGreaterThan(few);
        house.Settings.Effect = Detail.High;
        house.Kit.Graphics.Apply(TestScene.GetViewport());
        meadow.Shown.ShouldBe(meadow.Count);
    }
}
