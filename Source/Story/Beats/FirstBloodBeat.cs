namespace Markwardt.MaximumMight;

/// <summary>First blood: the first of the Chain legion on the balcony of the great stair, and the knight who shuts himself on it with their headsman.</summary>
internal sealed class FirstBloodBeat : IBeat
{
    /// <inheritdoc />
    public StoryPoint Point => StoryPoint.FirstBlood;

    /// <inheritdoc />
    public Setting Setting => new(new Vector3(0, -6, -83.6f), Compass.North, VaultState.Before) { Squad = [CastId.Fenn, CastId.Wat, CastId.Hob, CastId.Jory, CastId.Tam] };

    /// <inheritdoc />
    public void Prepare(Stage stage)
        => stage.Kit.Sounds.Play(Tune.Descent);

    /// <inheritdoc />
    public async Task Play(Stage stage)
    {
        stage.Title(Point);
        March march = new(stage.World, [new(0, -6, -82), new(-3, -6, -84.3f), new(-12.7f, -6, -84.5f), new(-12.7f, -12, -107.4f), new(-9.6f, -12, -109.6f), new(3, -18, -109.6f)],
        [
            (stage[CastId.Fenn], 0, new Vector3(6.2f, -18, -106.6f)),
            (stage[CastId.Wat], -0.7f, new Vector3(9.2f, -18, -110.4f)),
            (stage[CastId.Hob], 0.7f, new Vector3(10.4f, -18, -107.8f)),
            (stage[CastId.Jory], -0.7f, new Vector3(10.8f, -18, -105.4f)),
            (stage[CastId.Tam], 0.7f, new Vector3(12, -18, -104.4f))
        ]);
        Task led = stage.Lead(march, place => place.Y < -17.2f && place.X > 4.6f);
        stage.Chat((stage[CastId.Jory], "Who builds a stair this long?"), (stage[CastId.Tam], "Somebody who only meant to go down once."));
        await stage.Reach(place => place.Y < -11.6f);
        stage.Swarm(new Vector3(-6, -5, -84), -6);
        stage.Chat((stage[CastId.Hob], "I can hear them. Can anybody else hear them?"), (stage[CastId.Wat], "Everybody can hear them, Hob."));
        await led;
        Foe[] first = await Meet(stage);
        await Swing(stage, first);
        Foe headsman = await Part(stage);
        await Hold(stage, headsman);
    }

    private async Task<Foe[]> Meet(Stage stage)
    {
        Hero hero = stage.Hero;
        Comrade fenn = stage[CastId.Fenn];
        Comrade wat = stage[CastId.Wat];
        Comrade hob = stage[CastId.Hob];
        stage.Open("first blood");
        stage.Send(hero, new Vector3(7.4f, -18, -108.6f), hero.JogSpeed, Compass.West);
        stage.Send(fenn, new Vector3(6.2f, -18, -106.6f), hero.JogSpeed, Compass.West);
        stage.Send(wat, new Vector3(9.2f, -18, -110.4f), hero.JogSpeed, Compass.West);
        stage.Send(hob, new Vector3(10.4f, -18, -107.8f), hero.JogSpeed, Compass.West);
        stage.Send(stage[CastId.Jory], new Vector3(10.8f, -18, -105.4f), hero.JogSpeed, Compass.West);
        stage.Send(stage[CastId.Tam], new Vector3(12, -18, -104.4f), hero.JogSpeed, Compass.West);

        // The picture is on the squad while the first of them come in behind it.
        stage.Film(new Shot(new Vector3(3.6f, -16.4f, -108.4f), new Vector3(9, -16.8f, -107.2f)) { Blend = 0, To = new Vector3(3.9f, -16.4f, -108.3f), Seconds = 3, Fov = 46 });
        Foe[] foes = stage.Bring((CastId.Rusher, new Vector3(-7.4f, -12.8f, -109), Compass.East), (CastId.Rusher, new Vector3(-8.5f, -12.3f, -110.5f), Compass.East));
        stage.Send(foes[0], new Vector3(2.2f, -17.6f, -108.8f), 4.4f, Compass.East);
        stage.Send(foes[1], new Vector3(1, -17, -110.4f), 4.2f, Compass.East);
        stage.Kit.Sounds.Play(Tune.FirstBlood, 0.8f);
        stage.Kit.Sounds.Play(Noise.FoeGrowl, foes[0].GlobalPosition, 4);
        await stage.Wait(1.4f);
        stage.Film(new Shot(new Vector3(9.8f, -15.4f, -104.6f), new Vector3(-3, -15, -110)) { To = new Vector3(9.2f, -15.7f, -105), Seconds = 4, Fov = 50 });
        await stage.Wait(2.2f);
        stage.Film(new Shot(new Vector3(3.4f, -16.6f, -108.4f), new Vector3(8, -16.6f, -108.3f)) { To = new Vector3(3.1f, -16.5f, -108.8f), Seconds = 10, Fov = 46 });
        await stage.Say(hob, "Only two. That is not so bad.", Mood.Afraid);
        await stage.Say(wat, "Those are the two who run fastest.");
        stage.Look(hob.GlobalPosition, fenn);
        await stage.Say(fenn, "You are allowed to be frightened, Hob. Go and be frightened next to Wat.");
        stage.Look(new Vector3(7.4f, -18, -108.6f), fenn);
        stage.Film(stage.Over(new Vector3(7.4f, -18, -108.6f), new Vector3(6.2f, -18, -106.6f), -0.7f));
        await stage.Say(fenn, $"{stage.HeroName}, the left one is yours. Keep your feet under you, and do not stop to admire your own swing.");
        stage.Look(foes[0].GlobalPosition, fenn);
        stage.Film(new Shot(new Vector3(4.9f, -16.5f, -107.6f), new Vector3(7.4f, -16.45f, -108.6f)) { Seconds = 4, Fov = 38 });
        await stage.Say(hero, "No danger of that, ser.", Mood.Grim);
        stage.Close(0.9f, Compass.West);
        return foes;
    }

