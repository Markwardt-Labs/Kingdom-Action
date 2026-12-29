namespace Markwardt.MaximumMight;

/// <summary>The broken causeway: a bridge that falls, and the platform where the line did not hold.</summary>
internal sealed class CausewayBeat : IBeat
{
    /// <inheritdoc />
    public StoryPoint Point => StoryPoint.Causeway;

    /// <inheritdoc />
    public Setting Setting => new(new Vector3(0, -34, -205), Compass.South, VaultState.After);

    /// <inheritdoc />
    public void Prepare(Stage stage)
    {
        stage.Kit.Sounds.Play(Tune.Escape);
        stage.Dressing.Life.IsQuaking = true;
        stage.Lay(CastId.Hob, new Vector3(2.6f, -30, -148.4f), Compass.North);
        stage.Lay(CastId.Wat, new Vector3(-0.4f, -30, -144.6f), Compass.South);
        stage.Post(stage.Ambushes.Line);
        stage.Post(stage.Ambushes.Smith);
        stage.Post(stage.Ambushes.StairFoot);
        stage.Post(stage.Ambushes.StairThrower);
    }

    /// <inheritdoc />
    public async Task Play(Stage stage)
    {
        IInputBindings keys = stage.Kit.Keys;
        stage.Title(Point);

        // The way on lies over the statue, and Hob and Wat lie here.
        stage.Bar(new Vector3(6.7f, -32, -141.6f), new Vector3(7, 12, 0.6f), "Not without their swords.");
        stage.Bar(new Vector3(9.4f, -32, -147), new Vector3(0.6f, 12, 11.4f), "Not without their swords.");
        Ambush first = stage.Post(stage.Ambushes.Line);
        await stage.World.Clock.Until(() => first.IsAwake);
        stage.Muse("That one has brought a cellar door.");
        _ = Shields(stage, first);
        await stage.Beat(first.Foes);
        Foe[] more = await stage.Reinforce("more of the line", stage.Hero, "More of them. Of course there are.", (CastId.Bearer, new Vector3(-1.4f, -30, -141.6f), Compass.North), (CastId.Bearer, new Vector3(1.6f, -30, -140.8f), Compass.North), (CastId.Thrower, new Vector3(0, -30, -139), Compass.North), (CastId.Rusher, new Vector3(0, -30, -141), Compass.North));
        stage.Rouse(more);
        _ = stage.Teach("Lock on to an enemy", () => stage.World.Camera.Target is not null, 8, keys.Lock);
        await stage.Beat(more);
        stage.Unbar();
        stage.Unhint();
        await stage.World.Clock.Wait(0.6f);
        await Swords(stage);
    }

    private async Task Shields(Stage stage, Ambush first)
    {
        try
        {
            await stage.Teach("Heavy attacks knock shields aside", () => !first.Foes[0].IsAlive, 20, stage.Kit.Keys.Heavy);
        }
        catch (OperationCanceledException)
        {
            // The world is gone, and with it whoever was to be taught.
        }
    }

    private async Task Swords(Stage stage)
    {
        Hero hero = stage.Hero;
        stage.Open("the line again");
        stage.Put(hero, new Vector3(1.4f, -30, -146.6f), Compass.North);
        stage.Look(new Vector3(2.6f, -30, -148.6f), hero);
        stage.Film(new Shot(new Vector3(3.9f, -29.2f, -149.8f), new Vector3(1.7f, -29, -147)) { Seconds = 6, Fov = 46 });
        await stage.Wait(0.8f);
        stage.Take(CastId.Hob);
        await stage.Say(hero, "You never said her name, Hob. I will ask for the pie.", Mood.Sad);
        stage.Look(new Vector3(-0.6f, -30, -144.4f), hero);
        stage.Film(new Shot(new Vector3(-1.7f, -29.1f, -142.9f), new Vector3(0.8f, -28.9f, -146.2f)) { Seconds = 6, Fov = 46 });
        await stage.Wait(0.5f);
        stage.Take(CastId.Wat);
        await stage.Say(hero, "The door held, old man.", Mood.Sad);
        stage.Close(1, Compass.South);
    }
}
