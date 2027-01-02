namespace Markwardt.MaximumMight;

/// <summary>Alone: the undercroft, where one twin goes back for the other, and both bring the ceiling down on the swarm.</summary>
internal sealed class AloneBeat : IBeat
{
    /// <inheritdoc />
    public StoryPoint Point => StoryPoint.Alone;

    /// <inheritdoc />
    public Setting Setting => new(new Vector3(0, -34, -199.4f), Compass.North, VaultState.Before) { Squad = [CastId.Jory, CastId.Tam] };

    /// <inheritdoc />
    public void Prepare(Stage stage)
    {
        stage.Kit.Sounds.Play(Tune.Descent);
        stage.World.Shell.Enter(VaultArea.Causeway, VaultState.After);
        stage.Unbar();
        new HoldingBeat().BarBridge(stage);
    }

    /// <inheritdoc />
    public async Task Play(Stage stage)
    {
        Comrade jory = stage[CastId.Jory];
        Comrade tam = stage[CastId.Tam];
        stage.Title(Point);
        stage.Follow(CastId.Jory, CastId.Tam);
        stage.Chat((jory, "Is that water? Tam can't swim."), (tam, "Neither can you."));
        await stage.Reach(place => place.Z < -226.4f);
        await Fight(stage);
        await Part(stage);
    }

    // Two of them were faster than the rest, and come out of the door the three want to go through.
    private async Task Fight(Stage stage)
    {
        Comrade jory = stage[CastId.Jory];
        Comrade tam = stage[CastId.Tam];
        stage.Bar(new Vector3(12.8f, -34, -235), new Vector3(0.6f, 5, 6), "Look out! We have to deal with those two first!", jory);
        stage.Bar(new Vector3(0, -34, -222), new Vector3(6, 5, 0.6f), "Don't go back! The bridge is gone!", tam);
        Foe[] foes = await stage.Arrive((CastId.Rusher, new Vector3(18.6f, -34, -234.4f), Compass.West), (CastId.Rusher, new Vector3(20.6f, -34, -235.8f), Compass.West));
        stage.Kit.Sounds.Play(Tune.FirstBlood, 1.2f);
        stage.Kit.Sounds.Play(Noise.FoeGrowl, new Vector3(14, -33, -235), 5);
        stage.Stay(CastId.Jory, CastId.Tam);
        stage.Command(true);
        stage.Rouse([foes[0]], jory);
        stage.Rouse([foes[1]], tam);
        stage.Alarm((tam, "Look out! Ahead of us!"));
        await stage.Beat(foes);
        stage.Command(false);
        stage.Unbar();
        stage.Bar(new Vector3(0, -34, -222), new Vector3(6, 5, 0.6f), "Don't go back! The bridge is gone!", tam);
        stage.Kit.Sounds.Play(Noise.WarHorn, new Vector3(0, -33, -206), 3);
        stage.Swarm(new Vector3(0, -33, -210), 6);
        stage.Alarm((tam, "How did they get across? The bridge is gone!"), (jory, "They climbed! Get to the door!"));
        stage.Follow(CastId.Jory, CastId.Tam);
        stage.Bar(new Vector3(20, -34, -235), new Vector3(0.6f, 5, 6), "Wait for us!", jory);
        await stage.Listen();
        await stage.Reach(place => place.X > 14.6f);
    }

