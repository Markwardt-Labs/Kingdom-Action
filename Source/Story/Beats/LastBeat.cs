namespace Markwardt.MaximumMight;

/// <summary>The last of six: one of the swarm was faster than the rocks, and there is nobody left to fight it but him.</summary>
internal sealed class LastBeat : IBeat
{
    /// <inheritdoc />
    public StoryPoint Point => StoryPoint.Last;

    /// <inheritdoc />
    public Setting Setting => new(new Vector3(22, -34, -235), Compass.West, VaultState.Before);

    /// <inheritdoc />
    public void Prepare(Stage stage)
    {
        stage.Kit.Sounds.Play(Tune.Alone, 2);
        stage.World.Shell.Enter(VaultArea.Causeway, VaultState.After);
        stage.World.Shell.Enter(VaultArea.Undercroft, VaultState.After);
    }

    /// <inheritdoc />
    public async Task Play(Stage stage)
    {
        Foe foe = await Meet(stage);
        await stage.Beat([foe]);
        stage.Unbar();
        stage.Unhint();
        stage.Kit.Sounds.Play(Tune.Alone, 2.5f);
        stage.Muse("That was only one of them, and it nearly killed me.");
        await stage.Reach(place => place.Z < -252);
        stage.Muse("There's a light down there.");
        await stage.Reach(place => place.Z < -268.6f);
    }

    private async Task<Foe> Meet(Stage stage)
    {
        Hero hero = stage.Hero;
        stage.Open("the one that was faster");
        stage.Put(hero, new Vector3(22, -34, -235), Compass.West);

        // He hears it before he sees it, and so does the picture.
        stage.Film(new Shot(new Vector3(20, -32.6f, -235.6f), new Vector3(22, -32.6f, -235)) { Blend = 0, Seconds = 4, Fov = 38 });
        Foe foe = stage.Bring((CastId.Rusher, new Vector3(17, -34, -234.8f), Compass.East))[0];

        if (!stage.IsSkipping)
        {
            foe.Figure.Motion.Perform("GetUp", 0, 0);
            stage.Kit.Sounds.Play(Noise.RockFall, foe.GlobalPosition, -6);
        }

        await stage.Wait(1.3f);
        hero.Figure.Face.Mood = Mood.Afraid;
        stage.Film(new Shot(new Vector3(22.7f, -32.2f, -236), new Vector3(17, -33.4f, -234.8f)) { To = new Vector3(22.3f, -32.3f, -235.8f), Seconds = 5, Fov = 40 });
        stage.World.Effects.Dust(foe.GlobalPosition, 2.4f);
        await stage.Perform(foe, "GetUp", false, 1.1f, 0);
        stage.Kit.Sounds.Play(Noise.FoeGrowl, foe.GlobalPosition, 4);
        _ = stage.Perform(foe, "Alert");
        await stage.Wait(0.8f);
        stage.Kit.Sounds.Play(Tune.FirstBlood, 1.5f);
        stage.Film(new Shot(new Vector3(20.2f, -32.7f, -234.2f), new Vector3(22, -32.55f, -235)) { Seconds = 5, Fov = 36 });
        await stage.Say(hero, "All right. Just you and me, then.", Mood.Grim);
        stage.Close(0.7f, Compass.West);
        stage.Bar(new Vector3(28.4f, -34, -235), new Vector3(0.6f, 5, 6), "I can't turn my back on that thing.");
        stage.Rouse([foe]);
        _ = stage.Teach("Hold to block, and strike when it is open", () => stage.Blocks > 2, 12, stage.Kit.Keys.Block, stage.Kit.Keys.Light);
        return foe;
    }
}
