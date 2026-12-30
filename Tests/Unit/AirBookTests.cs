namespace Markwardt.MaximumMight;

/// <summary>Tests which air is where.</summary>
/// <param name="testScene">The scene the tests run in.</param>
internal sealed class AirBookTests(Node testScene) : TestClass(testScene)
{
    private readonly AirBook airs = new();

    /// <summary>High up in the tunnels of the masons the morning comes in, and nowhere else.</summary>
    [Test]
    public void LetsTheMorningIntoTheUpperTunnels()
    {
        airs.Of(VaultArea.MasonsGallery, VaultState.After, 15).Ambient.ShouldBe(airs.Draft.Ambient);
        airs.Of(VaultArea.MasonsGallery, VaultState.After, 6).Ambient.ShouldNotBe(airs.Draft.Ambient);
        airs.IsAiry(VaultArea.MasonsStair, 15).ShouldBeFalse();
    }

    /// <summary>What falls fills the lower tunnels with dust.</summary>
    [Test]
    public void IsDustierWhileTheTempleFalls()
        => airs.Of(VaultArea.MasonsStair, VaultState.After).Dust.ShouldBeGreaterThan(airs.Of(VaultArea.MasonsStair, VaultState.Before).Dust);
}