    // What holds up the ceiling over the door was put there by somebody in a hurry, a very long time ago.
    private async Task Part(Stage stage)
    {
        Hero hero = stage.Hero;
        World world = stage.World;
        Comrade jory = stage[CastId.Jory];
        Comrade tam = stage[CastId.Tam];
        Vector3 west = new(10.25f, -34, -232.75f);
        Vector3 east = new(10.25f, -34, -237.25f);
        stage.Open("the twins");
        stage.Unbar();
        stage.Put(hero, new Vector3(17, -34, -235.4f), Compass.East);
        stage.Put(jory, new Vector3(14.6f, -34, -234.2f), Compass.East);

        // Far enough back to be still running when the hook gets him.
        stage.Put(tam, new Vector3(3.4f, -34, -235.3f), Compass.East);
        stage.Send(hero, new Vector3(18.4f, -34, -235.6f), hero.JogSpeed, Compass.West);
        stage.Send(jory, new Vector3(16, -34, -234.2f), hero.JogSpeed, Compass.West);
        stage.Send(tam, new Vector3(10, -34, -235.3f), hero.JogSpeed * 0.8f, Compass.East);

        // The picture is on the two who are through already while the room behind it fills up.
        stage.Film(new Shot(new Vector3(12.4f, -32.5f, -234.6f), new Vector3(18, -32.9f, -235)) { Blend = 0, Seconds = 3, Fov = 44 });
        Foe[] foes = stage.Bring([.. Enumerable.Range(0, 9).Select(index => (index == 8 ? CastId.Thrower : CastId.Rusher, new Vector3(-1.8f + (index % 3 * 1.5f), -34, -224.6f + (index / 3 * 1.7f)), Compass.North))]);
        await stage.Wait(1);

        // A hook out of the dark takes his leg.
        stage.Film(new Shot(new Vector3(14.4f, -32.7f, -233.8f), new Vector3(9.4f, -33.2f, -235.3f)) { Seconds = 4, Fov = 44 });
        await stage.Wait(0.35f);

        if (!stage.IsSkipping)
        {
            stage.Kit.Sounds.Play(Noise.Throw, new Vector3(2, -33, -230));
            stage.Kit.Sounds.Play(Noise.Chain, tam.GlobalPosition, 3);
        }

        stage.Land(tam, new Vector3(1, 0, 0), HitResult.Landed);
        tam.Stay();
        tam.Stance = "LegHurt";
        await stage.Wait(0.5f);
        stage.Look(tam.GlobalPosition, jory, hero);
        stage.Feel(Mood.Hurt, tam);
        stage.Feel(Mood.Afraid, jory, hero);
        await stage.Shout(jory, "TAM!");
        Vector3 lame = tam.GlobalPosition;
        stage.Film(new Shot(lame + new Vector3(2.3f, 0.9f, -1.2f), lame + new Vector3(0, 0.8f, 0)) { Seconds = 6, Fov = 40 });
        await stage.Say(tam, "It's just my leg! Keep going, I'm right behind you!", Mood.Hurt);
        stage.Look(hero.GlobalPosition, jory);
        stage.Film(stage.Over(new Vector3(18.4f, -34, -235.6f), new Vector3(16, -34, -234.2f), -0.8f, 12, 38));
        await stage.Say(jory, "No, he's not. Ser Aldous told us to look after each other. I'm going back for him.", Mood.Sad);
        await stage.Say(jory, $"Go and get that relic, {stage.HeroName}. We'll catch up if we can.", Mood.Happy);
        stage.Film(new Shot(new Vector3(17.4f, -32.4f, -235.4f), new Vector3(9, -33, -235)) { To = new Vector3(15.6f, -32.4f, -235.2f), Seconds = 7, Fov = 42 });
        await stage.Go(jory, lame + new Vector3(1, 0, 0.7f), 5.6f, Compass.West);
        stage.Look(tam.GlobalPosition, jory);
        _ = stage.Perform(jory, "Reach");
        await stage.Wait(0.7f);
        tam.Stance = null;
        stage.Look(new Vector3(13.5f, -29, -235), jory, tam);

        for (int index = 0; index < foes.Length; index++)
        {
            stage.Send(foes[index], new Vector3(0.6f + (index % 3 * 1.4f), -34, -233.4f - (index / 3 * 1.6f)), 1.9f, Compass.East);
        }

        // Both of them see the same thing at the same time, as ever.
        stage.Swarm(new Vector3(0, -33, -232), 4);
        stage.Film(new Shot(new Vector3(6.4f, -33.1f, -236.8f), new Vector3(10.4f, -30.8f, -235)) { AtEnd = new Vector3(11, -29.4f, -234.8f), Seconds = 2.2f, Fov = 60 });
        stage.Kit.Sounds.Play(Noise.Crumble, new Vector3(11, -28, -235), 1);
        world.Effects.Dust(new Vector3(11, -28.6f, -235), 2);
        await stage.Wait(1.8f);
        stage.Film(new Shot(lame + new Vector3(1.9f, 1.4f, -1.8f), lame + new Vector3(0.2f, 1.35f, 0.2f)) { Seconds = 6, Fov = 42 });
        await stage.Say(tam, "Jory, look up. That ceiling's about to come down.", Mood.Calm);
        stage.Film(new Shot(lame + new Vector3(3.3f, 1.55f, -1.1f), lame + new Vector3(0.45f, 1.4f, 0.35f)) { To = lame + new Vector3(3, 1.55f, -0.9f), Seconds = 8, Fov = 38 });
        await stage.Say(jory, "Then let's bring it down on top of them.", Mood.Happy);
        stage.Look(tam.GlobalPosition, jory);
        stage.Look(jory.GlobalPosition, tam);
        await stage.Say(jory, "Together?");
        await stage.Say(tam, "Together.", Mood.Grim);
        stage.Send(jory, west, 4.6f, Compass.East);
        stage.Send(tam, east, 3.4f, Compass.East);
        await stage.Until(() => jory.Errand is null && tam.Errand is null);
        jory.Gaze = tam.Gaze = null;
        jory.TurnTo(Vector3.Right, 1, 99);
        tam.TurnTo(Vector3.Right, 1, 99);
        jory.Figure.Arm(false);
        tam.Figure.Arm(false);
        jory.Stance = tam.Stance = "Strain";
        stage.Kit.Sounds.Play(Noise.ManRoar, new Vector3(9, -33, -235), 0, 1.05f);

        for (int index = 0; index < foes.Length; index++)
        {
            stage.Send(foes[index], new Vector3(5.2f + (index % 3 * 1.3f), -34, -233.6f - (index / 3 * 1.4f)), 5.4f, Compass.East);
        }

        stage.Film(new Shot(new Vector3(14.6f, -32.7f, -235), new Vector3(8, -32.6f, -235)) { To = new Vector3(15.1f, -32.7f, -235), Seconds = 4, Fov = 56 });

        for (int index = 0; index < 3 && !stage.IsSkipping; index++)
        {
            await stage.Wait(0.42f);
            world.Add(new Debris(world, new Vector3(9 + index, -28.6f, -235 + ((index - 1) * 1.6f))));
            stage.Kit.Sounds.Play(Noise.Crumble, new Vector3(9.6f, -31, -235), 2);
            world.Camera.Shake(0.4f + (index * 0.2f));
        }

        await Bury(stage, foes);
        world.Dismiss(jory);
        world.Dismiss(tam);
        stage.Kit.Sounds.Play(Tune.Alone, 2);
        stage.Put(hero, new Vector3(22, -34, -235), Compass.West);
        hero.Mend(100);
        stage.Film(new Shot(new Vector3(19.4f, -32.7f, -234.2f), new Vector3(22, -32.7f, -235)) { To = new Vector3(19.6f, -32.6f, -234.3f), Seconds = 9, Fov = 42 });
        await stage.Wait(1.6f);
        await stage.Say(hero, "Jory? Tam?", Mood.Afraid);
        await stage.Wait(0.7f);
        await stage.Think("They're gone. They're all gone. It's just me now.", Mood.Sad);
        stage.Close(1.2f, Compass.West);
    }