    private async Task Swing(Stage stage, Foe[] first)
    {
        Hero hero = stage.Hero;
        Comrade fenn = stage[CastId.Fenn];
        stage.Stay(CastId.Fenn, CastId.Wat, CastId.Hob, CastId.Jory, CastId.Tam);
        Shut(stage);
        hero.IsKept = true;
        fenn.IsFighting = true;
        fenn.Foe = first[1];
        stage.Rouse([first[0]]);
        stage.Rouse([first[1]], fenn);
        stage.Hint("Attack", stage.Kit.Keys.Light);
        await stage.Beat(first);
        stage.Unhint();
        stage.Chat((fenn, "Good. Ugly, but good."));
        await stage.World.Clock.Wait(1.6f);
        hero.IsKept = false;
        hero.Mend(60);
        Foe[] more = await stage.Reinforce("more of them", stage[CastId.Wat], "More of them. Together, now.", (CastId.Rusher, new Vector3(-7.6f, -12.7f, -109), Compass.East), (CastId.Rusher, new Vector3(-8.4f, -12.3f, -110.6f), Compass.East), (CastId.Rusher, new Vector3(-8.6f, -12.2f, -108.4f), Compass.East));
        stage.Command(true);
        stage.Rouse([more[0]]);
        stage.Rouse([more[1]], fenn);
        stage.Rouse([more[2]], stage[CastId.Wat]);
        _ = stage.Teach("Lock on to an enemy", () => stage.World.Camera.Target is not null, 9, stage.Kit.Keys.Lock);
        await stage.Beat(more);
        stage.Command(false);
        await stage.World.Clock.Wait(0.9f);
    }

