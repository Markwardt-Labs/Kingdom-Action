namespace Markwardt.MaximumMight;

/// <summary>The hall of carvings, with pits in its floor and blades from its ceiling.</summary>
internal sealed class CarvingsBeat : IBeat
{
    /// <inheritdoc />
    public StoryPoint Point => StoryPoint.Carvings;

    /// <inheritdoc />
    public Setting Setting => new(new Vector3(0, -6, -83), Compass.South, VaultState.After);

    /// <inheritdoc />
    public void Prepare(Stage stage)
    {
        stage.Kit.Sounds.Play(Tune.Escape);
        stage.Dressing.Life.IsQuaking = true;
        stage.Post(stage.Ambushes.CarvingsNear);
        stage.Post(stage.Ambushes.CarvingsFar);
    }

    /// <inheritdoc />
    public async Task Play(Stage stage)
    {
        stage.Title(Point);
        await stage.Reach(place => place.Z > -68);
        stage.Muse("Look at him on the wall. Same shoulders. Same shirt.");
        await stage.Reach(place => place.Z > -55);
        stage.Muse("Nobody carved the part where the ceiling comes down.");
        await stage.Reach(place => place.Z > -24.4f);
    }
}