    private async Task Bury(Stage stage, Foe[] foes)
    {
        World world = stage.World;

        if (stage.IsSkipping)
        {
            world.Shell.Enter(VaultArea.Undercroft, VaultState.After);
            foes.ToList().ForEach(world.Dismiss);
            return;
        }

        stage[CastId.Jory].Figure.Motion.Perform("HeaveBreak", 0.08f, 1, 0, -1, true);
        stage[CastId.Tam].Figure.Motion.Perform("HeaveBreak", 0.08f, 1, 0, -1, true);
        stage.Fly(stage[CastId.Jory], new Flight(stage[CastId.Jory].GlobalPosition + new Vector3(0.7f, 0, 0), 0.46f) { IsSteady = true });
        stage.Fly(stage[CastId.Tam], new Flight(stage[CastId.Tam].GlobalPosition + new Vector3(0.7f, 0, 0), 0.46f) { IsSteady = true });
        Rockfall fall = world.Add(new Rockfall(world, new Transform3D(new Basis(Vector3.Up, Compass.East), new Vector3(11.6f, -34, -235)), new Vector3(8, 6, 6), 6));
        fall.Drop();
        stage.Dressing.Life.Quake(1.5f);
        await stage.Wait(0.55f);

        foreach (Foe foe in foes)
        {
            foe.Suffer(new Hit(null, 1000, Vector3.Left, 3, true));
        }

        // From where he stands there is only dust.
        stage.Film(new Shot(new Vector3(20.4f, -32.5f, -235.3f), new Vector3(12, -32.4f, -235)) { To = new Vector3(21.6f, -32.6f, -235.4f), Seconds = 5, Fov = 48 });

        for (int index = 0; index < 9; index++)
        {
            world.Effects.Dust(new Vector3(13.6f + (index * 0.5f), -33.6f + (index % 3 * 1.1f), -235 + ((index % 2 == 0 ? 1 : -1) * 0.9f)), 3.6f);
            world.Camera.Shake(1.2f - (index * 0.09f));
            await stage.Wait(0.2f);
        }

        world.Shell.Enter(VaultArea.Undercroft, VaultState.After);
        world.Remove(fall);
        foes.ToList().ForEach(world.Dismiss);
        await stage.Wait(1.2f);
    }
}
