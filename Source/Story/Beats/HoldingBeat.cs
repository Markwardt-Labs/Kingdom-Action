namespace Markwardt.MaximumMight;

/// <summary>Holding the line: the platform on the causeway, where Hob does not get to finish a sentence and Old Wat stays behind to blow up the bridge.</summary>
internal sealed class HoldingBeat : IBeat
{
    // Where chains hang down the outside of the platform.
    private readonly float[] chains = [-143.8f, -146.6f, -149.2f, -152.2f, -155, -157.8f];

    /// <inheritdoc />
    public StoryPoint Point => StoryPoint.HoldingTheLine;

    /// <inheritdoc />
    public Setting Setting => new(new Vector3(0, -30, -114.8f), Compass.North, VaultState.Before) { Squad = [CastId.Wat, CastId.Hob, CastId.Jory, CastId.Tam] };

    /// <inheritdoc />
    public void Prepare(Stage stage)
    {
        stage.Kit.Sounds.Play(Tune.Descent);
        stage.Dressing.StairGate.Shut();

        // The shut gate is right behind him. Nobody is to stand beyond its bars, nor to press against them: until he goes on, his squad waits around him.
        stage.World.Path.Begin(stage.Hero.GlobalPosition, Vector3.Back, 1.2f);

        foreach ((CastId who, Vector3 place) in new[] { (CastId.Wat, new Vector3(-2.2f, -30, -115.4f)), (CastId.Hob, new Vector3(1.5f, -30, -115.2f)), (CastId.Jory, new Vector3(1.9f, -30, -116.8f)), (CastId.Tam, new Vector3(-1.2f, -30, -117.2f)) })
        {
            if (stage[who].GlobalPosition.Z > -113.6f)
            {
                stage.Put(stage[who], place, Compass.North);
            }
        }
    }

    /// <inheritdoc />
    public async Task Play(Stage stage)
    {
        Comrade wat = stage[CastId.Wat];
        Comrade hob = stage[CastId.Hob];
        stage.Title(Point);
        stage.Follow(CastId.Hob, CastId.Wat, CastId.Jory, CastId.Tam);
        stage.Chat((hob, "We just left him there."), (wat, "He told us to go, Hob. So we go."));
        await stage.Reach(place => place.Z < -148.5f);
        await stage.Listen();
        Foe[] foes = await Lose(stage);
        await Hold(stage, foes);
        await Leave(stage);
        await stage.Reach(place => place.Z < -198.6f);
    }

    /// <summary>Keeps the hero from going back to where the bridge has been.</summary>
    /// <param name="stage">What the story is told with.</param>
    public void BarBridge(Stage stage)
        => stage.Bar(new Vector3(0, -30, -180.6f), new Vector3(8, 5, 0.6f), "The bridge is gone. I can't go back.");

