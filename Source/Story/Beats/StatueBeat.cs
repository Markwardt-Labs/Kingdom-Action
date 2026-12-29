namespace Markwardt.MaximumMight;

/// <summary>Over the kneeling smith, since the bridge is gone.</summary>
internal sealed class StatueBeat : IBeat
{
    /// <inheritdoc />
    public StoryPoint Point => StoryPoint.Statue;

    /// <inheritdoc />
    public Setting Setting => new(new Vector3(1.4f, -30, -146.6f), Compass.South, VaultState.After);

    /// <inheritdoc />
    public void Prepare(Stage stage)
    {
        stage.Kit.Sounds.Play(Tune.Escape);
        stage.Dressing.Life.IsQuaking = true;

        if (!stage.Has(CastId.Wat))
        {
            stage.Lay(CastId.Hob, new Vector3(2.6f, -30, -148.4f), Compass.North, false);
            stage.Lay(CastId.Wat, new Vector3(-0.4f, -30, -144.6f), Compass.South, false);
        }

        stage.Post(stage.Ambushes.Smith);
        stage.Post(stage.Ambushes.StairFoot);
        stage.Post(stage.Ambushes.StairThrower);
        stage.Post(stage.Ambushes.Balcony);
    }

    /// <inheritdoc />
    public async Task Play(Stage stage)
    {
        Hero hero = stage.Hero;
        stage.Open("the smith");
        stage.Look(new Vector3(0, -30, -120), hero);
        stage.Dressing.Life.Quake(1.1f);
        stage.Film(new Shot(new Vector3(-0.4f, -27.4f, -149.9f), new Vector3(0, -30, -132)) { Seconds = 3, Fov = 50 });
        await stage.Wait(1.6f);
        await stage.Think("No bridge. Of course there is no bridge.");
        stage.Film(new Shot(new Vector3(3, -25.5f, -148), new Vector3(12.5f, -28.6f, -138)) { To = new Vector3(4, -21, -144), AtEnd = new Vector3(15, -22, -130), Seconds = 5, Fov = 52 });
        await stage.Wait(4);
        stage.Look(new Vector3(15, -26, -130), hero);
        stage.Film(new Shot(new Vector3(-1.6f, -28.7f, -148.2f), new Vector3(8.5f, -25.4f, -136.5f)) { To = new Vector3(-1.4f, -28.8f, -147.9f), Seconds = 6, Fov = 50 });
        await stage.Say(hero, "Excuse me, old smith. I need your shoulder.", Mood.Happy);
        stage.Close(1, MathF.Atan2(11.4f, 9));
        stage.Title(Point);
        await stage.Reach(place => place.Z > -112.6f);
    }
}
