namespace Markwardt.KingdomAction;

/// <summary>Out in the open: the morning over the burning kingdom, and the path to the camp.</summary>
internal sealed class DawnBeat : IBeat
{
    /// <inheritdoc />
    public StoryPoint Point => StoryPoint.Dawn;

    /// <inheritdoc />
    public Setting Setting => new(new Vector3(0, 0, 9), Compass.South, VaultState.After);

    /// <inheritdoc />
    public void Prepare(Stage stage)
        => stage.Kit.Sounds.Play(Tune.Dawn);

    /// <inheritdoc />
    public async Task Play(Stage stage)
    {
        Hero hero = stage.Hero;
        World world = stage.World;
        stage.Open("first light");
        world.Seen = null;
        stage.Dressing.Doors.Swing(1, 0.01f);
        stage.Put(hero, new Vector3(0, 0, 1.6f), Compass.South);
        stage.Send(hero, new Vector3(0, 0, 9), 4.2f, Compass.South);
        world.Refresh();
        stage.Film(new Shot(new Vector3(3.4f, 0.7f, 14.6f), new Vector3(0, 2.4f, 0)) { To = new Vector3(2.6f, 1.1f, 15.4f), Seconds = 6, Fov = 50 });
        await stage.Wait(2.2f);
        stage.Dressing.Life.Quake(1.6f);

        // The mountain closes behind him.
        if (!stage.IsSkipping)
        {
            for (int index = 0; index < 7; index++)
            {
                Vector3 place = new((world.Dice.NextSingle() - 0.5f) * 6, 7 + world.Dice.NextSingle(), -2 - (world.Dice.NextSingle() * 3));
                world.Add(new Debris(world, place));
                world.Effects.Dust(new Vector3(place.X, 0.2f, 0.4f), 3.4f);
                await stage.Wait(0.16f);
            }

            stage.Kit.Sounds.Play(Noise.RockFall, new Vector3(0, 2, -3), 6);
            stage.Kit.Sounds.Play(Noise.DoorSlam, new Vector3(0, 2, -1), 4);
        }

        stage.Dressing.Doors.Swing(0, stage.IsSkipping ? 0.01f : 0.7f);
        stage.Dressing.Life.IsQuaking = false;
        await stage.Wait(1.6f);
        stage.Film(new Shot(new Vector3(-1.5f, 2, 5.2f), new Vector3(0, 1.6f, 12)) { To = new Vector3(-1.2f, 2.3f, 4.6f), AtEnd = new Vector3(0, 2.2f, 24), Seconds = 9, Fov = 48 });
        await stage.Wait(3);
        await stage.Say(hero, "Morning. I had stopped expecting one.", Mood.Calm);
        stage.Film(new Shot(new Vector3(1.1f, 1.75f, 11.4f), new Vector3(0, 1.72f, 9)) { Seconds = 8, Fov = 38 });
        await stage.Say(hero, "All right, kingdom. What is left of you?", Mood.Sad);
        stage.Close(1.4f, Compass.South);
        stage.Title(Point);
        hero.IsSolemn = false;
        await stage.Reach(place => place.Z > 30);
        stage.Muse("The pilgrims slept down there, before they dared to knock.");
        await stage.Reach(place => place.Y < -7.2f && new Vector2(place.X + 18, place.Z - 62).Length() < 8.5f);
    }
}
