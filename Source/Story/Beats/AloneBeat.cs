namespace Markwardt.MaximumMight;

/// <summary>Alone: the undercroft, where one twin goes back for the other.</summary>
internal sealed class AloneBeat : IBeat
{
    /// <inheritdoc />
    public StoryPoint Point => StoryPoint.Alone;

    /// <inheritdoc />
    public Setting Setting => new(new Vector3(0, -34, -199.4f), Compass.North, VaultState.Before) { Squad = [CastId.Jory, CastId.Tam] };

    /// <inheritdoc />
    public void Prepare(Stage stage)
        => stage.Kit.Sounds.Play(Tune.Descent);

    /// <inheritdoc />
    public async Task Play(Stage stage)
    {
        Comrade jory = stage[CastId.Jory];
        Comrade tam = stage[CastId.Tam];
        stage.Title(Point);
        stage.Follow(CastId.Jory, CastId.Tam);
        stage.Chat((jory, "Water. I can hear water. Tam cannot swim."), (tam, "Neither can you."), (jory, "I was not going to bring it up."));
        await stage.Reach(place => place.Z < -231);
        await Fight(stage);
        await Part(stage);
    }

    private async Task Fight(Stage stage)
    {
        Comrade jory = stage[CastId.Jory];
        Comrade tam = stage[CastId.Tam];
        stage.Kit.Sounds.Play(Tune.FirstBlood, 1.2f);
        stage.Stay(CastId.Jory, CastId.Tam);
        stage.Command(true);
        stage.Bar(new Vector3(12.8f, -34, -235), new Vector3(0.6f, 5, 6), "Not with these at our backs!", jory);
        stage.Bar(new Vector3(0, -34, -223.6f), new Vector3(6, 5, 0.6f), "Not that way! There are more of them!", tam);
        Foe[] foes = await stage.Arrive((CastId.Rusher, new Vector3(0.8f, -34, -212), Compass.North), (CastId.Rusher, new Vector3(-0.8f, -34, -210), Compass.North), (CastId.Rusher, new Vector3(0, -34, -207.5f), Compass.North), (CastId.Rusher, new Vector3(0.8f, -34, -204.5f), Compass.North));

        // Old Wat has not let them by unharmed.
        foreach (Foe foe in foes)
        {
            foe.Health -= 40;
        }

        stage.Swarm(new Vector3(0, -33, -214));
        stage.Rouse([foes[0], foes[2]]);
        stage.Rouse([foes[1]], jory);
        stage.Rouse([foes[3]], tam);
        stage.Chat((tam, "Behind us!"));
        await stage.Beat(foes);
        stage.Command(false);
        stage.Unbar();
        stage.Kit.Sounds.Play(Noise.WarHorn, new Vector3(0, -33, -206), 3);
        stage.Swarm(new Vector3(0, -33, -210), 6);
        stage.Chat((jory, "That is all of them. To the door, quick!"));
        stage.Follow(CastId.Jory, CastId.Tam);
        await stage.Reach(place => place.X > 18);
    }