    // Somebody has to stay.
    private async Task<Foe> Part(Stage stage)
    {
        Hero hero = stage.Hero;
        Comrade fenn = stage[CastId.Fenn];
        Comrade wat = stage[CastId.Wat];
        Comrade hob = stage[CastId.Hob];
        Comrade jory = stage[CastId.Jory];
        Comrade tam = stage[CastId.Tam];
        Portcullis gate = stage.Dressing.StairGate;
        stage.Open("the headsman");
        stage.Unbar();
        stage.Kit.Sounds.Play(Noise.WarHorn, new Vector3(-6, -8, -96), 2);

        // All of them look up at the horn before what it was for is seen.
        stage.Film(new Shot(new Vector3(4.4f, -16.4f, -108), new Vector3(10, -16.7f, -104.6f)) { Blend = 0, Seconds = 3, Fov = 46 });
        Foe headsman = stage.Bring((CastId.Headsman, new Vector3(-5, -14.2f, -109.7f), Compass.East))[0];
        stage.Send(headsman, new Vector3(4.6f, -18, -107.4f), 2.3f, Compass.East);
        stage.Send(fenn, new Vector3(9.4f, -18, -104.6f), hero.JogSpeed, Compass.West);
        stage.Send(hero, new Vector3(12.2f, -18, -102.8f), hero.JogSpeed, Compass.West);
        stage.Send(wat, new Vector3(11.5f, -18, -101.8f), hero.JogSpeed, Compass.West);
        stage.Send(hob, new Vector3(13.4f, -18, -103), hero.JogSpeed, Compass.West);
        stage.Send(jory, new Vector3(12.8f, -18, -101.4f), hero.JogSpeed, Compass.West);
        stage.Send(tam, new Vector3(14.2f, -18, -101.6f), hero.JogSpeed, Compass.West);
        await stage.Wait(1.2f);
        stage.Film(new Shot(new Vector3(6.2f, -17.3f, -105.6f), new Vector3(-2, -14.8f, -109.7f)) { To = new Vector3(6.6f, -17.4f, -105.2f), AtEnd = new Vector3(2, -15.8f, -108.6f), Seconds = 4.5f, Fov = 46 });

        // Each of his steps is felt before he is seen clearly.
        for (int step = 0; step < 6; step++)
        {
            await stage.Wait(0.65f);

            if (!stage.IsSkipping)
            {
                stage.Kit.Sounds.Play(Noise.StepHeavy, headsman.GlobalPosition, 6, 0.6f);
                stage.World.Camera.Shake(0.14f);
            }
        }

        stage.Film(new Shot(new Vector3(8.2f, -17.5f, -105.6f), new Vector3(4.6f, -16.4f, -107.4f)) { To = new Vector3(7.8f, -17.5f, -105.8f), Seconds = 5, Fov = 44 });
        stage.Look(fenn.GlobalPosition, headsman);

        if (!stage.IsSkipping)
        {
            stage.Kit.Sounds.Play(Noise.FoeGrowl, headsman.GlobalPosition, 6, headsman.Kind.Pitch);
        }

        await stage.Perform(headsman, "Taunt");
        stage.Film(stage.Face(new Vector3(13.4f, -18, -103), Compass.West, 0.3f, 2.1f));
        await stage.Say(hob, "Ser. That one is bigger than the stair.", Mood.Afraid);
        stage.Film(stage.Face(new Vector3(11.5f, -18, -101.8f), Compass.West, -0.3f, 2.2f));
        await stage.Say(wat, "Iron headsman. One of those held Gallow Bridge. Nine of us never got past it.", Mood.Grim);
        stage.Look(hero.GlobalPosition, fenn);
        stage.Film(stage.Face(new Vector3(9.4f, -18, -104.6f), 0.87f, -0.25f, 2.4f));
        await stage.Say(fenn, "Then he is mine. Through the gate. All of you, now.", Mood.Grim);
        await stage.Say(wat, "We can take him together, ser.", Mood.Grim);
        stage.Look(wat.GlobalPosition, fenn);
        await stage.Say(fenn, "We could not take one with thirty. Take them down, Wat. That was not a question.");

        stage.Film(new Shot(new Vector3(8.4f, -15.8f, -105.4f), new Vector3(12.6f, -17.6f, -99.6f)) { Seconds = 5, Fov = 48 });
        // Errands go straight, so each of them gathered where the straight way down passes between the posts.
        stage.Send(hero, new Vector3(12.7f, -18.7f, -98.7f), hero.JogSpeed, Compass.North);
        stage.Send(wat, new Vector3(11.6f, -19.6f, -96.8f), hero.JogSpeed, Compass.North);
        stage.Send(hob, new Vector3(13.7f, -19.8f, -96.4f), hero.JogSpeed, Compass.North);
        stage.Send(jory, new Vector3(11.8f, -20.4f, -95.2f), hero.JogSpeed, Compass.North);
        stage.Send(tam, new Vector3(13.6f, -20.6f, -94.8f), hero.JogSpeed, Compass.North);
        stage.Send(fenn, new Vector3(11.2f, -18, -101.2f), 3, Compass.West);
        await stage.Wait(2.2f);

        // One cut through the rope, and it falls.
        stage.Film(new Shot(new Vector3(13.4f, -16.1f, -106.6f), new Vector3(12, -16.3f, -100.4f)) { Seconds = 4, Fov = 50 });
        Task cut = stage.Perform(fenn, "Swing");
        await stage.Wait(0.45f);

        if (!stage.IsSkipping)
        {
            stage.World.Show(HitResult.Blocked, new Vector3(10.6f, -16.8f, -100.6f), Vector3.Left, false);
            stage.Kit.Sounds.Play(Noise.Chain, gate.GlobalPosition, 3);
        }

        gate.Drop();

        if (stage.IsSkipping)
        {
            gate.Shut();
        }

        await cut;
        await stage.Wait(0.8f);
        stage.Send(fenn, new Vector3(11.8f, -18, -101.4f), 2, Compass.South);
        stage.Look(fenn.GlobalPosition, hero, wat, hob, jory, tam);
        stage.Film(new Shot(new Vector3(12.9f, -17.3f, -98.4f), new Vector3(11.8f, -16.4f, -101.5f)) { To = new Vector3(12.7f, -17.3f, -98.7f), Seconds = 14, Fov = 42 });
        await stage.Say(hob, "Ser! Open it!", Mood.Afraid);
        await stage.Say(fenn, "Jory, Tam. Whichever of you is faster down there, you wait for the other.");
        await stage.Say(fenn, $"{stage.HeroName}. When you find it, do not let Hob carry it.", Mood.Happy);
        stage.Film(new Shot(new Vector3(13, -17.3f, -99.6f), new Vector3(13.7f, -18.4f, -96.4f)) { Seconds = 6, Fov = 40 });
        await stage.Say(hob, "That is fair.", Mood.Sad);

        stage.Film(new Shot(new Vector3(12.3f, -15.9f, -108.6f), new Vector3(12.1f, -17, -101)) { To = new Vector3(12.2f, -16.2f, -107.8f), Seconds = 6, Fov = 48 });
        stage.Send(headsman, new Vector3(10.9f, -18, -102.3f), 2.6f, Compass.East);
        stage.Send(fenn, new Vector3(13.4f, -18, -102.3f), 2, Compass.West);
        await stage.Wait(2.6f);
        await stage.Say(fenn, "Now then. You and I.", Mood.Calm);

        if (stage.IsSkipping)
        {
            stage.Put(headsman, new Vector3(10.9f, -18, -102.3f), Compass.East);
            stage.Put(fenn, new Vector3(13.4f, -18, -102.3f), Compass.West);
        }

        stage.Put(hero, hero.GlobalPosition, Compass.North);
        stage.World.Path.Begin(hero.GlobalPosition, Vector3.Forward);
        stage.Close(1.2f, Compass.North);
        stage.Follow(CastId.Wat, CastId.Hob, CastId.Jory, CastId.Tam);
        fenn.Place = null;
        return headsman;
    }

