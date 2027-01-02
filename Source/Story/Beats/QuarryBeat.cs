namespace Markwardt.MaximumMight;

/// <summary>Up the benches of the quarry inside the mountain, and through the hall in which the masons left pillars standing.</summary>
internal sealed class QuarryBeat : IBeat
{
    /// <inheritdoc />
    public StoryPoint Point => StoryPoint.Quarry;

    /// <inheritdoc />
    public Setting Setting => new(new Vector3(65.3f, 6, -117), Compass.South, VaultState.After);

    /// <inheritdoc />
    public void Prepare(Stage stage)
    {
        stage.Kit.Sounds.Play(Tune.Escape);
        new RebornBeat().Abandon(stage);
        stage.Dressing.Life.IsQuaking = true;
        stage.Post(stage.Ambushes.Pillars);
    }

    /// <inheritdoc />
    public async Task Play(Stage stage)
    {
        stage.Title(Point);
        await stage.Reach(place => place.Z > -112);
        stage.Muse("A quarry. So this is where they got all the stone.");
        await stage.Reach(place => place.Y > 14);
        stage.Dressing.Life.Quake(1.2f);
        await stage.Reach(place => place.X < 47);
        Ambush watch = stage.Post(stage.Ambushes.Pillars);
        stage.Bar(new Vector3(25.6f, 15.5f, -73.4f), new Vector3(0.6f, 6, 10), "They won't let me past. Fine by me.");
        await stage.World.Clock.Until(() => watch.IsAwake || stage.Hero.GlobalPosition.X < 38);
        watch.Wake();
        await stage.Beat(watch.Foes);
        stage.Unbar();
        stage.Kit.Sounds.Sting(Tune.Victory);
        await stage.World.Clock.Wait(0.6f);
        stage.Muse("Is that fresh air? I must be close to the outside!");
        await stage.Reach(place => place.X < 6 && place.Y > 16);
    }
}
