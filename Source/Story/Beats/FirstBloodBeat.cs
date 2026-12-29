namespace Markwardt.MaximumMight;

/// <summary>First blood: the first of the Chain legion on the balcony of the great stair, and the knight who stays behind on it.</summary>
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
        stage.Follow(CastId.Fenn, CastId.Wat, CastId.Hob, CastId.Jory, CastId.Tam);
        stage.Chat((stage[CastId.Jory], "Who builds a stair this long?"), (stage[CastId.Tam], "Somebody who only meant to go down once."));
        await stage.Reach(place => place.Y < -11.6f);
        stage.Swarm(new Vector3(-6, -5, -84), -6);
        stage.Chat((stage[CastId.Hob], "I can hear them. Can anybody else hear them?"), (stage[CastId.Wat], "Everybody can hear them, Hob."));
        await stage.Reach(place => place.Y < -17.2f && place.X > 4.6f);
        Foe[] first = await Meet(stage);
        await Swing(stage, first);
        await Part(stage);
        await Hold(stage);
    }

    private async Task<Foe[]> Meet(Stage stage)
    {
        Hero hero = stage.Hero;
        Comrade fenn = stage[CastId.Fenn];
        Comrade wat = stage[CastId.Wat];
        Comrade hob = stage[CastId.Hob];
        stage.Open("first blood");
        stage.Send(hero, new Vector3(7.4f, -18, -108.6f), 4.2f, Compass.West);
        stage.Send(fenn, new Vector3(6.2f, -18, -106.6f), 4.2f, Compass.West);
        stage.Send(wat, new Vector3(9.2f, -18, -110.4f), 4.2f, Compass.West);
        stage.Send(hob, new Vector3(10.4f, -18, -107.8f), 4.2f, Compass.West);
        stage.Send(stage[CastId.Jory], new Vector3(10.8f, -18, -105.4f), 4.2f, Compass.West);
        stage.Send(stage[CastId.Tam], new Vector3(12, -18, -104.4f), 4.2f, Compass.West);
        Foe[] foes = stage.Bring((CastId.Rusher, new Vector3(-7.4f, -12.8f, -109), Compass.East), (CastId.Rusher, new Vector3(-8.5f, -12.3f, -110.5f), Compass.East));
        stage.Send(foes[0], new Vector3(2.2f, -17.6f, -108.8f), 4.4f, Compass.East);
        stage.Send(foes[1], new Vector3(1, -17, -110.4f), 4.2f, Compass.East);
        stage.Kit.Sounds.Play(Tune.FirstBlood, 0.8f);
        stage.Kit.Sounds.Play(Noise.FoeGrowl, foes[0].GlobalPosition, 4);
        stage.Film(new Shot(new Vector3(9.8f, -15.4f, -104.6f), new Vector3(-3, -15, -110)) { To = new Vector3(9.2f, -15.7f, -105), Seconds = 4, Fov = 50 });
        await stage.Wait(2.6f);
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
        stage.Chat((fenn, "Good. Ugly, but good."), (stage[CastId.Wat], "More of them. Together, now."));
        await stage.World.Clock.Wait(1.2f);
        hero.IsKept = false;
        hero.Mend(60);
        Foe[] more = stage.Bring((CastId.Rusher, new Vector3(-7.6f, -12.7f, -109), Compass.East), (CastId.Rusher, new Vector3(-8.4f, -12.3f, -110.6f), Compass.East), (CastId.Rusher, new Vector3(-8.6f, -12.2f, -108.4f), Compass.East));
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
    private async Task Part(Stage stage)
    {
        Hero hero = stage.Hero;
        Comrade fenn = stage[CastId.Fenn];
        Comrade wat = stage[CastId.Wat];
        Comrade hob = stage[CastId.Hob];
        stage.Open("the narrow stair");
        stage.Kit.Sounds.Play(Noise.WarHorn, new Vector3(-6, -8, -96), 2);
        stage.Send(fenn, new Vector3(5, -18, -108.8f), 3.4f, Compass.West);
        stage.Send(hero, new Vector3(7.7f, -18, -107.4f), 3.4f, Compass.West);
        stage.Send(wat, new Vector3(8.5f, -18, -109.4f), 3.4f, Compass.West);
        stage.Send(hob, new Vector3(9.7f, -18, -108), 3.4f, Compass.West);
        stage.Send(stage[CastId.Jory], new Vector3(9.9f, -18, -105.8f), 3.4f, Compass.West);
        stage.Send(stage[CastId.Tam], new Vector3(11, -18, -104.8f), 3.4f, Compass.West);
        stage.Film(new Shot(new Vector3(6.6f, -15.4f, -104.4f), new Vector3(-6, -11.5f, -108)) { Seconds = 4, Fov = 50 });
        await stage.Wait(1.8f);
        stage.Film(new Shot(new Vector3(3.4f, -16.4f, -107.2f), new Vector3(7, -16.5f, -108.2f)) { To = new Vector3(3.2f, -16.4f, -106.8f), Seconds = 12, Fov = 46 });
        await stage.Say(wat, "Forty. Could be fifty.", Mood.Grim);
        await stage.Say(fenn, "This stair is as narrow as it gets.", Mood.Calm);
        await stage.Say(wat, "Ser.", Mood.Sad);
        stage.Look(stage[CastId.Jory].GlobalPosition, fenn);
        await stage.Say(fenn, "Jory, Tam. Whichever of you is faster down there, you wait for the other.");
        stage.Look(wat.GlobalPosition, fenn);
        await stage.Say(fenn, "Take them down, Wat. That was not a question.");
        stage.Look(hero.GlobalPosition, fenn);
        stage.Film(stage.Over(new Vector3(7.7f, -18, -107.4f), new Vector3(5, -18, -108.8f)));
        await stage.Say(fenn, $"{stage.HeroName}. When you find it, do not let Hob carry it.", Mood.Happy);
        stage.Film(stage.Face(new Vector3(9.7f, -17.82f, -108), Compass.West, 0.35f, 1.9f));
        await stage.Say(hob, "That is fair.", Mood.Sad);
        stage.Look(new Vector3(-6, -12, -109.7f), fenn);
        stage.Unbar();
        stage.Close(1, 0);
        fenn.Place = null;
        stage.Follow(CastId.Wat, CastId.Hob, CastId.Jory, CastId.Tam);
        stage.Bar(new Vector3(6.2f, -18, -106), new Vector3(0.6f, 5, 13), "Down! He told us to go down!", wat);
        stage.Chat((wat, "You heard him. Down!"));
    }

    private async Task Hold(Stage stage)
    {
        Comrade fenn = stage[CastId.Fenn];
        fenn.IsFighting = true;
        Task gone = stage.Reach(place => place.Y < -22.8f);
        (CastId Who, string Text)[] calls = [(CastId.Wat, "He is buying us time. Do not spend it here!"), (CastId.Hob, "He said down. I like down. Down is good!"), (CastId.Fenn, "Why do I still see you? Down!")];
        int called = 0;
        double callAt = stage.World.Clock.Now + 12;

        while (!gone.IsCompleted)
        {
            if (stage.World.Foes.Count(foe => foe.IsAlive) < 4)
            {
                stage.Rouse(stage.Bring((CastId.Rusher, new Vector3(-6.5f, -13.3f, -108.6f - (stage.World.Dice.NextSingle() * 2)), Compass.East)), fenn);
            }

            // This fight does not end, and whoever stays for it is told so for as long as it takes.
            if (stage.World.Clock.Now > callAt && stage.Hero.GlobalPosition is { X: < 10, Y: > -18.5f })
            {
                (CastId who, string text) = calls[called++ % calls.Length];
                stage.Chat((stage[who], text));
                callAt = stage.World.Clock.Now + 10;
            }

            await stage.World.Clock.Wait(0.9f);
        }

        await gone;
        await Fall(stage);
        await stage.Reach(place => place.Y < -28 && place.Z < -112.4f);
        stage.World.Dismiss(fenn);
    }

    private async Task Fall(Stage stage)
    {
        Hero hero = stage.Hero;
        Comrade fenn = stage[CastId.Fenn];
        Comrade wat = stage[CastId.Wat];
        Comrade hob = stage[CastId.Hob];
        stage.World.Foes.ToList().ForEach(stage.World.Dismiss);
        stage.Open("the knight");
        stage.Unbar();
        fenn.IsFighting = false;
        stage.Put(fenn, new Vector3(5.4f, -18, -108), Compass.West);
        fenn.Stance = "Hold";
        Foe[] foes = stage.Bring(
            (CastId.Rusher, new Vector3(3.3f, -18, -108.5f), Compass.East),
            (CastId.Rusher, new Vector3(1.4f, -17.2f, -110), Compass.East),
            (CastId.Rusher, new Vector3(0.4f, -16.8f, -108.4f), Compass.East),
            (CastId.Rusher, new Vector3(-1.4f, -15.9f, -109.6f), Compass.East),
            (CastId.Rusher, new Vector3(-2.8f, -15.2f, -108.8f), Compass.East),
            (CastId.Rusher, new Vector3(-4, -14.6f, -110.2f), Compass.East));
        stage.World.Seen = VaultArea.GreatStair;
        stage.Film(new Shot(new Vector3(8.6f, -16.5f, -104.8f), new Vector3(4.6f, -16.8f, -108.3f)) { To = new Vector3(7.9f, -16.6f, -104.6f), Seconds = 9, Fov = 42 });
        await stage.Wait(0.5f);
        await stage.Say(fenn, "Next.", Mood.Calm);
        fenn.Stance = null;
        await stage.Strike(fenn, foes[0], HitResult.Killed);
        stage.Send(foes[1], new Vector3(3.6f, -18, -108.9f), 4.4f, Compass.East);
        stage.Send(foes[2], new Vector3(3.2f, -18, -107), 4, Compass.East);
        await stage.Wait(0.9f);
        await stage.Say(fenn, "Next.", Mood.Calm);
        await stage.Strike(fenn, foes[1], HitResult.Killed);
        stage.Send(foes[2], new Vector3(3.9f, -18, -107.1f), 4.4f, Compass.East);
        stage.Send(foes[3], new Vector3(3.8f, -18, -109), 4.8f, Compass.East);
        stage.Send(foes[4], new Vector3(3.4f, -18, -108), 4.8f, Compass.East);
        stage.Send(foes[5], new Vector3(2.4f, -17.8f, -109.8f), 4.8f, Compass.East);
        await stage.Wait(0.8f);
        stage.Film(new Shot(new Vector3(6.6f, -16.35f, -105.2f), new Vector3(5.2f, -16.7f, -108.2f)) { To = new Vector3(6.3f, -16.2f, -105.6f), Seconds = 5, Fov = 40 });
        await stage.Strike(foes[2], fenn, HitResult.Blocked);
        await stage.Strike(foes[3], fenn, HitResult.Landed);
        await stage.Strike(foes[4], fenn, HitResult.Killed);
        await stage.Wait(2);
        stage.World.Foes.ToList().ForEach(stage.World.Dismiss);
        stage.Put(wat, new Vector3(10.6f, -24, -85.2f), Compass.North);
        stage.Put(hob, new Vector3(12, -24, -84), Compass.North);
        stage.Put(hero, new Vector3(12.9f, -24, -86.2f), Compass.North);
        stage.Put(stage[CastId.Jory], new Vector3(10.2f, -24, -83.2f), Compass.North);
        stage.Put(stage[CastId.Tam], new Vector3(13.6f, -24, -84), Compass.North);
        stage.Look(new Vector3(8, -10, -108), wat, hob, hero, stage[CastId.Jory], stage[CastId.Tam]);
        stage.Film(new Shot(new Vector3(10.2f, -22.5f, -88.4f), new Vector3(12, -22.55f, -84.6f)) { To = new Vector3(10.6f, -22.5f, -88), Seconds = 10, Fov = 44 });
        await stage.Wait(0.7f);
        await stage.Say(hob, "Ser Aldous?", Mood.Afraid);
        await stage.Wait(0.5f);
        await stage.Say(wat, "He bought us a stair. We are going to use it.", Mood.Sad);
        await stage.Think("It was supposed to be him.", Mood.Sad);
        stage.World.Seen = null;
        stage.Kit.Sounds.Play(Tune.Descent, 3);
        stage.Close(1, Compass.West);
        stage.Follow(CastId.Wat, CastId.Hob, CastId.Jory, CastId.Tam);
    }

    private void Shut(Stage stage)
    {
        stage.Bar(new Vector3(12.7f, -18, -100.4f), new Vector3(5, 5, 0.6f), "Not alone. Finish this first.", stage[CastId.Wat]);
        stage.Bar(new Vector3(2.4f, -18.4f, -109.7f), new Vector3(0.6f, 6, 5), "Stay down here, where they have to come to us.", stage[CastId.Fenn]);
    }
}
