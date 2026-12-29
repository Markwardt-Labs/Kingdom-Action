namespace Markwardt.MaximumMight;

/// <summary>Holding the line: the platform on the causeway, where Hob does not raise his sword and Old Wat does.</summary>
internal sealed class HoldingBeat : IBeat
{
    /// <inheritdoc />
    public StoryPoint Point => StoryPoint.HoldingTheLine;

    /// <inheritdoc />
    public Setting Setting => new(new Vector3(0, -30, -114.8f), Compass.North, VaultState.Before) { Squad = [CastId.Wat, CastId.Hob, CastId.Jory, CastId.Tam] };

    /// <inheritdoc />
    public void Prepare(Stage stage)
    {
        stage.Kit.Sounds.Play(Tune.Descent);
        stage.Dressing.StairGate.Shut();
    }

    /// <inheritdoc />
    public async Task Play(Stage stage)
    {
        Comrade wat = stage[CastId.Wat];
        Comrade hob = stage[CastId.Hob];
        stage.Title(Point);
        stage.Follow(CastId.Hob, CastId.Wat, CastId.Jory, CastId.Tam);
        stage.Chat((hob, "Do not look down."), (stage[CastId.Jory], "Did you look down?"), (hob, "I looked down."), (wat, "How far is it?"), (hob, "I could not tell you. It was still going."));
        await stage.Reach(place => place.Z < -148.5f);
        Foe[] foes = await Lose(stage);
        await Learn(stage, foes);
        await Leave(stage);
        await stage.Reach(place => place.Z < -198.6f);
    }

    private async Task<Foe[]> Lose(Stage stage)
    {
        Hero hero = stage.Hero;
        Comrade wat = stage[CastId.Wat];
        Comrade hob = stage[CastId.Hob];
        Comrade jory = stage[CastId.Jory];
        Comrade tam = stage[CastId.Tam];
        stage.Open("the line");
        stage.Swarm(new Vector3(0, -28, -122), 2);
        stage.Kit.Sounds.Play(Noise.DoorBreak, new Vector3(0, -24, -112), 2);
        stage.Kit.Sounds.Play(Tune.FirstBlood, 1.5f);
        stage.Send(hero, new Vector3(1, -30, -150.4f), hero.JogSpeed, Compass.South);
        stage.Send(wat, new Vector3(-1.6f, -30, -148.6f), hero.JogSpeed, Compass.South);
        stage.Send(hob, new Vector3(2.4f, -30, -147), hero.JogSpeed, Compass.South);
        stage.Send(jory, new Vector3(-3.6f, -30, -150.4f), hero.JogSpeed, Compass.South);
        stage.Send(tam, new Vector3(4.4f, -30, -151), hero.JogSpeed, Compass.South);

        // They turn to the noise, and the picture is on them while it comes in behind.
        stage.Film(new Shot(new Vector3(0.6f, -28.2f, -143), new Vector3(0.6f, -28.7f, -150)) { Blend = 0, Seconds = 3, Fov = 46 });
        Foe[] foes = stage.Bring((CastId.Rusher, new Vector3(1.4f, -30, -122), Compass.North), (CastId.Rusher, new Vector3(-1.4f, -30, -119), Compass.North), (CastId.Rusher, new Vector3(0.2f, -30, -117), Compass.North));
        await stage.Wait(1.2f);
        stage.Film(new Shot(new Vector3(-0.4f, -27.6f, -155), new Vector3(0, -29, -130)) { To = new Vector3(-0.2f, -27.9f, -153.6f), Seconds = 4, Fov = 46 });
        await stage.Wait(2.4f);
        stage.Film(new Shot(new Vector3(-3.4f, -28.3f, -145.4f), new Vector3(0.4f, -28.6f, -149.4f)) { Seconds = 5, Fov = 46 });
        await stage.Say(wat, "That was the gate. A line. Here. Swords up, all of you.", Mood.Grim);

        // He turns his back on them to talk.
        stage.Look(new Vector3(1.4f, -30, -151), hob);
        await stage.Wait(0.5f);
        stage.Film(new Shot(new Vector3(1.5f, -28.35f, -150.9f), new Vector3(2.6f, -28.5f, -147)) { To = new Vector3(1.6f, -28.4f, -150.5f), Seconds = 7, Fov = 38 });
        stage.Send(foes[1], new Vector3(-1.6f, -30, -141), 4, Compass.North);
        stage.Send(foes[2], new Vector3(0.4f, -30, -139.5f), 4, Compass.North);
        stage.Send(foes[0], new Vector3(2.5f, -30, -145.2f), 5.6f, Compass.North);
        Task talk = stage.Say(hob, "I only want to say, if we live through this, there is a woman in Low Barrow who bakes a pie that would make you", Mood.Happy);
        await stage.Until(() => foes[0].Errand is null);

        if (!stage.IsSkipping)
        {
            foes[0].Figure.Motion.Perform(foes[0].Kind.First.Clip, 0.1f, 1.25f);
            await stage.Wait(foes[0].Kind.First.Impacts[0] / 1.25f);
        }

        stage.Overlay.Bubbles.Clear();
        await talk;
        stage.Land(hob, new Vector3(0, 0, -1), HitResult.Killed);
        await stage.Wait(1.5f);
        stage.Look(foes[0].GlobalPosition, wat, hero, jory, tam);
        stage.Film(new Shot(new Vector3(-0.2f, -28.4f, -145.6f), new Vector3(-1.4f, -28.45f, -148.8f)) { Seconds = 3, Fov = 42 });
        await stage.Shout(wat, "UP! SWORDS UP!");
        stage.Close(0.7f, Compass.South);
        return foes;
    }

