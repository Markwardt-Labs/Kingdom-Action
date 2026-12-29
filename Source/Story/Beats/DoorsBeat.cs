namespace Markwardt.MaximumMight;

/// <summary>Into the temple: the squad before the great doors, and the way down past the carvings.</summary>
internal sealed class DoorsBeat : IBeat
{
    /// <inheritdoc />
    public StoryPoint Point => StoryPoint.Doors;

    /// <inheritdoc />
    public Setting Setting => new(new Vector3(2.2f, 0, 8.6f), Compass.North, VaultState.Before) { Squad = [CastId.Fenn, CastId.Wat, CastId.Hob, CastId.Jory, CastId.Tam] };

    /// <inheritdoc />
    public void Prepare(Stage stage)
    {
    }

    /// <inheritdoc />
    public async Task Play(Stage stage)
    {
        await Arrive(stage);
        stage.Title(Point);
        stage.Chat((stage[CastId.Hob], "It is a very large door. Has anybody tried knocking?"), (stage[CastId.Wat], "Go on, then. Knock."));
        await stage.Offer(new Vector3(0, 1.6f, 0.2f), 3.4f, "Push the doors");
        await Enter(stage);
        await Descend(stage);
    }

    private async Task Arrive(Stage stage)
    {
        Hero hero = stage.Hero;
        Comrade fenn = stage[CastId.Fenn];
        Comrade wat = stage[CastId.Wat];
        Comrade hob = stage[CastId.Hob];
        Comrade jory = stage[CastId.Jory];
        Comrade tam = stage[CastId.Tam];
        stage.Open("arrival");
        stage.Kit.Sounds.Play(Tune.Descent, 2.5f);
        (Actor Who, Vector3 To)[] places =
        [
            (fenn, new Vector3(0.4f, 0, 6.2f)),
            (wat, new Vector3(-2, 0, 7.9f)),
            (hero, new Vector3(2.2f, 0, 8.6f)),
            (hob, new Vector3(3.9f, 0, 10.2f)),
            (jory, new Vector3(-3.7f, 0, 10.4f)),
            (tam, new Vector3(-2.6f, 0, 11.4f))
        ];

        foreach ((Actor who, Vector3 to) in places)
        {
            stage.Send(who, to, hero.JogSpeed, Compass.North);
        }

        stage.World.Sky.Lightning();
        stage.Kit.Sounds.Play(Noise.Thunder, -5);
        stage.Film(new Shot(new Vector3(-1.2f, 1.1f, 17.5f), new Vector3(0, 3.6f, 0)) { To = new Vector3(-0.8f, 1.5f, 14.6f), AtEnd = new Vector3(0, 5, 0), Seconds = 5.5f, Fov = 52 });
        await stage.Wait(2.2f);
        stage.World.Sky.Lightning();
        await stage.Wait(0.8f);
        stage.Kit.Sounds.Play(Noise.Thunder, -7);
        await stage.Wait(1.6f);
        stage.Film(new Shot(new Vector3(-1.9f, 1.72f, 3), new Vector3(1.1f, 1.5f, 9)) { To = new Vector3(-1.2f, 1.7f, 2.7f), Seconds = 14, Fov = 44 });
        await stage.Say(fenn, "There. The Founder's Vault. Nobody has opened those doors in living memory.");
        stage.Look(hob.GlobalPosition, fenn, wat);
        stage.Look(fenn.GlobalPosition, hob);
        stage.Film(new Shot(new Vector3(4.2f, 1.6f, 6.8f), new Vector3(3.8f, 1.35f, 10.2f)) { To = new Vector3(4.1f, 1.6f, 7.1f), Seconds = 6, Fov = 38 });
        await stage.Say(hob, "Nobody was invited, ser. I would like that remembered.", Mood.Afraid);
        stage.Film(new Shot(new Vector3(0.7f, 1.6f, 10), new Vector3(-2, 1.3f, 7.9f)) { To = new Vector3(0.5f, 1.6f, 9.8f), Seconds = 6, Fov = 38 });
        await stage.Say(wat, "Breathe through your nose, Hob. You will talk less.");
        Vector3 aside = new(0.6f, 0, -0.65f);
        stage.Look(tam.GlobalPosition + aside, jory);
        stage.Look(jory.GlobalPosition + aside, tam);
        stage.Film(new Shot(new Vector3(-1.1f, 1.6f, 8.6f), new Vector3(-3.15f, 1.4f, 10.9f)) { To = new Vector3(-1.2f, 1.6f, 8.75f), Seconds = 8, Fov = 38 });
        await stage.Say(jory, "Tam says it looked bigger in the stories.", Mood.Happy);
        await stage.Say(tam, "I said nothing.");
        await stage.Say(jory, "You thought it.", Mood.Sly);
        stage.Look(jory.GlobalPosition, fenn);
        stage.Film(stage.Over(jory.GlobalPosition, new Vector3(0.4f, 0, 6.2f), -0.7f));
        await stage.Say(fenn, "You two. Your father asked me to keep one of you at home. I could not choose, and I could not have pried you apart.", Mood.Happy);
        stage.Film(new Shot(new Vector3(-1.1f, 1.6f, 8.6f), new Vector3(-3.15f, 1.4f, 10.9f)) { Seconds = 8, Fov = 38 });
        await stage.Say(tam, "He would have sent Jory.");
        await stage.Say(jory, "He would have kept Jory.", Mood.Sly);
        stage.Look(new Vector3(2.2f, 0, 8.6f), fenn);
        stage.Film(stage.Over(new Vector3(0.4f, 0, 6.2f), new Vector3(2.2f, 0, 8.6f), -0.7f));
        await stage.Say(hero, "And if it is only a story?");
        stage.Film(stage.Over(new Vector3(2.2f, 0, 8.6f), new Vector3(0.4f, 0, 6.2f)));
        await stage.Say(fenn, $"Then we will have been out of the wind for an hour. Come, {stage.HeroName}. Yours are the best shoulders for a door.", Mood.Happy);
        stage.Close(1.2f);
        March march = new(stage.World, [new(0.4f, 0, 6.2f), new(-0.6f, 0, 2.6f)],
        [
            (fenn, 0, new Vector3(-1.2f, 0, 1.3f)),
            (wat, 0, new Vector3(-2.6f, 0, 4.4f)),
            (hob, 0, new Vector3(2.8f, 0, 4.8f)),
            (jory, 0, new Vector3(-1.2f, 0, 5.8f)),
            (tam, 0, new Vector3(0.4f, 0, 6.2f))
        ]);
        _ = stage.Lead(march, _ => false);
    }