    // Three of them come up over the parapets, and one of those does not even have to come down from it.
    private async Task<Foe[]> Lose(Stage stage)
    {
        Hero hero = stage.Hero;
        Comrade wat = stage[CastId.Wat];
        Comrade hob = stage[CastId.Hob];
        Comrade jory = stage[CastId.Jory];
        Comrade tam = stage[CastId.Tam];
        stage.Open("the line");
        stage.Swarm(new Vector3(0, -38, -151), 1);

        // The picture begins behind them, and nobody is to run through it.
        stage.Put(wat, new Vector3(-1.4f, -30, -147.4f), Compass.North);
        stage.Put(hob, new Vector3(2.2f, -30, -147.8f), Compass.North);
        stage.Put(jory, new Vector3(-2.8f, -30, -149), Compass.North);
        stage.Put(tam, new Vector3(0.2f, -30, -150.6f), Compass.North);
        stage.Send(hero, new Vector3(1, -30, -150.6f), hero.JogSpeed, Compass.South);
        stage.Send(wat, new Vector3(-1.6f, -30, -149), hero.JogSpeed, Compass.East);
        stage.Send(hob, new Vector3(2.6f, -30, -149.6f), hero.JogSpeed, Compass.West);
        stage.Send(jory, new Vector3(-3.4f, -30, -151.4f), hero.JogSpeed, Compass.East);
        stage.Send(tam, new Vector3(0, -30, -153), hero.JogSpeed, Compass.South);
        stage.Film(new Shot(new Vector3(-0.4f, -28.1f, -145.2f), new Vector3(0.2f, -28.7f, -150.4f)) { Blend = 0, Seconds = 4, Fov = 48 });
        Foe[] foes = stage.Hang((CastId.Thrower, Outside(2), Compass.West), (CastId.Rusher, Outside(5), Compass.East), (CastId.Rusher, Outside(7), Compass.East));
        await stage.Wait(0.9f);
        await stage.Say(wat, "Quiet. What's that scratching noise?", Mood.Grim);
        stage.Kit.Sounds.Play(Tune.FirstBlood, 1.5f);
        int[] places = [2, 5, 7];

        for (int index = 0; index < foes.Length; index++)
        {
            if (stage.IsSkipping)
            {
                stage.Put(foes[index], Inside(places[index]), foes[index].Yaw);
            }
            else
            {
                foes[index].ClimbIn(Rim(places[index]), Inside(places[index]), 0.5f + (index * 0.35f), index == 0);
            }
        }

        // Up the outside, from below and behind them, while nobody up there has looked over the edge yet.
        stage.Film(new Shot(new Vector3(-13.6f, -31.8f, -155.4f), new Vector3(-9.4f, -31.4f, -150)) { To = new Vector3(-12.9f, -29.4f, -155), AtEnd = new Vector3(-9, -29.2f, -150.4f), Seconds = 3.2f, Fov = 48 });
        await stage.Wait(3.1f);
        stage.Film(new Shot(new Vector3(3.6f, -28.1f, -154.6f), new Vector3(-6, -29, -149.6f)) { Seconds = 3, Fov = 46 });
        stage.Look(new Vector3(-8, -29, -150), wat, jory, tam, hero);
        await stage.Shout(wat, "They're climbing up the sides! Everyone, stand together!");
        stage.Look(new Vector3(-8, -29, -151), wat, jory, tam);

        // He turns his back on the parapet to talk. Behind him somebody stands up on it.
        stage.Look(hero.GlobalPosition, hob);
        stage.Look(hob.GlobalPosition, hero);
        stage.Film(new Shot(new Vector3(0.6f, -28.35f, -149.7f), new Vector3(3.2f, -28.45f, -149.3f)) { To = new Vector3(0.85f, -28.45f, -149.65f), Seconds = 7, Fov = 44 });
        Foe thrower = foes[0];
        stage.Look(hob.GlobalPosition, thrower);
        Task talk = stage.Say(hob, "When this is over, I'm taking us all to Low Barrow. There's a woman there who makes a pie so good that you'd-", Mood.Happy);
        await stage.Wait(2.6f);
        await Hook(stage, thrower, hob);
        stage.Overlay.Bubbles.Clear();
        await talk;
        await stage.Wait(1.2f);
        stage.Look(thrower.GlobalPosition, wat, jory, tam);
        stage.Feel(Mood.Afraid, jory, tam, hero);
        stage.Film(new Shot(new Vector3(3.6f, -28.9f, -152.4f), new Vector3(2.4f, -29.1f, -149.6f)) { AtEnd = new Vector3(2, -29.7f, -149.6f), Seconds = 1.2f, Fov = 46 });
        await stage.Wait(1.4f);

        // His own comes from the other side, where the game goes on.
        stage.Look(foes[1].GlobalPosition, hero);
        stage.Film(new Shot(new Vector3(-0.2f, -28.4f, -146.6f), new Vector3(-1.4f, -28.45f, -149.2f)) { Seconds = 3, Fov = 42 });
        await stage.Shout(wat, "HOB! NO! KILL THEM! KILL THEM ALL!");
        stage.Close(0.7f, Compass.West);
        return foes;
    }

    // It flies as every hook does, and the scene waits for it.
    private async Task Hook(Stage stage, Foe thrower, Comrade prey)
    {
        World world = stage.World;
        Blow blow = thrower.Kind.First;

        if (!stage.IsSkipping)
        {
            thrower.Face(prey.GlobalPosition);
            thrower.Figure.Motion.Perform(blow.Clip, 0.12f);
            stage.Kit.Sounds.Play(Noise.FoeAttack, thrower.GlobalPosition, -3, thrower.Kind.Pitch);
            await stage.Wait(blow.Impacts[0]);
        }

        if (!stage.IsSkipping)
        {
            stage.Kit.Sounds.Play(Noise.Throw, thrower.GlobalPosition, 2);
            world.Throw(thrower, prey, blow);
            await stage.Wait(MathF.Max(0.05f, (thrower.Figure.WeaponPlace.Origin.DistanceTo(prey.Middle) - 0.6f) / 14.5f));
        }

        stage.Land(prey, thrower.WayTo(prey.GlobalPosition).Normalized(), HitResult.Killed, "Hooked");
    }

