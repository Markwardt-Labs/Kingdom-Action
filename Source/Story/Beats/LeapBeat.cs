namespace Markwardt.MaximumMight;

/// <summary>The last run with the mountain at his heels, and the leap from the opening high above the doors.</summary>
internal sealed class LeapBeat : IBeat
{
    private readonly Vector3 edge = new(0, 29, 1.1f);
    private readonly Vector3 ground = new(0, 0, 11);

    /// <inheritdoc />
    public StoryPoint Point => StoryPoint.Leap;

    /// <inheritdoc />
    public Setting Setting => new(new Vector3(1.6f, 17, -49.6f), Compass.South, VaultState.After);

    /// <inheritdoc />
    public void Prepare(Stage stage)
    {
        stage.Kit.Sounds.Play(Tune.Escape);
        new RebornBeat().Abandon(stage);
        stage.Dressing.Life.IsQuaking = true;
    }

    /// <inheritdoc />
    public async Task Play(Stage stage)
    {
        Hero hero = stage.Hero;
        stage.Title(Point);
        CaveIn fall = stage.World.Add(new CaveIn(stage.World, [new Vector3(4, 17, -52), new Vector3(0, 17, -47), new Vector3(0, 29, -12), new Vector3(0, 29, -6)], 4.6f));
        stage.Dressing.Life.Quake(1.7f);
        stage.Muse("Daylight! That's the way out!");
        _ = stage.Teach("Hold to sprint", () => hero.Drive.Length() > 8, 8, stage.Kit.Keys.Sprint);
        await stage.Reach(place => place.Z > -9.6f);
        await Hesitate(stage, fall);
        await Leap(stage);
        stage.World.Remove(fall);
    }

    private async Task Hesitate(Stage stage, CaveIn fall)
    {
        Hero hero = stage.Hero;
        World world = stage.World;
        stage.Open("the edge");
        world.Seen = VaultArea.Outside;
        world.Refresh();
        stage.Put(hero, new Vector3(0, 29, -7), Compass.South);
        stage.Send(hero, edge, hero.JogSpeed * 1.2f, Compass.South);

        // From out in the open air, where there is nothing to stand on.
        stage.Film(new Shot(new Vector3(4.6f, 30.4f, 8.4f), new Vector3(0, 30.4f, 0)) { Blend = 0, To = new Vector3(4, 30.6f, 6.6f), Seconds = 5, Fov = 46 });
        await stage.Until(() => hero.Errand is null);
        world.Effects.Dust(edge, 1);
        stage.Kit.Sounds.Play(Noise.Crumble, edge, -6);
        _ = stage.Perform(hero, "PeerDown", true);
        stage.Fly(hero,
            new Flight(edge + new Vector3(0, 0, 0.5f), 1) { IsSteady = true },
            new Flight(edge + new Vector3(0, 0, 0.5f), 0.9f) { IsSteady = true },
            new Flight(edge + new Vector3(0, 0, 0.1f), 0.4f) { IsSteady = true });
        await stage.Wait(0.8f);

        // Everything he sees is far away, and straight below him.
        stage.Film(new Shot(new Vector3(0.6f, 32.9f, 0.9f), new Vector3(0, 0, 11)) { Blend = 0, To = new Vector3(0.4f, 32.3f, 1.1f), Seconds = 4, Fov = 62 });
        await stage.Wait(1.5f);
        await stage.Say(hero, "No.", Mood.Afraid);
        stage.Film(new Shot(new Vector3(2.1f, 30.9f, 4), new Vector3(0, 30.7f, 1)) { Seconds = 9, Fov = 40 });
        await stage.Say(hero, "No, no, no. Where are the stairs? There have to be stairs!", Mood.Afraid);

        // It is not a question of whether, only of how long he may think about it.
        fall.IsLoose = true;
        stage.Dressing.Life.Quake(1.7f);
        hero.Figure.Motion.Rest(0.25f);
        stage.Look(new Vector3(0, 29, -12), hero);
        stage.Film(new Shot(new Vector3(-1.5f, 31, 3.2f), new Vector3(0.3f, 30.2f, -6)) { To = new Vector3(-1.2f, 31, 2.7f), Seconds = 5, Fov = 54 });
        await stage.Wait(1.9f);
        await stage.Say(hero, "All right, all right! I'm going!", Mood.Afraid);
        stage.Look(new Vector3(0, 29, 20), hero);
        hero.Stance = "Brace";
        stage.Film(new Shot(new Vector3(-2.3f, 30.2f, 4.4f), new Vector3(0, 30.6f, 0.9f)) { To = new Vector3(-2, 30.3f, 3.9f), Seconds = 9, Fov = 40 });
        await stage.Wait(0.8f);
        await stage.Think("I just smashed through a solid door. How hard can the ground be?", Mood.Afraid);

        if (!stage.IsSkipping)
        {
            for (int index = 0; index < 4; index++)
            {
                world.Add(new Debris(world, new Vector3((index - 1.5f) * 1.1f, 33.4f, -2.4f)));
                world.Effects.Dust(new Vector3((index - 1.5f) * 1.1f, 31, -2), 3.4f);
            }
        }

        stage.Dressing.Life.Quake(2);
        await stage.Wait(0.5f);
    }