    private async Task Learn(Stage stage, Foe[] foes)
    {
        Hero hero = stage.Hero;
        Comrade wat = stage[CastId.Wat];
        stage.Stay(CastId.Wat, CastId.Jory, CastId.Tam);
        stage.Bar(new Vector3(0, -30, -160.4f), new Vector3(20, 5, 0.6f), "Hold here! If they get behind us, we are done!", wat);
        stage.Bar(new Vector3(0, -30, -141.4f), new Vector3(20, 5, 0.6f), "Hold here! Let them come!", wat);
        hero.IsKept = true;
        stage.Command(true);
        stage.Rouse([foes[0]]);
        stage.Rouse([foes[1]], wat);
        stage.Rouse([foes[2]], stage[CastId.Tam]);
        int before = stage.Blocks;
        stage.Hint("Hold to block", stage.Kit.Keys.Block);
        await stage.World.Clock.Until(() => stage.Blocks >= before + 2 || !foes[0].IsAlive);

        if (foes[0].IsAlive)
        {
            stage.Chat((wat, "Good! Now, while he is open!"));
            stage.Hint("Attack after you have blocked", stage.Kit.Keys.Light);
        }

        await stage.Beat(foes);
        stage.Unhint();
        hero.IsKept = false;
        hero.Mend(60);
        Foe[] more = await stage.Reinforce("behind them", wat, "Behind them. Two more!", (CastId.Rusher, new Vector3(1.2f, -30, -128), Compass.North), (CastId.Rusher, new Vector3(-1.2f, -30, -126), Compass.North), (CastId.Rusher, new Vector3(0, -30, -122), Compass.North));
        stage.Rouse([more[0], more[2]]);
        stage.Rouse([more[1]], wat);
        await stage.Beat(more);
        stage.Command(false);
        await stage.World.Clock.Wait(0.8f);
    }

    private async Task Leave(Stage stage)
    {
        Hero hero = stage.Hero;
        Comrade wat = stage[CastId.Wat];
        Comrade jory = stage[CastId.Jory];
        Comrade tam = stage[CastId.Tam];
        stage.Open("the door");
        stage.Swarm(new Vector3(0, -28, -120), 5);
        stage.Send(wat, new Vector3(0, -30, -143.8f), hero.JogSpeed, Compass.South);
        stage.Send(hero, new Vector3(1.2f, -30, -147.4f), hero.JogSpeed, Compass.South);
        stage.Send(jory, new Vector3(-3.1f, -30, -147.2f), hero.JogSpeed, Compass.South);
        stage.Send(tam, new Vector3(-0.6f, -30, -149.6f), hero.JogSpeed, Compass.South);
        stage.Film(new Shot(new Vector3(1.4f, -28.2f, -139.6f), new Vector3(0, -28.7f, -146)) { Blend = 0, Seconds = 3, Fov = 46 });
        Foe[] horde = stage.Bring([.. Enumerable.Range(0, 7).Select(index => (CastId.Rusher, new Vector3(((index % 3) - 1) * 1.7f, -30, -121 + (index * 1.2f)), Compass.North))]);

        foreach (Foe foe in horde)
        {
            stage.Send(foe, foe.GlobalPosition with { Z = foe.GlobalPosition.Z - 9 }, 1.6f);
        }

        await stage.Wait(1);
        stage.Film(new Shot(new Vector3(2.4f, -27.8f, -152), new Vector3(0, -29, -132)) { Seconds = 4, Fov = 42 });
        await stage.Wait(2.2f);
        stage.Film(new Shot(new Vector3(1.6f, -28.4f, -141), new Vector3(0, -28.55f, -145)) { To = new Vector3(1.4f, -28.4f, -141.3f), Seconds = 12, Fov = 44 });
        await stage.Say(wat, "Go on. Somebody has to hold the door.", Mood.Calm);
        await stage.Say(jory, "Wat. There is no door.", Mood.Afraid);
        await stage.Say(wat, "There is now.", Mood.Grim);
        stage.Look(hero.GlobalPosition, wat);
        stage.Film(new Shot(new Vector3(2, -28.3f, -148.6f), new Vector3(0, -28.45f, -143.8f)) { Seconds = 8, Fov = 36 });
        await stage.Say(wat, "Nine years I have been at this. I should have liked to see how it ends. You will have to look for me.", Mood.Sad);
        stage.Look(new Vector3(0, -30, -100), wat);
        wat.Stance = "Block";
        stage.Unbar();
        stage.Close(1, Compass.North);
        wat.Stance = "Block";
        wat.Place = null;
        wat.IsFighting = true;
        stage.Follow(CastId.Jory, CastId.Tam);
        stage.Bar(new Vector3(0, -30, -145.6f), new Vector3(20, 5, 0.6f), "I said go! Do not make me say it nicely!", wat);
        stage.Rouse(horde.Take(3), wat);
        stage.Chat((jory, "Run. Just run."));
        await stage.Reach(place => place.Z < -171);
        await Fall(stage);
    }

