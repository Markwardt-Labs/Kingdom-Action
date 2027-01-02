namespace Markwardt.MaximumMight;

/// <summary>The long gallery: a chasm, what the founder left to stop thieves, and a fight beyond a bridge of timber.</summary>
internal sealed class GalleryBeat : IBeat
{
    /// <inheritdoc />
    public StoryPoint Point => StoryPoint.Gallery;

    /// <inheritdoc />
    public Setting Setting => new(new Vector3(67.3f, -11, -278), Compass.South, VaultState.After);

    /// <inheritdoc />
    public void Prepare(Stage stage)
    {
        stage.Kit.Sounds.Play(Tune.Escape);
        new RebornBeat().Abandon(stage);
        stage.Dressing.Life.IsQuaking = true;
        stage.Post(stage.Ambushes.Shelf);
        stage.Post(stage.Ambushes.Pillars);
    }

    /// <inheritdoc />
    public async Task Play(Stage stage)
    {
        Hero hero = stage.Hero;
        IInputBindings keys = stage.Kit.Keys;
        stage.Title(Point);
        await stage.Reach(place => place.Z > -254);
        stage.Muse("If they got all that stone down here, I can get up there.");
        await stage.Reach(place => place.Z > -231);
        stage.Muse("The floor's falling apart!");
        await stage.Reach(place => place.Z > -204);
        stage.Muse("Blades? Who puts traps in a builders' tunnel?");
        _ = stage.Teach("Dodge through danger", () => hero.State == HeroState.Dodge || hero.GlobalPosition.Z > -181, 14, keys.Dodge);
        await stage.Reach(place => place.Z > -152);
        stage.Muse("Another bridge. I've had enough of bridges today.");
        await stage.Reach(place => place.Z > -134.6f);
        Ambush watch = stage.Post(stage.Ambushes.Shelf);
        stage.Bar(new Vector3(65.6f, 6, -118.6f), new Vector3(9, 6, 0.6f), "I'm not getting past until they're dead.");
        watch.Wake();
        stage.Swarm(new Vector3(78, 7, -126), 3);
        await stage.Beat(watch.Foes);
        stage.Unbar();
        stage.Kit.Sounds.Sting(Tune.Victory);
        await stage.Reach(place => place.Z > -119 && place.Y > 4);
    }
}
