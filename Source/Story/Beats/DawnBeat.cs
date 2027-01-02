namespace Markwardt.MaximumMight;

/// <summary>Out in the open: the temple closes for good, and the morning lies over the burning kingdom.</summary>
internal sealed class DawnBeat : IBeat
{
    /// <inheritdoc />
    public StoryPoint Point => StoryPoint.Dawn;

    /// <inheritdoc />
    public Setting Setting => new(new Vector3(0, 0, 11), Compass.South, VaultState.After);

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
        world.Refresh();
        stage.Put(hero, new Vector3(0, 0, 11), Compass.South);
        hero.Figure.Arm(true);
        stage.Dressing.Life.Quake(1.7f);
        stage.Look(new Vector3(0, 6, 0), hero);
        stage.Film(new Shot(new Vector3(3.6f, 1.2f, 17.4f), new Vector3(0, 4.6f, 0)) { Blend = 0, To = new Vector3(3.2f, 1.5f, 18.6f), Seconds = 6, Fov = 58 });
        Rockfall gate = stage.Dressing.Gate;

        // The mountain closes behind him.
        if (stage.IsSkipping)
        {
            gate.Shut();
        }
        else
        {
            gate.Drop();
        }

        await stage.Until(() => gate.IsShut);

        // Whoever skips the scene while the rocks still fall must not run back in under them.
        gate.Shut();
        stage.Dressing.Life.IsQuaking = false;
        await stage.Wait(1.5f);
        stage.Put(hero, hero.GlobalPosition, Compass.South);
        stage.Film(new Shot(new Vector3(-1.5f, 2, 7.2f), new Vector3(0, 1.6f, 14)) { To = new Vector3(-1.2f, 2.3f, 6.6f), AtEnd = new Vector3(0, 2.2f, 26), Seconds = 9, Fov = 48 });
        await stage.Wait(3);
        await stage.Say(hero, "It's morning. I didn't think I'd live to see it.", Mood.Calm);
        stage.Film(new Shot(new Vector3(1.1f, 1.75f, 13.4f), new Vector3(0, 1.72f, 11)) { Seconds = 8, Fov = 38 });
        await stage.Say(hero, "All right. Let's see what's left of the kingdom.", Mood.Sad);
        stage.Close(1.4f, Compass.South);
        stage.Title(Point);
        await stage.Reach(place => place.Z > 30);
        stage.Muse("That's our camp. All six of us were there last night.");
        await stage.Reach(place => place.Y < -7.2f && new Vector2(place.X + 18, place.Z - 62).Length() < 8.5f);
    }
}
