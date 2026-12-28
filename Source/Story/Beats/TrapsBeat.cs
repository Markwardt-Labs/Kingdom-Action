namespace Markwardt.KingdomAction;

/// <summary>The way out begins: darts, blades and broken floors in the rooms he ran through before.</summary>
internal sealed class TrapsBeat : IBeat
{
    /// <inheritdoc />
    public StoryPoint Point => StoryPoint.Traps;

    /// <inheritdoc />
    public Setting Setting => new(new Vector3(34, -34, -261.6f), Compass.South, VaultState.After);

    /// <inheritdoc />
    public void Prepare(Stage stage)
    {
        stage.Kit.Sounds.Play(Tune.Escape);
        stage.Dressing.Life.IsQuaking = true;
        stage.Lurk(12, (CastId.Rusher, new Vector3(31.4f, -34, -234), Compass.North), (CastId.Rusher, new Vector3(35.6f, -34, -232.6f), Compass.North), (CastId.Rusher, new Vector3(37.6f, -34, -236.4f), Compass.West), (CastId.Rusher, new Vector3(30, -34, -237.6f), Compass.North));
        stage.Lay(CastId.Jory, new Vector3(14.2f, -34, -233.9f), Compass.West);
        stage.Lay(CastId.Tam, new Vector3(14.6f, -34, -236.1f), Compass.West);
    }

    /// <inheritdoc />
    public async Task Play(Stage stage)
    {
        Hero hero = stage.Hero;
        IInputBindings keys = stage.Kit.Keys;
        stage.Title(Point);
        stage.Chat((hero, "(Those were not here on the way in.)"));
        _ = stage.Teach("Dodge through danger", () => hero.State == HeroState.Dodge || hero.GlobalPosition.Z > -247, 12, keys.Dodge);
        await stage.Reach(place => place.X < 26.6f);
        stage.Muse("Nor was that.");
        await stage.Reach(place => place.X < 15.4f);
        await Swords(stage);
        await stage.Reach(place => place.Z > -224.6f && place.X < 4);
        stage.Muse("The floor is leaving. So am I.");
        await stage.Reach(place => place.Z > -207.4f);
    }

    private async Task Swords(Stage stage)
    {
        Hero hero = stage.Hero;
        IInputBindings keys = stage.Kit.Keys;
        stage.Open("the twins again");
        stage.Send(hero, new Vector3(16, -34, -235), 2.6f, Compass.West);
        stage.Film(new Shot(new Vector3(12.3f, -33.3f, -235.7f), new Vector3(15.4f, -33.1f, -235)) { Seconds = 7, Fov = 46 });
        await stage.Wait(1.2f);
        hero.Figure.Face.Mood = Mood.Sad;
        stage.Take(CastId.Jory);
        await stage.Wait(0.5f);
        stage.Take(CastId.Tam);
        await stage.Say(hero, "Nobody left first, then.", Mood.Sad);
        stage.Film(new Shot(new Vector3(13.6f, -31.6f, -234.2f), new Vector3(0, -33.4f, -238)) { AtEnd = new Vector3(-8, -32.4f, -238), Seconds = 3.4f, Fov = 54 });
        await stage.Wait(3);
        stage.Close(1, Compass.West);
        await stage.Teach("Jump. Hold it to jump higher", () => hero.State == HeroState.Air, 12, keys.Jump);
        await stage.Reach(place => place.X < 3.2f && place.Y > -33.2f);
        _ = stage.Teach("Jump at a ledge to grab it, then push toward it to climb", () => hero.State == HeroState.Climb, 16, keys.Jump, keys.MoveForward);
    }
}