    private async Task Enter(Stage stage)
    {
        Hero hero = stage.Hero;
        Comrade fenn = stage[CastId.Fenn];
        Comrade wat = stage[CastId.Wat];
        Comrade hob = stage[CastId.Hob];
        Comrade jory = stage[CastId.Jory];
        Comrade tam = stage[CastId.Tam];
        stage.Open("doors");
        stage.Send(wat, new Vector3(-2.6f, 0, 4.4f), 3, Compass.North);
        stage.Send(hob, new Vector3(2.8f, 0, 4.8f), 3, Compass.North);
        stage.Send(jory, new Vector3(-1.2f, 0, 5.8f), 3, Compass.North);
        stage.Send(tam, new Vector3(0.4f, 0, 6.2f), 3, Compass.North);
        stage.Send(fenn, new Vector3(-1.2f, 0, 0.55f), 3, Compass.North);
        stage.Film(new Shot(new Vector3(3.6f, 1.3f, 4.4f), new Vector3(0, 2, 0)) { To = new Vector3(3, 1.4f, 3.6f), Seconds = 5, Fov = 46 });
        await stage.Go(hero, new Vector3(1.2f, 0, 0.55f), 2.4f, Compass.North);
        hero.Stance = fenn.Stance = "Push";
        await stage.Wait(0.9f);
        stage.Kit.Sounds.Play(Noise.ManEffort, hero.GlobalPosition);
        stage.Dressing.Doors.Swing(1, stage.IsSkipping ? 0.01f : 4.6f);
        await stage.Wait(0.7f);
        stage.Film(new Shot(new Vector3(0, 0.9f, -9.5f), new Vector3(0, 2.1f, 0)) { To = new Vector3(0, 1.5f, -7.6f), Seconds = 5.5f, Fov = 48 });
        stage.World.Seen = VaultArea.Gatehall;
        await stage.Wait(2.6f);
        hero.Stance = fenn.Stance = null;
        stage.World.Sky.Lightning();
        await stage.Wait(1.2f);
        stage.Kit.Sounds.Play(Noise.WarHorn, -5);
        await stage.Wait(1.5f);
        stage.World.Seen = null;
        stage.Look(new Vector3(0, 0, 40), wat, hob, jory, tam, fenn, hero);
        stage.Film(new Shot(new Vector3(-1.2f, 1.75f, 1.5f), new Vector3(-2, 1.45f, 4.6f)) { Seconds = 6, Fov = 46 });
        await stage.Say(wat, "That is a Chain horn. They have found our trail.", Mood.Grim);
        await stage.Say(fenn, "Inside. Everybody.", Mood.Grim);
        stage.World.Seen = VaultArea.Gatehall;
        stage.Film(new Shot(new Vector3(3.6f, 1.6f, -8.4f), new Vector3(0, 1.6f, -1)) { To = new Vector3(3.2f, 1.9f, -9.4f), Seconds = 9, Fov = 50 });
        stage.Send(wat, new Vector3(-2.4f, 0, -7.4f), hero.JogSpeed, Compass.North);
        stage.Send(jory, new Vector3(-3.1f, 0, -6), hero.JogSpeed, Compass.North);
        stage.Send(tam, new Vector3(-0.8f, 0, -8.6f), hero.JogSpeed, Compass.North);
        stage.Send(hob, new Vector3(2.6f, 0, -6), hero.JogSpeed, Compass.South);
        stage.Send(hero, new Vector3(0.9f, 0, -5.4f), hero.JogSpeed, Compass.South);

        // He is the last one through.
        await stage.Wait(0.8f);
        await stage.Go(fenn, new Vector3(-1, 0, -4.6f), hero.JogSpeed, Compass.South);
        stage.Dressing.Doors.Swing(0, stage.IsSkipping ? 0.01f : 2.2f);
        await stage.Wait(2.2f);

        if (!stage.IsSkipping)
        {
            stage.Kit.Sounds.Play(Noise.DoorSlam, new Vector3(0, 2, -0.6f));
            stage.World.Camera.Shake(0.5f);
            stage.World.Effects.Dust(new Vector3(0, 0, -1.4f), 2);
        }

        await stage.Wait(0.8f);
        stage.Look(fenn.GlobalPosition, hob, hero);
        stage.Film(new Shot(new Vector3(3.9f, 1.6f, -9.3f), new Vector3(0.7f, 1.45f, -5.3f)) { To = new Vector3(3.7f, 1.6f, -9.1f), Seconds = 9, Fov = 40 });
        await stage.Say(hob, "So now we are locked in, with whatever is in here.", Mood.Afraid);
        stage.Look(hob.GlobalPosition, fenn);
        await stage.Say(fenn, "And they are locked out, for as long as it lasts. One thing at a time, Hob.");
        stage.Look(wat.GlobalPosition, fenn);
        await stage.Say(fenn, "Wat. That leg is stiffening. Walk beside me, and lean if you need to.");
        await stage.Say(wat, "I will walk beside you, ser. I will not be leaning.", Mood.Grim);
        stage.World.Seen = null;
        stage.Close(1.1f, Compass.North);
    }