    private async Task Hold(Stage stage, Foe[] foes)
    {
        Hero hero = stage.Hero;
        Comrade wat = stage[CastId.Wat];
        stage.Stay(CastId.Wat, CastId.Jory, CastId.Tam);
        stage.Bar(new Vector3(0, -30, -160.4f), new Vector3(20, 5, 0.6f), "Not yet! We have to finish these first!", wat);
        stage.Bar(new Vector3(0, -30, -141.4f), new Vector3(20, 5, 0.6f), "Don't go back there! Stay with us!", wat);
        hero.IsKept = true;
        stage.Command(true);
        stage.Rouse([foes[1]]);
        stage.Rouse([foes[0]], stage[CastId.Tam]);
        stage.Rouse([foes[2]], wat);
        int before = stage.Blocks;
        _ = stage.Spare(foes[1], () => stage.Blocks > before + 1, 7);
        _ = stage.Teach("Hold to block", () => stage.Blocks > before + 1, 12, stage.Kit.Keys.Block);
        await stage.Beat(foes);
        hero.IsKept = false;
        hero.Mend(60);
        stage.Command(false);
        await stage.World.Clock.Wait(0.8f);
    }

    // The bridge itself is what the swarm climbs, so it is the bridge that has to go.
    private async Task Leave(Stage stage)
    {
        Hero hero = stage.Hero;
        World world = stage.World;
        Comrade wat = stage[CastId.Wat];
        Comrade jory = stage[CastId.Jory];
        Comrade tam = stage[CastId.Tam];
        stage.Open("the bridge");
        stage.Feel(Mood.Afraid, jory, tam);
        stage.Feel(Mood.Grim, hero);
        stage.Swarm(new Vector3(0, -40, -150), 6);
        stage.Kit.Sounds.Play(Noise.WarHorn, new Vector3(0, -42, -146), 2);
        stage.Put(hero, new Vector3(1.6f, -30, -157.6f), Compass.South);
        stage.Put(jory, new Vector3(-1.7f, -30, -158), Compass.South);
        stage.Put(tam, new Vector3(0.2f, -30, -159), Compass.South);
        stage.Put(wat, new Vector3(6.6f, -30, -156.4f), Compass.East);
        stage.Send(wat, new Vector3(8.1f, -30, -156.4f), 2, Compass.East);
        stage.Film(new Shot(new Vector3(4.6f, -28.1f, -158.6f), new Vector3(8, -28.8f, -156.2f)) { Blend = 0, Seconds = 3, Fov = 46 });

        // All the way down, the piers are alive with them.
        Foe[] horde = stage.Hang([.. Enumerable.Range(0, 12).Select(index => (index % 5 == 4 ? CastId.Thrower : CastId.Rusher, Outside(index) with { X = 9.7f, Y = -34.6f - (index % 2 * 2.1f) - (index % 3 * 0.8f) }, Compass.West))]);
        await stage.Wait(1.3f);

        foreach (Foe foe in horde.Where(_ => !stage.IsSkipping))
        {
            foe.Fly(new Flight(foe.GlobalPosition + new Vector3(0, 3.4f, 0), 7) { IsSteady = true, IsLoop = true, Clip = "Scale", Speed = 0.8f });
        }

        world.Effects.Flash(new Vector3(13.4f, -32.4f, -153.6f), new Color(1, 0.66f, 0.42f), stage.IsSkipping ? 0 : 15, 5, 20);
        stage.Film(new Shot(new Vector3(13.6f, -31, -158.4f), new Vector3(9.8f, -34.6f, -151.8f)) { To = new Vector3(13.1f, -31.5f, -157.6f), Seconds = 4, Fov = 50 });
        await stage.Wait(2.6f);
        stage.Film(stage.Face(new Vector3(8.1f, -30, -156.4f), Compass.East, 2.6f, 2.3f));
        horde.ToList().ForEach(world.Dismiss);
        stage.Look(jory.GlobalPosition, wat);
        await stage.Say(wat, "There's hundreds of them. They're climbing up every pillar.", Mood.Grim);
        stage.Film(new Shot(new Vector3(1.9f, -28.3f, -155), new Vector3(-0.25f, -28.5f, -159)) { Seconds = 5, Fov = 42 });
        await stage.Say(jory, "Then let's go! We can outrun them!", Mood.Afraid);
        await stage.Go(wat, new Vector3(0, -30, -161.6f), hero.JogSpeed, Compass.South);
        stage.Look(wat.GlobalPosition, hero, jory, tam);
        stage.Film(new Shot(new Vector3(1.9f, -28.4f, -158.8f), new Vector3(0, -28.55f, -161.6f)) { To = new Vector3(1.7f, -28.4f, -159.1f), Seconds = 12, Fov = 42 });
        stage.Look(new Vector3(0, -30, -159), wat);
        await stage.Say(wat, "No, we can't. They're faster than us. Somebody has to stop them right here.", Mood.Grim);
        stage.Film(new Shot(new Vector3(0.9f, -28.35f, -160.9f), new Vector3(-0.15f, -28.5f, -158.4f)) { Seconds = 6, Fov = 44 });
        await stage.Say(tam, "How, Wat? It's a bridge! There's no gate to shut!", Mood.Afraid);
        stage.Film(new Shot(new Vector3(1.5f, -28.9f, -159.2f), new Vector3(0, -29, -161.5f)) { Seconds = 5, Fov = 46 });
        PowderKeg keg = await Unload(stage, wat);
        await stage.Say(wat, "Then we get rid of the bridge.", Mood.Calm);
        wat.Figure.Motion.Rest(0.5f);
        stage.Look(jory.GlobalPosition, wat);
        stage.Film(new Shot(new Vector3(-0.6f, -28.35f, -160.3f), new Vector3(-1.65f, -28.45f, -158)) { Seconds = 6, Fov = 38 });
        await stage.Say(jory, "That's blasting powder? I asked you for a sip of that!", Mood.Afraid);
        stage.Film(new Shot(new Vector3(1.6f, -28.4f, -159), new Vector3(0, -28.45f, -161.6f)) { To = new Vector3(1.4f, -28.4f, -159.3f), Seconds = 9, Fov = 36 });
        await stage.Say(wat, "And I said no.", Mood.Happy);
        await stage.Say(wat, "Somebody has to stay here and light it. I can't run on this leg, so it's going to be me.", Mood.Calm);
        stage.Feel(Mood.Sad, hero, jory, tam);
        stage.Look(hero.GlobalPosition, wat);
        stage.Film(new Shot(new Vector3(0.7f, -28.35f, -160), new Vector3(1.6f, -28.45f, -157.6f)) { Seconds = 6, Fov = 36 });
        await stage.Say(hero, "Wat, no. There has to be another way.", Mood.Sad);
        stage.Film(new Shot(new Vector3(1, -28.38f, -159.6f), new Vector3(0, -28.42f, -161.6f)) { To = new Vector3(0.85f, -28.38f, -159.85f), Seconds = 10, Fov = 34 });
        await stage.Say(wat, "There isn't, lad. Nine years I've been in this war, and I wanted to see how it ends. You'll have to do that for me.", Mood.Sad);
        await stage.Shout(wat, "Now RUN! And don't look back!");

        // They run, and he looks the other way.
        stage.Put(hero, new Vector3(0.8f, -30, -165), Compass.North);
        stage.Put(jory, new Vector3(-0.8f, -30, -166.4f), Compass.North);
        stage.Put(tam, new Vector3(0.4f, -30, -167.6f), Compass.North);
        stage.Put(wat, new Vector3(0, -30, -161.6f), Compass.South);
        stage.Close(0, Compass.North);
        wat.IsActing = true;
        wat.Stance = "KegStand";
        wat.Gaze = new Vector3(0, -30, -140);
        stage.Follow(CastId.Jory, CastId.Tam);
        stage.Bar(new Vector3(0, -30, -164), new Vector3(20, 5, 0.6f), "What are you doing? I said run!", wat);
        await stage.Reach(place => place.Z < -182);
        await Fall(stage, keg);
    }

