namespace Markwardt.MaximumMight;

/// <summary>First blood: the first of the Chain legion on the balcony of the great stair, and the knight who shuts himself in at its foot with their headsman.</summary>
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
        Task heard = Startle(stage);
        await stage.Reach(place => place.Y < -11.6f);
        await heard;
        stage.Swarm(new Vector3(-6, -5, -84), -6);
        stage.Chat((stage[CastId.Hob], "I can hear them behind us!"), (stage[CastId.Wat], "We can all hear them, Hob!"));
        await led;
        stage.Bar(new Vector3(12.7f, -18, -100.4f), new Vector3(5, 5, 0.6f), "Wait! We stay together!", stage[CastId.Fenn]);
        await stage.Listen();
        Foe[] first = await Meet(stage);
        await Swing(stage, first);
        await Descend(stage);
        Foe headsman = await Stand(stage);
        await stage.Reach(place => place.Z < -114.2f);
        _ = Batter(stage, headsman);
    }

    // The doors give way, but not in the middle of a sentence.
    private async Task Startle(Stage stage)
    {
        await stage.Listen();
        stage.Kit.Sounds.Play(Noise.DoorSlam, new Vector3(0, -3, -50), 6);
        stage.Swarm(new Vector3(0, -3, -44), -4);
        stage.World.Camera.Shake(0.45f);
        stage.Alarm((stage[CastId.Wat], "They've broken down the doors!"), (stage[CastId.Fenn], "Run!"));

        // Once he is past the arch, nobody goes back to where they come from.
        await stage.Reach(place => place.Z < -82.8f);
        stage.Bar(new Vector3(0, -6, -81.2f), new Vector3(14, 6, 0.6f), "Not that way! They're right behind us!", stage[CastId.Fenn]);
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
        stage.Film(new Shot(new Vector3(6.6f, -16.6f, -109.9f), new Vector3(-1, -15.4f, -109.4f)) { To = new Vector3(6.2f, -16.7f, -109.8f), Seconds = 4, Fov = 44 });
        await stage.Wait(2.2f);

        // Whoever was far behind would otherwise come running through the next pictures, or stand before the one who talks.
        stage.Gather(hero, fenn, wat, hob, stage[CastId.Jory], stage[CastId.Tam]);
        stage.Film(new Shot(new Vector3(7.7f, -16.35f, -106.1f), new Vector3(9.9f, -16.6f, -109)) { To = new Vector3(7.85f, -16.35f, -106.3f), Seconds = 9, Fov = 42 });
        await stage.Say(hob, "Only two of them? That's not so bad.", Mood.Afraid);
        await stage.Say(wat, "Those are just the fast ones. The rest are right behind them.", Mood.Grim);
        stage.Look(new Vector3(10.4f, -18, -107.8f), fenn);
        stage.Film(stage.Over(new Vector3(10.4f, -18, -107.8f), new Vector3(6.2f, -18, -106.6f)));
        await stage.Say(fenn, "It's all right to be scared, Hob. Just stay close to Wat.");
        stage.Look(new Vector3(7.4f, -18, -108.6f), fenn);
        stage.Film(stage.Over(new Vector3(7.4f, -18, -108.6f), new Vector3(6.2f, -18, -106.6f), -0.7f));
        await stage.Say(fenn, $"{stage.HeroName}, you take the one on the left. Stay calm, and watch his hook.");
        stage.Look(foes[0].GlobalPosition, fenn);
        stage.Film(new Shot(new Vector3(4.9f, -16.5f, -107.6f), new Vector3(7.4f, -16.45f, -108.6f)) { Seconds = 4, Fov = 38 });
        await stage.Say(hero, "The left one. Got it, ser.", Mood.Grim);
        stage.Close(0.9f, Compass.West);
        return foes;
    }

    // The squad leaves him little to do.
    private async Task Swing(Stage stage, Foe[] first)
    {
        Hero hero = stage.Hero;
        Comrade fenn = stage[CastId.Fenn];
        stage.Unbar();
        stage.Stay(CastId.Fenn, CastId.Wat, CastId.Hob, CastId.Jory, CastId.Tam);
        stage.Bar(new Vector3(12.7f, -18, -100.4f), new Vector3(5, 5, 0.6f), "Don't go alone! We finish this first!", stage[CastId.Wat]);
        stage.Bar(new Vector3(2.4f, -18.4f, -109.7f), new Vector3(0.6f, 6, 5), "Stay down here! Let them come to us!", fenn);
        hero.IsKept = true;
        stage.Command(true);
        stage.Rouse([first[0]]);
        stage.Rouse([first[1]], fenn);

        // The squad is done within seconds, so that the lesson has to outlast the fight.
        bool hasStruck = false;
        hero.Struck += _ => hasStruck = true;
        _ = stage.Spare(first[0], () => hasStruck, 4);
        _ = stage.Teach("Attack", () => hasStruck, 12, stage.Kit.Keys.Light);
        await stage.Beat(first);
        stage.Unbar();
        stage.Bar(new Vector3(2.4f, -18.4f, -109.7f), new Vector3(0.6f, 6, 5), "Not that way! They're right behind us!", fenn);
        stage.Command(false);
        hero.IsKept = false;
        hero.Mend(60);
        stage.Chat((fenn, "Well fought! Now keep going, before the rest catch up!"));
        await stage.World.Clock.Wait(0.8f);
    }

    private async Task Descend(Stage stage)
    {
        March march = new(stage.World, [new(12.7f, -18, -102.6f), new(12.7f, -24, -86.6f), new(9.6f, -24, -84.3f), new(-9.6f, -30, -84.3f), new(-9.8f, -30, -90), new(-1, -30, -98)],
        [
            (stage[CastId.Fenn], 0, new Vector3(0.4f, -30, -103.6f)),
            (stage[CastId.Wat], -0.7f, new Vector3(-1.6f, -30, -102.4f)),
            (stage[CastId.Jory], 0.7f, new Vector3(2.4f, -30, -101.8f)),
            (stage[CastId.Tam], -0.7f, new Vector3(3.2f, -30, -100.6f)),
            (stage[CastId.Hob], 0.7f, new Vector3(-2.8f, -30, -100.8f))
        ]);
        await stage.Lead(march, place => place is { Y: < -29.2f, Z: < -91.5f },
            (CastId.Fenn, $"{stage.HeroName}! Stay with us!"),
            (CastId.Wat, "Come on, lad! Down the stairs!"));
    }

    // Somebody has to stay.
    private async Task<Foe> Stand(Stage stage)
    {
        Hero hero = stage.Hero;
        Comrade fenn = stage[CastId.Fenn];
        Comrade wat = stage[CastId.Wat];
        Comrade hob = stage[CastId.Hob];
        Comrade jory = stage[CastId.Jory];
        Comrade tam = stage[CastId.Tam];
        Actor[] squad = [hero, wat, hob, jory, tam];
        Portcullis gate = stage.Dressing.StairGate;
        stage.Open("the headsman");
        stage.Unbar();
        stage.Put(hero, new Vector3(-0.6f, -30, -98.6f), Compass.North);
        stage.Put(fenn, new Vector3(0.6f, -30, -101.4f), Compass.North);
        stage.Put(wat, new Vector3(-1.9f, -30, -100.4f), Compass.North);
        stage.Put(jory, new Vector3(2, -30, -99.8f), Compass.North);
        stage.Put(tam, new Vector3(2.9f, -30, -98.6f), Compass.North);
        stage.Put(hob, new Vector3(-2.6f, -30, -98.2f), Compass.North);
        Foe headsman = await Land(stage, squad);
        stage.Feel(Mood.Afraid, hob, jory, tam);
        stage.Feel(Mood.Grim, hero, fenn, wat);

        // He looks them over, and they him.
        stage.Look(fenn.GlobalPosition, headsman);
        stage.Film(new Shot(new Vector3(-1.5f, -28.3f, -89), new Vector3(0.4f, -28.6f, -103)) { To = new Vector3(-1.2f, -28, -88.6f), Seconds = 5, Fov = 46 });
        await stage.Wait(1.9f);
        stage.Film(stage.Face(new Vector3(-3, -29.86f, -104.9f), Compass.South, 0.65f, 2.1f));
        await stage.Say(hob, "Ser? How are we supposed to fight that?", Mood.Afraid);
        stage.Film(stage.Face(new Vector3(-1.4f, -30, -105.6f), Compass.South, 0.5f, 1.8f));
        await stage.Say(wat, "That's an Iron Headsman. One of those killed nine of us on Gallow Bridge.", Mood.Grim);
        stage.Look(hero.GlobalPosition, fenn);
        stage.Film(new Shot(new Vector3(0.1f, -28.35f, -102.4f), new Vector3(0.5f, -28.45f, -104.6f)) { To = new Vector3(0.12f, -28.35f, -102.55f), Seconds = 8, Fov = 38 });
        await stage.Say(fenn, "You're not going to fight it. I am. The rest of you, get through that gate. Now.", Mood.Grim);
        stage.Look(fenn.GlobalPosition, wat);
        stage.Film(stage.Over(new Vector3(0.5f, -30, -104.6f), new Vector3(-1.6f, -30, -105.6f), 0.7f));
        await stage.Say(wat, "Let us help you, ser. We can take it together.", Mood.Grim);
        stage.Look(wat.GlobalPosition, fenn);
        stage.Film(stage.Over(new Vector3(-1.6f, -30, -105.6f), new Vector3(0.5f, -30, -104.6f), -0.7f));
        await stage.Say(fenn, "We tried that last time, Wat. Get them out of here and find that relic. That's an order.");
        await Shut(stage, squad, gate, headsman);

        LastStand last = new(stage, fenn, headsman);
        stage.Kit.Sounds.Play(Tune.FirstBlood, 0.8f);
        await last.Fight();
        await Order(stage, squad, headsman);
        await last.Fall();
        await Mourn(stage, squad, headsman);
        return headsman;
    }

    // From very high up, and right between them and the stair they came down.
    private async Task<Foe> Land(Stage stage, Actor[] squad)
    {
        Comrade fenn = stage[CastId.Fenn];
        stage.Send(squad[0], new Vector3(-0.8f, -30, -103.8f), 6, Compass.North);
        stage.Send(fenn, new Vector3(0.5f, -30, -104.6f), 6, Compass.North);
        stage.Send(squad[1], new Vector3(-1.6f, -30, -105.6f), 6, Compass.North);
        stage.Send(squad[2], new Vector3(-3, -30, -104.9f), 6, Compass.North);
        stage.Send(squad[3], new Vector3(1.9f, -30, -105), 6, Compass.North);
        stage.Send(squad[4], new Vector3(1.6f, -30, -103.2f), 6, Compass.North);
        stage.Film(new Shot(new Vector3(-0.4f, -28.9f, -109.4f), new Vector3(0, -28.8f, -103.6f)) { Blend = 0, Seconds = 4, Fov = 48 });
        Foe headsman = stage.Hang((CastId.Headsman, new Vector3(0, -4, -91.2f), Compass.North))[0];
        headsman.IsFrozen = true;
        await stage.Wait(1.1f);

        // Something up there has decided against the stairs.
        stage.Kit.Sounds.Play(Noise.Chain, new Vector3(0, -12, -95), 6, 0.6f);
        stage.World.Add(new Debris(stage.World, new Vector3(0.8f, -10, -96)));
        stage.World.Add(new Debris(stage.World, new Vector3(-1.6f, -10, -94)));
        await stage.Say(fenn, "Wait. Do you hear that?", Mood.Grim);
        stage.Look(new Vector3(0, -8, -95), [fenn, .. squad]);
        float fall = 1.45f;
        headsman.IsFrozen = false;

        if (stage.IsSkipping)
        {
            stage.Put(headsman, new Vector3(0, -30, -91.2f), Compass.North);
            return headsman;
        }

        headsman.Fly(new Flight(new Vector3(0, -30, -91.2f), fall) { IsLoop = true, Clip = "Plummet", Impact = 3.2f });
        stage.Film(new Shot(new Vector3(2.4f, -29.4f, -102.6f), new Vector3(0, -14, -91.2f)) { AtEnd = new Vector3(0, -28.4f, -91.2f), Seconds = fall, Fov = 60 });
        await stage.Wait(fall);
        headsman.Figure.Motion.Perform("Crash", 0.02f);
        stage.Dressing.Life.Quake(1.6f);
        stage.Kit.Sounds.Play(Noise.DoorBreak, headsman.GlobalPosition, 6, 0.6f);
        stage.World.Effects.Ring(headsman.GlobalPosition, 18, new Color(0.9f, 0.75f, 0.6f, 0.8f), 0.8f);

        for (int index = 0; index < 8; index++)
        {
            float turn = index * MathF.Tau / 8;
            stage.World.Effects.Dust(headsman.GlobalPosition + new Vector3(MathF.Sin(turn) * 2.2f, 0.2f, MathF.Cos(turn) * 2.2f), 3.4f);
        }

        stage.Look(headsman.GlobalPosition, [fenn, .. squad]);

        foreach (Actor each in squad)
        {
            each.Figure.Motion.Knock(new Vector3(0, 0, -1), 1.6f);
        }

        await stage.Wait(0.9f);
        stage.Film(new Shot(new Vector3(1.5f, -29.6f, -95), new Vector3(0, -28.3f, -91.2f)) { To = new Vector3(1.3f, -29.6f, -94.6f), AtEnd = new Vector3(0, -27.6f, -91.2f), Seconds = 3, Fov = 46 });
        await stage.Wait(1.6f);
        stage.Kit.Sounds.Play(Noise.FoeGrowl, headsman.GlobalPosition, 6, headsman.Kind.Pitch);
        return headsman;
    }

    private async Task Shut(Stage stage, Actor[] squad, Portcullis gate, Foe headsman)
    {
        Comrade fenn = stage[CastId.Fenn];
        Comrade hob = stage[CastId.Hob];
        Vector3[] beyond = [new(0.7f, -30, -116.9f), new(-2.2f, -30, -115.4f), new(-1.15f, -30, -114.7f), new(1.9f, -30, -115.3f), new(2.4f, -30, -117)];
        stage.Film(new Shot(new Vector3(4.6f, -27.8f, -103.6f), new Vector3(0, -28.8f, -111.4f)) { To = new Vector3(3.8f, -28, -104.8f), Seconds = 4, Fov = 50 });

        for (int index = 0; index < squad.Length; index++)
        {
            stage.Send(squad[index], beyond[index], 6.6f, Compass.South);
        }

        stage.Send(headsman, new Vector3(0, -30, -95), 0.7f, Compass.North);
        stage.Send(fenn, new Vector3(1.6f, -30, -110.6f), 5.4f, Compass.North);
        await stage.Wait(2.1f);

        // One cut through the chain, and it falls.
        stage.Film(new Shot(new Vector3(-1.4f, -28.6f, -107.4f), new Vector3(0.8f, -28.2f, -112)) { Seconds = 4, Fov = 50 });
        Task cut = stage.Perform(fenn, "Swing");
        await stage.Wait(0.41f);

        if (stage.IsSkipping)
        {
            gate.Shut();
        }
        else
        {
            stage.World.Show(HitResult.Blocked, new Vector3(2.4f, -28.4f, -111.6f), Vector3.Left, false);
            stage.Kit.Sounds.Play(Noise.Chain, gate.GlobalPosition, 3);
            gate.Drop();
        }

        await cut;
        await stage.Wait(0.5f);

        // Whoever skips the scene while it still falls must not slip back under it.
        gate.Shut();
        stage.Send(fenn, new Vector3(0.4f, -30, -111.3f), 2, Compass.North);
        stage.Look(fenn.GlobalPosition, squad);
        stage.Film(new Shot(new Vector3(0.02f, -28.35f, -115.6f), new Vector3(0.4f, -28.45f, -111.3f)) { To = new Vector3(0.05f, -28.35f, -115.2f), Seconds = 14, Fov = 32 });
        await stage.Say(hob, "Ser! Open the gate!", Mood.Afraid);
        await stage.Say(fenn, "I can't do that, Hob. Jory, Tam, look after each other. No matter what happens.", Mood.Calm);
        await stage.Say(fenn, $"And {stage.HeroName}, when you find the relic, don't let Hob carry it. He'll drop it.", Mood.Happy);
        stage.Film(new Shot(new Vector3(0.1f, -28.4f, -113.6f), new Vector3(-1.2f, -28.33f, -114.8f)) { Seconds = 6, Fov = 44 });
        await stage.Say(hob, "That's fair, ser. I would.", Mood.Sad);
        await stage.Go(fenn, new Vector3(0, -30, -103), 2.6f, Compass.South);
    }

    // On his knees, and he gives orders.
    private async Task Order(Stage stage, Actor[] squad, Foe headsman)
    {
        Comrade fenn = stage[CastId.Fenn];
        Comrade hob = stage[CastId.Hob];
        stage.Kit.Sounds.Play(Tune.Fall, 1.5f);
        stage.Film(new Shot(new Vector3(-0.6f, -28.35f, -112.9f), new Vector3(-0.9f, -28.45f, -115)) { Seconds = 4, Fov = 50 });
        stage.Feel(Mood.Afraid, squad);
        await stage.Shout(hob, "SER ALDOUS!");
        stage.Put(headsman, new Vector3(0, -30, -97.6f), Compass.North);
        stage.Put(fenn, new Vector3(0.4f, -30, -101.6f), Compass.South);
        stage.Film(new Shot(new Vector3(-2, -29, -104.2f), new Vector3(0.3f, -29, -101.4f)) { To = new Vector3(-1.7f, -28.8f, -103.9f), Seconds = 6, Fov = 42 });
        await stage.Perform(fenn, "RiseWorn", false, 1.2f, 0);
        fenn.Stance = "Ready";
        stage.Film(new Shot(new Vector3(0.9f, -28.5f, -104.2f), new Vector3(0.4f, -28.45f, -101.6f)) { To = new Vector3(0.8f, -28.5f, -103.9f), Seconds = 10, Fov = 38 });
        _ = stage.Perform(fenn, "Shoutout", false, 0.85f);
        await stage.Say(fenn, "Don't stop for me! Finish the mission!", Mood.Roaring, BubbleShape.Shout);
        _ = stage.Perform(fenn, "Shoutout", false, 0.7f);
        await stage.Say(fenn, "WHATEVER IT COSTS! DO YOU HEAR ME? WHATEVER IT COSTS!", Mood.Roaring, BubbleShape.Shout);
        stage.Look(headsman.GlobalPosition, fenn);
    }

    private async Task Mourn(Stage stage, Actor[] squad, Foe headsman)
    {
        Hero hero = stage.Hero;
        Comrade fenn = stage[CastId.Fenn];
        Comrade wat = stage[CastId.Wat];
        fenn.LieDead("LastBlow");
        stage.Film(new Shot(new Vector3(0.95f, -28.9f, -110.2f), new Vector3(-0.3f, -28.65f, -115.4f)) { Seconds = 3, Fov = 33 });
        stage.Feel(Mood.Sad, squad);
        await stage.Shout(stage[CastId.Hob], "NO!");

        // The bars are all that is left between him and them.
        headsman.Stance = null;
        headsman.Figure.Motion.Rest(0.15f);
        stage.Send(headsman, new Vector3(-0.2f, -30, -110.9f), 3.4f, Compass.North);
        stage.Film(new Shot(new Vector3(0.4f, -26.9f, -119), new Vector3(-0.1f, -28, -111)) { To = new Vector3(0.2f, -27.2f, -118), Seconds = 5, Fov = 46 });
        await stage.Until(() => headsman.Errand is null);
        headsman.Yaw = Compass.North;
        headsman.Stance = "Pound";

        for (int index = 0; index < 2 && !stage.IsSkipping; index++)
        {
            await stage.Wait(index == 0 ? 0.5f : 1.27f);
            stage.Dressing.StairGate.Jolt();
        }

        stage.Film(new Shot(new Vector3(-0.2f, -28.4f, -118.3f), new Vector3(-1.2f, -28.45f, -115.2f)) { Seconds = 6, Fov = 40 });
        stage.Look(hero.GlobalPosition, wat);
        await stage.Say(wat, "You heard him. We're finishing this mission. Come on.", Mood.Grim);
        stage.Film(new Shot(new Vector3(1.35f, -28.4f, -118.9f), new Vector3(0.55f, -28.4f, -116.4f)) { Seconds = 6, Fov = 34 });
        await stage.Think("He was the hero, not us. How are we supposed to do this without him?", Mood.Sad);
        stage.Put(hero, hero.GlobalPosition, Compass.North);
        stage.Kit.Sounds.Play(Tune.Descent, 3);
        stage.Close(1, Compass.North);
        headsman.Stance = "Pound";
        stage.Follow(CastId.Wat, CastId.Hob, CastId.Jory, CastId.Tam);
    }

    // He goes on beating against it for as long as he can be heard.
    private async Task Batter(Stage stage, Foe headsman)
    {
        while (stage.Hero.GlobalPosition.Z > -130)
        {
            stage.Dressing.StairGate.Jolt();
            await stage.World.Clock.Wait(1.3f);
        }

        stage.World.Dismiss(headsman);
        stage.World.Dismiss(stage[CastId.Fenn]);
    }
}