    private async Task Leap(Stage stage)
    {
        Hero hero = stage.Hero;
        World world = stage.World;
        hero.Stance = null;
        hero.Gaze = null;
        hero.Figure.Face.Mood = Mood.Roaring;
        stage.Kit.Sounds.Play(Noise.ManRoar, edge, 3);
        stage.Kit.Sounds.Play(null, 0.6f);
        stage.Fly(hero,
            new Flight(edge with { Z = 1.6f }, 0.34f) { IsSteady = true, Clip = "LeapOut" },
            new Flight(new Vector3(0, 27.5f, 5.4f), 0.95f) { Height = 1.5f, Clip = "LeapOut", Then = "Freefall" },
            new Flight(ground.Lerp(new Vector3(0, 27.5f, 5.4f), 0.55f), 0.62f) { IsSteady = true, Clip = "Freefall", IsLoop = true },
            new Flight(ground, 0.63f) { IsSteady = true, Clip = "DiveDown", IsLoop = true });
        stage.Film(new Shot(new Vector3(9.8f, 28.2f, 6.6f), new Vector3(0, 30.6f, 2.6f)) { Blend = 0, To = new Vector3(10, 26.9f, 7), AtEnd = new Vector3(0, 29.9f, 5.4f), Seconds = 1.5f, Fov = 38 });
        await stage.Wait(0.44f);
        stage.Slow(0.45f);

        if (!stage.IsSkipping)
        {
            // Where he stood a moment ago there is nothing left to stand on.
            for (int index = 0; index < 5; index++)
            {
                world.Effects.Dust(new Vector3((index - 2) * 0.9f, 30 + (index % 2), 0.4f), 4);
            }

            stage.Kit.Sounds.Play(Noise.RockFall, edge, 6);
        }

        await stage.Until(() => hero.GlobalPosition.Z > 5.2f || !hero.IsFlying);
        stage.Slow(1);

        // Down beside him, and then from where he is going to be.
        stage.Film(new Shot(new Vector3(3.6f, 28.6f, 9), new Vector3(0, 28, 5.6f)) { On = hero, Blend = 0, To = new Vector3(3.6f, 11.6f, 12.4f), Seconds = 0.75f, Fov = 54 });
        await stage.Until(() => hero.GlobalPosition.Y < 12 || !hero.IsFlying);
        stage.Film(new Shot(new Vector3(3.2f, 0.5f, 17.4f), new Vector3(0, 11, 9)) { Blend = 0, AtEnd = new Vector3(0, 1.4f, 10.8f), Seconds = 0.5f, Fov = 56 });
        await stage.Until(() => !hero.IsFlying);
        await Land(stage);
    }

    private async Task Land(Stage stage)
    {
        Hero hero = stage.Hero;
        World world = stage.World;
        stage.Put(hero, ground, Compass.South);
        hero.Figure.Face.Mood = Mood.Grim;
        Task landing = stage.Perform(hero, "HeroLand", true, 1, 0.02f);

        if (!stage.IsSkipping)
        {
            world.Pound(ground, 3);
            world.Camera.Shake(2.4f);
            world.Hold(0.12f);
            stage.Kit.Sounds.Play(Noise.Quake, 6);
            world.Effects.Ring(ground, 16, new Color(0.9f, 0.8f, 0.66f, 0.7f), 0.9f);

            for (int index = 0; index < 14; index++)
            {
                (float across, float along) = MathF.SinCos(index * MathF.Tau / 14);
                Vector3 place = ground + (new Vector3(across, 0, along) * 1.8f);
                world.Effects.Dust(place, 3);
                world.Effects.Play(Burst.Chips, place, new Vector3(across, 1.4f, along), null, 1.8f);
            }
        }

        stage.Film(new Shot(new Vector3(2.7f, 0.55f, 15.2f), new Vector3(0, 1, 11)) { Blend = 0, To = new Vector3(2.3f, 0.6f, 14.4f), Seconds = 5, Fov = 46 });
        await landing;
        await stage.Wait(1.1f);
        hero.Figure.Motion.Rest(0.3f);
        hero.Figure.Arm(false);
        stage.Film(new Shot(new Vector3(1, 1.75f, 13.8f), new Vector3(0, 1.62f, 11)) { To = new Vector3(0.8f, 1.75f, 13.5f), Seconds = 9, Fov = 42 });
        await stage.Wait(0.8f);
        hero.Figure.Face.Mood = Mood.Afraid;
        await stage.Perform(hero, "PatDown");
        await stage.Say(hero, "Both legs, both arms. Nothing's broken.", Mood.Afraid);
        await stage.Say(hero, "I'm fine. How am I fine?", Mood.Happy);
    }
}