    private async Task Descend(Stage stage)
    {
        Hero hero = stage.Hero;
        Comrade fenn = stage[CastId.Fenn];
        Comrade wat = stage[CastId.Wat];
        Comrade hob = stage[CastId.Hob];
        Comrade jory = stage[CastId.Jory];
        Comrade tam = stage[CastId.Tam];
        March march = new(stage.World, [new(0, 0, -4), new(0, 0, -20), new(0, -3, -28), new(0, -6, -36), new(0, -6, -60), new(0, -6, -82), new(-3, -6, -84.3f), new(-9, -6, -84.4f)],
        [
            (fenn, 0, new Vector3(-11.6f, -6, -85)),
            (wat, -0.8f, new Vector3(-10.4f, -6, -83.8f)),
            (hob, 0.8f, new Vector3(-9, -6, -85)),
            (jory, -0.8f, new Vector3(-7.6f, -6, -83.8f)),
            (tam, 0.8f, new Vector3(-6.4f, -6, -85))
        ]);
        Task led = stage.Lead(march, place => place.Z < -82.6f);
        await stage.Reach(place => place.Z < -13);
        stage.Chat((hob, "The torches are burning."), (wat, "I can see that."), (hob, "Who lit the torches?"), (wat, "Walk faster, Hob."));
        await stage.Reach(place => place.Z < -38);
        stage.Chat((fenn, "Look at these walls. Somebody wanted this remembered."), (jory, "Who is the one with the pick?"), (fenn, "I could not tell you. A mason, by the look of him."), (hob, "Nobody ever carves anybody like me."));
        await stage.Reach(place => place.Z < -55);
        stage.Chat((wat, "And those are the big ones, running. I like that part."), (fenn, "So do I. Whatever he did to them, it worked."), (tam, "What is it he is holding up?"), (fenn, "What we came for, I should think."), (hero, "(Let it be Fenn who picks it up. Please.)"));
        await stage.Reach(place => place.Z < -73);
        stage.Kit.Sounds.Play(Noise.DoorSlam, new Vector3(0, -3, -50), 6);
        stage.Swarm(new Vector3(0, -3, -44), -4);
        stage.World.Camera.Shake(0.45f);
        stage.Chat((wat, "That was the door."), (fenn, "Then we run."));
        await led;
    }
}
