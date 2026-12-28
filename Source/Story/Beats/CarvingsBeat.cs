namespace Markwardt.KingdomAction;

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
        stage.Lurk(10, (CastId.Rusher, new Vector3(-1.6f, -6, -63), Compass.North), (CastId.Rusher, new Vector3(2, -6, -62), Compass.North));
        stage.Lurk(12, (CastId.Bearer, new Vector3(0, -6, -48.6f), Compass.North), (CastId.Thrower, new Vector3(3, -6, -47.4f), Compass.North), (CastId.Rusher, new Vector3(-3, -6, -48), Compass.North));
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