    private async Task Fall(Stage stage)
    {
        Hero hero = stage.Hero;
        Comrade wat = stage[CastId.Wat];
        Comrade jory = stage[CastId.Jory];
        Comrade tam = stage[CastId.Tam];
        stage.Open("the old man");
        stage.Unbar();
        wat.IsFighting = false;
        stage.Put(wat, new Vector3(0, -30, -144), Compass.South);
        wat.Stance = "Block";

        // The picture is on him alone while the old lot goes and the new one comes, both behind it.
        stage.Film(new Shot(new Vector3(0.7f, -28.4f, -142.6f), new Vector3(0, -28.5f, -144)) { Blend = 0, Seconds = 3, Fov = 40 });
        stage.World.Foes.ToList().ForEach(stage.World.Dismiss);
        Foe[] foes = stage.Bring(
            (CastId.Rusher, new Vector3(0.3f, -30, -141.8f), Compass.North),
            (CastId.Rusher, new Vector3(-1.5f, -30, -140.4f), Compass.North),
            (CastId.Rusher, new Vector3(1.7f, -30, -139.8f), Compass.North),
            (CastId.Rusher, new Vector3(-0.4f, -30, -138.6f), Compass.North),
            (CastId.Rusher, new Vector3(1, -30, -137), Compass.North));
        await stage.Wait(1.1f);
        stage.Film(new Shot(new Vector3(-3.2f, -28.6f, -146.6f), new Vector3(0, -28.8f, -143)) { To = new Vector3(-2.8f, -28.5f, -146.9f), Seconds = 7, Fov = 42 });
        await stage.Strike(foes[0], wat, HitResult.Blocked);
        stage.Send(foes[1], new Vector3(-1.5f, -30, -142.6f), 4.4f, Compass.North);
        await stage.Wait(0.25f);
        wat.Stance = null;
        await stage.Strike(wat, foes[0], HitResult.Killed);
        wat.Stance = "Block";
        await stage.Strike(foes[1], wat, HitResult.Blocked);
        stage.Send(foes[2], new Vector3(1.6f, -30, -143), 4.6f, Compass.North);
        stage.Send(foes[3], new Vector3(0.1f, -30, -141.9f), 4.6f, Compass.North);
        await stage.Say(wat, "Is that all of you?", Mood.Grim, BubbleShape.Shout);
        stage.Send(foes[4], new Vector3(1.4f, -30, -145.2f), 5, Compass.West);
        await stage.Strike(foes[3], wat, HitResult.Blocked);
        wat.Stance = "Overrun";
        stage.Film(new Shot(new Vector3(-0.8f, -28.2f, -147.4f), new Vector3(0, -28.9f, -143.6f)) { To = new Vector3(-0.7f, -27.8f, -148), Seconds = 5, Fov = 44 });
        await stage.Strike(foes[2], wat, HitResult.Blocked);
        await stage.Strike(foes[4], wat, HitResult.Killed);
        await stage.Wait(1.8f);
        stage.World.Foes.ToList().ForEach(stage.World.Dismiss);
        stage.Put(hero, new Vector3(0.9f, -30, -175), Compass.South);
        stage.Put(jory, new Vector3(-1.1f, -30, -174), Compass.South);
        stage.Put(tam, new Vector3(-0.3f, -30, -176.4f), Compass.South);
        stage.Film(new Shot(new Vector3(1.9f, -28.45f, -170.9f), new Vector3(-0.1f, -28.55f, -175)) { Seconds = 9, Fov = 42 });
        await stage.Wait(0.6f);
        await stage.Say(tam, "He had a bad knee. He never said.", Mood.Sad);
        await stage.Say(jory, "Three of us left.", Mood.Sad);
        await stage.Say(hero, "Then three of us run.", Mood.Grim);
        stage.Kit.Sounds.Play(Tune.Descent, 3);
        stage.Close(1, Compass.North);
        stage.World.Dismiss(wat);
        stage.Follow(CastId.Jory, CastId.Tam);
    }
}