    private async Task Part(Stage stage)
    {
        Hero hero = stage.Hero;
        Comrade jory = stage[CastId.Jory];
        Comrade tam = stage[CastId.Tam];
        stage.Open("the twins");
        stage.Put(hero, new Vector3(20.6f, -34, -235.8f), Compass.East);
        stage.Put(jory, new Vector3(18.4f, -34, -234.3f), Compass.East);
        stage.Put(tam, new Vector3(13, -34, -235.3f), Compass.East);
        stage.Send(hero, new Vector3(22, -34, -235.9f), hero.JogSpeed, Compass.West);
        stage.Send(jory, new Vector3(19.8f, -34, -234.3f), hero.JogSpeed, Compass.West);
        stage.Send(tam, new Vector3(15, -34, -235.3f), hero.JogSpeed, Compass.East);

        // The picture looks ahead of them while the dark fills up behind it.
        stage.Film(new Shot(new Vector3(11.6f, -32.6f, -234.4f), new Vector3(20, -33, -235)) { Blend = 0, Seconds = 3, Fov = 42 });
        Foe[] foes = stage.Bring(
            (CastId.Rusher, new Vector3(6.6f, -34, -234), Compass.East),
            (CastId.Rusher, new Vector3(5.4f, -34, -236.4f), Compass.East),
            (CastId.Rusher, new Vector3(3.6f, -34, -233), Compass.East),
            (CastId.Rusher, new Vector3(3, -34, -235.4f), Compass.East),
            (CastId.Rusher, new Vector3(1.6f, -34, -237.4f), Compass.East),
            (CastId.Rusher, new Vector3(0.6f, -34, -234.2f), Compass.East));
        await stage.Wait(0.9f);
        stage.Film(new Shot(new Vector3(22.8f, -32.6f, -233.9f), new Vector3(14.6f, -33.1f, -235.2f)) { Seconds = 5, Fov = 40 });
        await stage.Wait(0.55f);

        // A hook out of the dark takes his leg.
        if (!stage.IsSkipping)
        {
            stage.Kit.Sounds.Play(Noise.Throw, new Vector3(9, -33, -235));
            stage.Kit.Sounds.Play(Noise.Chain, tam.GlobalPosition, 3);
        }

        stage.Land(tam, new Vector3(-1, 0, 0), HitResult.Landed);
        tam.Stay();
        tam.Stance = "Kneel";
        await stage.Wait(0.5f);
        stage.Look(tam.GlobalPosition, jory, hero);
        await stage.Shout(jory, "TAM!");
        stage.Film(new Shot(new Vector3(17.6f, -33.2f, -236.6f), new Vector3(15, -33.1f, -235.3f)) { Seconds = 6, Fov = 40 });
        await stage.Say(tam, "Go on. I am right behind you.", Mood.Hurt);
        stage.Look(hero.GlobalPosition, jory);
        stage.Film(stage.Over(new Vector3(22, -34, -235.9f), new Vector3(19.8f, -34, -234.3f), -0.8f, 12, 38));
        await stage.Say(jory, "In all our lives, he has never once left a room before me.", Mood.Sad);
        await stage.Say(jory, $"Take the stone, {stage.HeroName}. Do something clever with it.", Mood.Happy);
        stage.Film(new Shot(new Vector3(21.2f, -32.5f, -235.4f), new Vector3(15, -33, -235)) { To = new Vector3(19.4f, -32.5f, -235.2f), Seconds = 7, Fov = 40 });
        await stage.Go(jory, new Vector3(16.1f, -34, -234.5f), 4.6f, Compass.West);
        stage.Look(tam.GlobalPosition, jory);
        _ = stage.Perform(jory, "Reach");
        await stage.Wait(0.6f);
        tam.Stance = null;
        _ = stage.Perform(tam, "Reach");
        stage.Look(jory.GlobalPosition, tam);
        await stage.Wait(0.9f);

        for (int index = 0; index < foes.Length; index++)
        {
            stage.Send(foes[index], foes[index].GlobalPosition + new Vector3(4.6f, 0, 0), 1.7f, Compass.East);
        }

        stage.Swarm(new Vector3(8, -33, -235), 3);
        stage.Film(new Shot(new Vector3(18.6f, -32.9f, -235.9f), new Vector3(15.4f, -32.6f, -235)) { Seconds = 9, Fov = 40 });
        await stage.Say(jory, "Together, then.", Mood.Grim);
        await stage.Say(tam, "I said nothing.", Mood.Grim);
        await stage.Say(jory, "You thought it.", Mood.Happy);
        stage.Send(jory, new Vector3(10.4f, -34, -234.4f), hero.JogSpeed, Compass.West);
        stage.Send(tam, new Vector3(10.2f, -34, -235.8f), hero.JogSpeed, Compass.West);
        stage.Film(new Shot(new Vector3(20.4f, -32.6f, -235.2f), new Vector3(11, -33, -235)) { To = new Vector3(21.4f, -32.5f, -235.3f), Seconds = 5, Fov = 34 });
        await stage.Wait(0.8f);
        stage.Kit.Sounds.Play(Noise.ManRoar, new Vector3(12, -33, -235), 0, 1.05f);
        await stage.Wait(0.9f);
        stage.Kit.Sounds.Play(Noise.HitHeavy, new Vector3(10, -33, -235));
        _ = stage.Darken(0.7f);
        await stage.Wait(1);
        stage.Kit.Sounds.Play(Noise.ManDeath, new Vector3(12, -33, -235), 0, 1);
        await stage.Wait(0.9f);
        stage.Kit.Sounds.Play(Noise.ManDeath, new Vector3(12, -33, -235), 0, 0.96f);
        await stage.Wait(1);
        stage.World.Foes.ToList().ForEach(stage.World.Dismiss);
        stage.World.Dismiss(jory);
        stage.World.Dismiss(tam);
        stage.Put(hero, new Vector3(27.6f, -34, -235), Compass.East);
        hero.Gaze = null;
        hero.Mend(100);
        stage.Kit.Sounds.Play(Tune.Alone, 2);
        stage.Lighten(1.4f);
        stage.Film(new Shot(new Vector3(29.8f, -32.4f, -234.2f), new Vector3(27.6f, -32.5f, -235)) { To = new Vector3(29.6f, -32.4f, -234.3f), Seconds = 8, Fov = 40 });
        await stage.Wait(1.4f);
        await stage.Think("Six went in.", Mood.Sad);
        await stage.Wait(0.3f);
        stage.Close(1.2f, Compass.East);
    }
}
