namespace Markwardt.MaximumMight;

/// <summary>Through the broken door: the tunnel by which the masons once came and went, and their workshop.</summary>
internal sealed class MasonsBeat : IBeat
{
    /// <inheritdoc />
    public StoryPoint Point => StoryPoint.Masons;

    /// <inheritdoc />
    public Setting Setting => new(new Vector3(42.4f, -36, -313), Mathf.DegToRad(153), VaultState.After);

    /// <inheritdoc />
    public void Prepare(Stage stage)
    {
        stage.Kit.Sounds.Play(Tune.Escape);
        stage.Dressing.Entrance.Shut();
        stage.Dressing.Door.Smash(true);
        stage.Dressing.Life.IsQuaking = true;
        stage.Post(stage.Ambushes.Workshop);
    }

    /// <inheritdoc />
    public async Task Play(Stage stage)
    {
        Hero hero = stage.Hero;
        stage.Title(Point);
        stage.Chat((hero, "(Pick marks. No angels, no founders. This is how the people with the hammers went home.)"));
        await stage.Reach(place => place.X > 65);
        Ambush watch = stage.Post(stage.Ambushes.Workshop);
        stage.Bar(new Vector3(74.2f, -35, -311.6f), new Vector3(7, 6, 0.6f), "Not with them at my heels.");
        watch.Wake();
        stage.Kit.Sounds.Play(Noise.FoeGrowl, new Vector3(66, -34, -328), 5);
        stage.Muse("And the walls have rats.");
        await stage.Beat(watch.Foes);
        stage.Unbar();
        await stage.World.Clock.Wait(0.8f);
        stage.Muse("He has been waiting for his other half for a thousand years. Sorry, big man.");
        await stage.Reach(place => place.Z > -313.4f && place.X > 71);
    }
}