    // Off his back, and down before his feet.
    private async Task<PowderKeg> Unload(Stage stage, Comrade wat)
    {
        Vector3 place = new(0, -30, -161.14f);
        PowderKeg keg = new(stage.World, place);

        if (!stage.IsSkipping && wat.Figure.Motion.Perform("Kindle", 0.15f, 0.9f, 0, 1.3f, true))
        {
            await stage.Until(() => wat.Figure.Motion.ActTime >= 0.34f);
            wat.IsLaden = false;
            stage.World.Add(keg);
            await stage.Until(() =>
            {
                float time = wat.Figure.Motion.ActTime;

                // The strap by which he holds it is this long.
                Vector3 held = wat.Figure.Joint("LeftHand").Origin - new Vector3(0, 0.6f, 0);
                keg.GlobalPosition = held.Lerp(place, Mathf.SmoothStep(0.8f, 1.04f, time));
                return time >= 1.04f;
            });
            stage.Kit.Sounds.Play(Noise.LandHeavy, place, -8);
        }
        else
        {
            wat.IsLaden = false;
            stage.World.Add(keg);
        }

        keg.GlobalPosition = place;
        return keg;
    }

    // Where one of them hangs on the outside of the platform, on the one side and the other in turn, stands on the parapet, and lands behind it.
    private Vector3 Outside(int index)
        => new(Side(index) * 9.22f, -32.1f, chains[index / 2]);

