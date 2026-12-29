namespace Markwardt.MaximumMight;

/// <summary>The last of six: everything the soldier has learned, with nobody beside him.</summary>
internal sealed class LastBeat : IBeat
{
    /// <inheritdoc />
    public StoryPoint Point => StoryPoint.Last;

    /// <inheritdoc />
    public Setting Setting => new(new Vector3(27.6f, -34, -235), Compass.East, VaultState.Before);

    /// <inheritdoc />
    public void Prepare(Stage stage)
        => stage.Kit.Sounds.Play(Tune.Alone, 2);

    /// <inheritdoc />
    public async Task Play(Stage stage)
    {
        await stage.Reach(place => place.X > 32);
        stage.Bar(new Vector3(34, -34, -242.2f), new Vector3(6, 5, 0.6f), "Not with them at my back.");
        Foe[] foes = await stage.Arrive((CastId.Rusher, new Vector3(20, -34, -234.4f), Compass.East), (CastId.Rusher, new Vector3(17.6f, -34, -235.8f), Compass.East));
        foes[0].Health -= 30;
        foes[1].Health -= 50;
        stage.Kit.Sounds.Play(Noise.FoeGrowl, new Vector3(24, -33, -235), 5);
        stage.Kit.Sounds.Play(Tune.FirstBlood, 1.5f);
        stage.Rouse(foes);
        await stage.Beat(foes);
        stage.Unbar();
        stage.Kit.Sounds.Play(Tune.Alone, 2.5f);
        stage.Muse("One of them alone nearly killed me. And there are fifty more.");
        await stage.Reach(place => place.Z < -252);
        stage.Muse("There is a light down there.");
        await stage.Reach(place => place.Z < -268.6f);
    }
}