    private async Task Hold(Stage stage, Foe headsman)
    {
        Comrade fenn = stage[CastId.Fenn];
        Duel duel = stage.World.Add(new Duel(stage.World, fenn, headsman, new Vector3(12.15f, -18, -102.3f)), VaultArea.GreatStair);
        stage.Chat((stage[CastId.Wat], "He shut it for a reason. Down!"));
        Task gone = stage.Reach(place => place.Z > -92.8f);
        (CastId Who, string Text)[] calls = [(CastId.Hob, "I cannot watch this. I cannot stop watching this."), (CastId.Fenn, "What are you gawping at? Down!"), (CastId.Wat, "He is buying us time. Do not spend it here!")];
        int called = 0;
        double callAt = stage.World.Clock.Now + 9;

        while (!gone.IsCompleted)
        {
            // Whoever stays to watch is told so for as long as it takes.
            if (stage.World.Clock.Now > callAt)
            {
                (CastId who, string text) = calls[called++ % calls.Length];
                stage.Chat((stage[who], text));
                callAt = stage.World.Clock.Now + 9;
            }

            await stage.World.Clock.Wait(0.2f);
        }

        await gone;
        stage.World.Remove(duel);
        await Fall(stage, headsman);
        await stage.Reach(place => place.Y < -28 && place.Z < -112.4f);
        stage.Dressing.StairGate.Beater = null;
        stage.World.Dismiss(headsman);
        stage.World.Dismiss(fenn);
    }