    private Vector3 Rim(int index)
        => new(Side(index) * 8.8f, -29.05f, chains[index / 2]);

    private Vector3 Inside(int index)
        => new(Side(index) * 7.6f, -30, chains[index / 2]);

    private float Side(int index)
        => index % 2 == 0 ? 1 : -1;

    private async Task Fall(Stage stage, PowderKeg keg)
    {
        Hero hero = stage.Hero;
        World world = stage.World;
        Comrade wat = stage[CastId.Wat];
        Comrade jory = stage[CastId.Jory];
        Comrade tam = stage[CastId.Tam];
        stage.Open("the old man");
        stage.Unbar();
        stage.Put(wat, new Vector3(0, -30, -161.6f), Compass.South);
        stage.Put(hero, new Vector3(0.9f, -30, -186.4f), Compass.South);
        stage.Put(jory, new Vector3(-1.1f, -30, -185.6f), Compass.South);
        stage.Put(tam, new Vector3(-0.2f, -30, -187.4f), Compass.South);
        wat.Stance = "KegStand";
        stage.Feel(Mood.Afraid, hero, jory, tam);
        stage.Look(new Vector3(0, -30, -150), wat);
        stage.Film(new Shot(new Vector3(0.8f, -28.5f, -159.4f), new Vector3(0, -28.6f, -161.6f)) { Blend = 0, To = new Vector3(0.6f, -28.5f, -159.8f), Seconds = 3, Fov = 40 });

        // The first are over the parapets already, and more come up behind them.
        Foe[] first = stage.Bring((CastId.Rusher, new Vector3(-4.6f, -30, -150), Compass.North), (CastId.Rusher, new Vector3(4.2f, -30, -149), Compass.North), (CastId.Rusher, new Vector3(0.6f, -30, -146.6f), Compass.North), (CastId.Bearer, new Vector3(-1.4f, -30, -147.6f), Compass.North));
        Foe[] rest = stage.Hang([.. Enumerable.Range(0, 12).Select(index => (CastId.Rusher, Outside(index), index % 2 == 0 ? Compass.West : Compass.East))]);
        await stage.Wait(1.2f);

        for (int index = 0; index < rest.Length && !stage.IsSkipping; index++)
        {
            rest[index].ClimbIn(Rim(index), Inside(index), index * 0.18f);
        }

        stage.Send(first[0], new Vector3(-1.4f, -30, -158.6f), 4.6f, Compass.North);
        stage.Send(first[1], new Vector3(1.3f, -30, -157.6f), 4.6f, Compass.North);
        stage.Send(first[2], new Vector3(0.2f, -30, -155), 4.2f, Compass.North);
        stage.Send(first[3], new Vector3(-0.8f, -30, -153.4f), 3, Compass.North);
        stage.Swarm(new Vector3(0, -30, -152), 5);
        stage.Film(new Shot(new Vector3(2.6f, -27.6f, -166), new Vector3(0, -29.2f, -152)) { To = new Vector3(2.2f, -27.8f, -165.2f), Seconds = 4, Fov = 50 });
        await stage.Wait(2.3f);
        stage.Film(new Shot(new Vector3(-3.4f, -28.5f, -163.6f), new Vector3(0, -28.9f, -160)) { To = new Vector3(-3, -28.4f, -163.9f), Seconds = 5, Fov = 44 });
        wat.Stance = null;
        await stage.Strike(wat, first[0], HitResult.Killed);
        await stage.Wait(0.35f);
        await stage.Strike(wat, first[1], HitResult.Killed);
        wat.Stance = "KegStand";

        // By now they stand all around him, and none of them wants to be the next.
        for (int index = 0; index < rest.Length; index++)
        {
            float turn = Mathf.DegToRad(-75 + (index * 13.6f));
            float far = 3.4f + (index % 3 * 1.5f);
            Vector3 place = new(Math.Clamp(MathF.Sin(turn) * far, -2.5f, 2.5f), -30, -160.6f + (MathF.Cos(turn) * far));
            stage.Send(rest[index], place, 5, Compass.North);
        }

        stage.Film(new Shot(new Vector3(0.9f, -29.3f, -165.4f), new Vector3(0, -28.7f, -160)) { To = new Vector3(0.7f, -29.2f, -164.6f), Seconds = 6, Fov = 46 });
        await stage.Wait(0.9f);
        await stage.Say(wat, "Is that all of you?", Mood.Grim, BubbleShape.Shout);
        stage.Film(new Shot(new Vector3(0.75f, -29.1f, -159.3f), new Vector3(0, -29.15f, -161.4f)) { To = new Vector3(0.65f, -29.1f, -159.6f), Seconds = 3, Fov = 42 });
        wat.Figure.Motion.Perform("Kindle", 0.2f, 1.2f, 1.35f, 1.98f, true);
        await stage.Wait(0.5f);

        if (!stage.IsSkipping)
        {
            world.Effects.Play(Burst.Sparks, keg.GlobalPosition + new Vector3(0, 0.6f, 0), Vector3.Up, null, 1);
        }

        keg.Light();
        stage.Kit.Sounds.Play(Noise.FireLight, keg.GlobalPosition, 3);
        await stage.Say(wat, "Good.", Mood.Happy);
        stage.Film(new Shot(new Vector3(0.2f, -28.35f, -182.4f), new Vector3(-0.3f, -28.55f, -186.2f)) { To = new Vector3(0.1f, -28.35f, -182.7f), Seconds = 4, Fov = 40 });
        await stage.Shout(jory, "WAT!");
        stage.Feel(Mood.Sad, hero, jory, tam);

        // From the side, far enough away to see all of it go.
        stage.Film(new Shot(new Vector3(19, -25, -152), new Vector3(0, -30, -161)) { To = new Vector3(20.4f, -24.2f, -150.6f), AtEnd = new Vector3(0, -32.4f, -163), Seconds = 6, Fov = 56 });
        await stage.Wait(0.8f);

        if (stage.IsSkipping)
        {
            world.Shell.Enter(VaultArea.Causeway, VaultState.After);
            world.Remove(keg);
        }
        else
        {
            keg.Burst();
            stage.Slow(0.55f);
        }

        world.Dismiss(wat);
        await stage.Wait(1.5f);
        stage.Slow(1);
        stage.Kit.Sounds.Play(Tune.Fall, 2.5f);
        await stage.Wait(1.5f);
        world.Foes.ToList().ForEach(world.Dismiss);
        stage.Film(new Shot(new Vector3(1.4f, -27.9f, -190.4f), new Vector3(-0.2f, -29, -176)) { To = new Vector3(1.1f, -27.9f, -189.6f), Seconds = 5, Fov = 46 });
        await stage.Wait(2.4f);
        stage.Film(new Shot(new Vector3(1.9f, -28.45f, -182.3f), new Vector3(-0.1f, -28.55f, -186.2f)) { Seconds = 9, Fov = 42 });
        await stage.Say(tam, "He carried you across that river, Jory.", Mood.Sad);
        await stage.Say(jory, "I know. I never even thanked him.", Mood.Sad);
        await stage.Say(hero, "Then let's make it count. Come on.", Mood.Grim);
        stage.Kit.Sounds.Play(Tune.Descent, 3);
        BarBridge(stage);
        stage.Close(1, Compass.North);
        stage.Follow(CastId.Jory, CastId.Tam);
    }
}
