namespace Markwardt.MaximumMight;

/// <summary>Up the ruined stair, past the place where the knight stood.</summary>
internal sealed class StairBeat : IBeat
{
    /// <inheritdoc />
    public StoryPoint Point => StoryPoint.Stair;

    /// <inheritdoc />
    public Setting Setting => new(new Vector3(0, -30, -110.8f), Compass.South, VaultState.After);

    /// <inheritdoc />
    public void Prepare(Stage stage)
    {
        stage.Kit.Sounds.Play(Tune.Escape);
        stage.Dressing.Life.IsQuaking = true;
        stage.Lay(CastId.Fenn, new Vector3(12.4f, -18, -103.4f), Compass.West);
        stage.Lurk(11, (CastId.Rusher, new Vector3(-4, -30, -97), Compass.North), (CastId.Rusher, new Vector3(3.6f, -30, -95), Compass.North), (CastId.Bearer, new Vector3(0, -30, -93), Compass.North));
        stage.Lurk(9, (CastId.Thrower, new Vector3(12, -24, -84.4f), Compass.West));
    }

    /// <inheritdoc />
    public async Task Play(Stage stage)
    {
        stage.Title(Point);
        await stage.Reach(place => place.Z > -104);
        stage.Muse("Up it is.");
        await stage.Reach(place => place.Y > -24.6f && place.X > 8);
        stage.Bar(new Vector3(2.6f, -19, -106), new Vector3(0.6f, 10, 12.4f), "Not without his sword.");
        stage.Bar(new Vector3(6.4f, -19, -99.6f), new Vector3(7.8f, 10, 0.6f), "Not without his sword.");
        Ambush watch = stage.Lurk(15, (CastId.Bearer, new Vector3(9, -18, -103), Compass.East), (CastId.Rusher, new Vector3(11.4f, -18, -108.6f), Compass.South), (CastId.Rusher, new Vector3(6.6f, -18, -110), Compass.East), (CastId.Rusher, new Vector3(13.4f, -18, -106.4f), Compass.South), (CastId.Thrower, new Vector3(5.4f, -18, -104), Compass.East));
        await stage.Beat(watch.Foes);
        stage.Unbar();
        await stage.World.Clock.Wait(0.5f);
        await Sword(stage);
        await stage.Reach(place => place.X < -8.4f && place.Y > -13);
        stage.Muse("One stair left. It had better hold.");
        await stage.Reach(place => place.Y > -6.6f && place.Z > -84);
    }

    private async Task Sword(Stage stage)
    {
        Hero hero = stage.Hero;
        stage.Open("the knight again");
        stage.Put(hero, new Vector3(10.6f, -18, -102.4f), Compass.East);
        stage.Look(new Vector3(12.4f, -18, -103.4f), hero);
        stage.Film(new Shot(new Vector3(14, -17, -104.6f), new Vector3(11, -16.9f, -102.4f)) { To = new Vector3(13.7f, -16.8f, -104.7f), Seconds = 9, Fov = 44 });
        await stage.Wait(1);
        stage.Take(CastId.Fenn);
        await stage.Say(hero, "It took me instead, ser. I think it was in a hurry.", Mood.Sad);
        await stage.Say(hero, "I will try to be what they thought you were going to be.", Mood.Calm);
        stage.Film(new Shot(new Vector3(6.6f, -13.4f, -108.8f), new Vector3(0, -16, -97)) { To = new Vector3(5, -12.6f, -107), AtEnd = new Vector3(-9, -12.6f, -103), Seconds = 4.6f, Fov = 54 });
        await stage.Wait(4);
        stage.Close(1, MathF.Atan2(-7, 10));
    }
}