    private async Task Fall(Stage stage, Foe headsman)
    {
        Hero hero = stage.Hero;
        Comrade fenn = stage[CastId.Fenn];
        Comrade wat = stage[CastId.Wat];
        Comrade hob = stage[CastId.Hob];
        Comrade jory = stage[CastId.Jory];
        Comrade tam = stage[CastId.Tam];
        stage.Open("the knight");
        fenn.Stance = headsman.Stance = null;
        stage.Kit.Sounds.Play(Tune.Fall, 1.5f);
        stage.Put(fenn, new Vector3(13.4f, -18, -102.3f), Compass.West);
        stage.Put(headsman, new Vector3(10.9f, -18, -102.3f), Compass.East);
        stage.Put(hero, new Vector3(12.7f, -20.4f, -95.2f), Compass.North);
        stage.Put(wat, new Vector3(11.5f, -20, -96), Compass.North);
        stage.Put(hob, new Vector3(13.8f, -20.1f, -95.8f), Compass.North);
        stage.Put(jory, new Vector3(11.6f, -21.2f, -93.6f), Compass.North);
        stage.Put(tam, new Vector3(13.8f, -21.3f, -93.4f), Compass.North);
        Vector3 gate = stage.Dressing.StairGate.GlobalPosition;
        stage.Look(gate, hero, wat, hob, jory, tam);

        stage.Film(new Shot(new Vector3(12.2f, -16, -108), new Vector3(12.1f, -17, -101.6f)) { To = new Vector3(12.2f, -16.3f, -107.2f), Seconds = 7, Fov = 46 });
        await stage.Strike(headsman, fenn, HitResult.Blocked, "Attack2");
        fenn.Thrust = Vector3.Right * 3;
        await stage.Wait(0.9f);
        await stage.Strike(fenn, headsman, HitResult.Blocked, "Swing");
        _ = stage.Perform(headsman, "GuardHit");
        await stage.Wait(0.8f);

        // The stroke that nothing stops.
        stage.Film(new Shot(new Vector3(12.3f, -16.5f, -107.2f), new Vector3(12.1f, -16.9f, -102.3f)) { To = new Vector3(12.3f, -16.6f, -106.6f), Seconds = 6, Fov = 44 });
        await stage.Strike(headsman, fenn, HitResult.Landed);
        await stage.Perform(fenn, "Fall", true, 1.2f);

        if (!stage.IsSkipping)
        {
            // He is down on his knees and his sword, and no further yet.
            fenn.Figure.Motion.Perform("Fall", 0, 0, 1.3f, -1, true);
        }

        stage.Film(new Shot(new Vector3(12.2f, -17.2f, -97.8f), new Vector3(12.6f, -19.1f, -95.6f)) { Seconds = 4, Fov = 46 });
        await stage.Shout(hob, "SER ALDOUS!");

        stage.Look(gate, fenn);
        stage.Film(new Shot(new Vector3(12.2f, -17, -100.8f), new Vector3(13.4f, -17.1f, -102.3f)) { To = new Vector3(12.4f, -17, -100.9f), Seconds = 10, Fov = 40 });
        await stage.Say(fenn, "Do not stop for me! Finish the mission!", Mood.Roaring, BubbleShape.Shout);
        await stage.Say(fenn, "WHATEVER IT COSTS! DO YOU HEAR ME? WHATEVER IT COSTS!", Mood.Roaring, BubbleShape.Shout);

        stage.Film(new Shot(new Vector3(11.8f, -16.3f, -107), new Vector3(12.1f, -16.8f, -102.3f)) { Seconds = 5, Fov = 44 });
        stage.Look(fenn.GlobalPosition, headsman);
        await stage.Strike(headsman, fenn, HitResult.Landed);

        if (!stage.IsSkipping)
        {
            stage.Kit.Sounds.Play(Noise.ManDeath, fenn.GlobalPosition, 0, fenn.Member.Pitch);
            fenn.Figure.Motion.Perform("Fall", 0.1f, 1, 1.3f, -1, true);
        }

        await stage.Wait(1.8f);
        fenn.LieDead();

        stage.Film(new Shot(new Vector3(13.5f, -18.3f, -97), new Vector3(12, -16.7f, -101.6f)) { To = new Vector3(13.3f, -18.3f, -97.4f), Seconds = 12, Fov = 46 });
        await stage.Go(headsman, new Vector3(12.3f, -18, -101.6f), 2.4f, Compass.South);
        stage.Dressing.StairGate.Beater = headsman;
        await stage.Wait(2.6f);
        await stage.Say(wat, "You heard him. We finish it. Move.", Mood.Grim);
        await stage.Think("It was supposed to be him.", Mood.Sad);

        stage.Put(hero, hero.GlobalPosition, Compass.South);
        stage.World.Path.Begin(hero.GlobalPosition, Vector3.Back);
        stage.Kit.Sounds.Play(Tune.Descent, 3);
        stage.Close(1, Compass.South);
        stage.Follow(CastId.Wat, CastId.Hob, CastId.Jory, CastId.Tam);
    }

    private void Shut(Stage stage)
    {
        stage.Bar(new Vector3(12.7f, -18, -100.4f), new Vector3(5, 5, 0.6f), "Not alone. Finish this first.", stage[CastId.Wat]);
        stage.Bar(new Vector3(2.4f, -18.4f, -109.7f), new Vector3(0.6f, 6, 5), "Stay down here, where they have to come to us.", stage[CastId.Fenn]);
    }
}
