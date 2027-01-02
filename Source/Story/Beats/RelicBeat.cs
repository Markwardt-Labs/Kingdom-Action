namespace Markwardt.MaximumMight;

/// <summary>The relic: a fight that cannot be won, and what the Heartquake makes of the man who holds it.</summary>
internal sealed class RelicBeat : IBeat
{
    private readonly DomeBook dome = new();
    private readonly Color violet = new(0.7f, 0.45f, 1);

    /// <inheritdoc />
    public StoryPoint Point => StoryPoint.Relic;

    /// <inheritdoc />
    public Setting Setting => new(new Vector3(34, -36, -269.4f), Compass.North, VaultState.Before);

    /// <inheritdoc />
    public void Prepare(Stage stage)
    {
        stage.Kit.Sounds.Play(Tune.Relic, 2.5f);
        stage.World.Shell.Enter(VaultArea.Causeway, VaultState.After);
        stage.World.Shell.Enter(VaultArea.Undercroft, VaultState.After);
    }

    /// <inheritdoc />
    public async Task Play(Stage stage)
    {
        await Behold(stage);
        await Lose(stage);
        await Seize(stage);
        await Change(stage);
    }

    private async Task Behold(Stage stage)
    {
        Hero hero = stage.Hero;
        stage.Open("the heartquake");
        stage.Send(hero, new Vector3(34, -36, -274.4f), 1.6f, Compass.North);
        stage.Film(new Shot(new Vector3(34.9f, -34.1f, -268.4f), new Vector3(34, -33.6f, -290)) { To = new Vector3(34.7f, -34.1f, -271.6f), Seconds = 6, Fov = 50 });
        await stage.Wait(4.2f);
        stage.Film(new Shot(new Vector3(37.4f, -34.4f, -293), new Vector3(33.4f, -33.4f, -288)) { To = new Vector3(36.2f, -34.2f, -293.4f), AtEnd = new Vector3(33.9f, -33.6f, -285), Seconds = 8, Fov = 44 });
        await stage.Wait(2.6f);
        await stage.Think("It's real. It's actually here.");
        stage.Film(new Shot(new Vector3(33.3f, -34.4f, -276.2f), new Vector3(34, -34.5f, -274.4f)) { Seconds = 6, Fov = 40 });
        await stage.Think("How am I even supposed to pick that up?", Mood.Afraid);
        stage.Close(1.2f, Compass.North);
        stage.Title(Point);
    }

    // They leap in through the holes in the dome, and all of them go for him at once.
    private async Task Lose(Stage stage)
    {
        Hero hero = stage.Hero;
        World world = stage.World;
        await stage.Reach(place => place.Z < -281.4f);

        foreach (PassageGrate grate in stage.Dressing.Grates)
        {
            grate.Rattle();
            await world.Clock.Wait(0.16f);
        }

        stage.Swarm(new Vector3(34, -14, -290), 5);
        stage.Muse("Oh no. They're up there!");
        hero.IsKept = true;
        stage.Kit.Sounds.Play(Tune.FirstBlood, 0.6f);
        stage.Bar(new Vector3(34, -36, -268), new Vector3(6, 5, 0.6f), "The way back is buried. I can't get out that way.");
        await world.Clock.Wait(0.7f);
        world.IsFrenzied = true;
        double end = world.Clock.Now + 30;
        int next = 0;

        while (hero.Health > 22 && world.Clock.Now < end)
        {
            // One out of every hole, and again as long as there is room for them.
            int count = Math.Min(dome.Holes.Count, 13 - world.Foes.Count(foe => foe.IsAlive));

            for (int index = 0; index < count; index++)
            {
                DomeHole hole = dome.Holes[next++ % dome.Holes.Count];
                Foe foe = stage.Hang((CastId.Rusher, hole.Start, 0))[0];
                foe.PlungeIn(hole.Rim, hole.Landing + new Vector3((world.Dice.NextSingle() - 0.5f) * 2, 0, (world.Dice.NextSingle() - 0.5f) * 2), index * 0.17f);
                stage.Rouse([foe]);
            }

            double nextAt = world.Clock.Now + 2.6;
            await world.Clock.Until(() => hero.Health <= 22 || world.Clock.Now > nextAt);
        }

        stage.Unbar();
    }

    private async Task Seize(Stage stage)
    {
        Hero hero = stage.Hero;
        World world = stage.World;
        Relic relic = stage.Dressing.Relic;
        stage.Open("the last of six");
        stage.Kit.Sounds.Play(Tune.Relic, 1);
        stage.Put(hero, new Vector3(34, -35, -286.2f), Compass.South);

        // The picture is close on him while those that were there go and the ring of them closes behind it.
        stage.Film(new Shot(new Vector3(34.6f, -33.4f, -283.9f), new Vector3(34, -33.5f, -286.2f)) { Blend = 0, Seconds = 3, Fov = 36 });
        world.Foes.ToList().ForEach(world.Dismiss);
        Foe[] foes = stage.Bring([.. Enumerable.Range(0, 7).Select(index =>
        {
            float turn = Mathf.DegToRad(-66 + (index * 22));
            Vector3 place = new(34 + (MathF.Sin(turn) * 8.4f), -36, -288 + (MathF.Cos(turn) * 8.4f));
            return (CastId.Rusher, place, turn + MathF.PI);
        })]);

        foreach (Foe foe in foes)
        {
            foe.Gaze = hero.GlobalPosition;
        }

        await stage.Wait(1);
        stage.Send(foes[3], new Vector3(34, -35, -284.3f), 5, Compass.North);
        stage.Film(new Shot(new Vector3(37.2f, -34, -284.4f), new Vector3(34, -34.1f, -286)) { Seconds = 4, Fov = 42 });
        await stage.Until(() => foes[3].Errand is null);
        hero.Gaze = foes[3].GlobalPosition;
        await stage.Strike(foes[3], hero, HitResult.Landed);
        _ = stage.Perform(hero, hero.Figure.Motion.Knows("Struck") ? "Struck" : "HitHead", true, 1, 0.22f);
        hero.Figure.Face.Mood = Mood.Hurt;
        world.Camera.Shake(1);
        await stage.Wait(1.7f);
        stage.Kit.Sounds.Play(Noise.FoeGrowl, foes[3].GlobalPosition, 2);
        hero.Figure.Motion.Rest(0.6f);
        hero.Stance = hero.Figure.Motion.Knows("Hurt") ? "Hurt" : "Kneel";
        stage.Film(new Shot(new Vector3(37.3f, -33.7f, -287.2f), new Vector3(34.1f, -33.85f, -287.8f)) { To = new Vector3(36.7f, -33.8f, -287.6f), AtEnd = new Vector3(34.1f, -33.95f, -289), Seconds = 9, Fov = 42 });
        await stage.Go(hero, new Vector3(34, -35, -288.4f), 0.8f, Compass.North);
        await stage.Say(hero, "I'm sorry, Ser Aldous. It should have been you.", Mood.Sad);
        await stage.Perform(hero, "Seize", true, 1.1f, 0.3f);
        stage.Kit.Sounds.Play(Noise.RelicTake, relic.GlobalPosition);
        relic.Give(hero);
        stage.Look(new Vector3(34, -35, -280), hero);
    }

    // The picture keeps to the music: silence at 7.5, the strike at 8, the body grows at 11, 14 and 17, and the band comes in at 20.
    private async Task Change(Stage stage)
    {
        Hero hero = stage.Hero;
        World world = stage.World;
        Relic relic = stage.Dressing.Relic;
        Foe[] foes = [.. world.Foes];
        double zero = world.Clock.Now;
        stage.Kit.Sounds.Play(Tune.Transformation, 0.15f);
        hero.Stance = hero.Figure.Motion.Knows("Dying") ? "Dying" : "Kneel";
        hero.Figure.Motion.Rest(0.5f);

        for (int index = 0; index < foes.Length; index++)
        {
            float turn = Mathf.DegToRad(-122 + (index * 21));
            stage.Send(foes[index], new Vector3(34 + (MathF.Sin(turn) * 2.7f), -35, -288 + (MathF.Cos(turn) * 2.7f)), 1.15f, turn + MathF.PI);
        }

        RelicStorm storm = world.Add(new RelicStorm(world, hero, relic), VaultArea.RelicChamber);
        storm.Goal = 0.12f;
        stage.Film(new Shot(new Vector3(31.4f, -34.4f, -285.6f), new Vector3(34, -34.3f, -288.3f)) { To = new Vector3(32.4f, -34.3f, -286), Seconds = 6, Fov = 40 });
        await At(1.2f);
        await stage.Say(hero, "At least... I found it.", Mood.Hurt);
        await At(4.4f);

        // Exactly from the side: the one who wants to end it leaps, and at the highest point of his leap everything holds its breath.
        Foe last = foes[Math.Min(3, foes.Length - 1)];
        Vector3 from = new(34, -36, -282.2f);
        Vector3 over = new(34, -35, -287.2f);
        float length = 1;

        if (!stage.IsSkipping)
        {
            last.Put(from, Compass.North);
            storm.Goal = 0.35f;
        }

        stage.Film(new Shot(new Vector3(42.4f, -34.2f, -285.2f), new Vector3(34, -33.3f, -285.7f)) { To = new Vector3(40.8f, -34.3f, -285.2f), Seconds = 3.6f, Fov = 41, Sway = 0.15f });
        await At(6.42f);

        if (!stage.IsSkipping)
        {
            last.Figure.Motion.Perform("Pounce", 0.15f, 0.6f, 0, -1, true);
            stage.Kit.Sounds.Play(Noise.FoeAttack, last.GlobalPosition, 3);
        }

        await At(7.5f - (length * 0.5f));

        if (!stage.IsSkipping)
        {
            last.Fly(new Flight(over, length) { Height = 1.3f });
        }

        await At(7.5f);

        if (!stage.IsSkipping)
        {
            foreach (Foe foe in foes)
            {
                foe.IsFrozen = true;
            }
        }

        // It leaves his hands and rises between the two of them.
        relic.Hover(hero);
        relic.Power = 2.2f;
        storm.Goal = 0.7f;
        await At(7.72f);

        if (!stage.IsSkipping)
        {
            stage.Kit.Sounds.Play(Noise.RelicBurst, relic.GlobalPosition, 3);
        }

        await At(8.35f);
        Burst(stage, 1);
        storm.Burst(1.2f);
        storm.Goal = 1;
        world.Sky.Glare = 5;
        relic.Power = 4;
        hero.Figure.Motion.Rest(0);
        hero.Stance = "Lifted";

        foreach (Foe foe in foes)
        {
            Vector3 way = hero.WayTo(foe.GlobalPosition).Normalized();
            foe.IsFrozen = false;
            foe.Stay();
            foe.Suffer(new Hit(null, 1000, way, 13, true));
        }

        // The picture stays where it is a moment longer, for the one in the air to be blown out of it.
        await At(9.1f);
        stage.Film(new Shot(new Vector3(35.4f, -35.2f, -279.4f), new Vector3(34, -32.5f, -288)) { To = new Vector3(33, -35.1f, -281.2f), Seconds = 2.6f, Fov = 54 });
        Task dimming = Dim(stage, 2.2f);
        Task rising = Float(stage, 0.95f, 2.2f);
        await At(11);
        Burst(stage, 0.6f);
        storm.Burst(0.7f);
        Task growing = Swell(stage, 1, 1.05f);
        stage.Film(new Shot(new Vector3(36.6f, -33.4f, -285), new Vector3(34, -32.2f, -288)) { To = new Vector3(35.8f, -33.9f, -284.6f), Seconds = 3, Fov = 50 });
        await At(14);
        Burst(stage, 0.8f);
        storm.Burst(1);

        // When the scene is skipped they end a moment after this, and must not undo what follows.
        await rising;
        await growing;
        await dimming;
        world.Sky.Glare = MathF.Max(world.Sky.Glare, 3.6f);
        hero.Rise();
        hero.Stance = "Lifted";
        hero.Figure.Scale = Vector3.One * 0.9f;
        hero.Figure.Position = new Vector3(0, stage.IsSkipping ? 0 : 0.95f, 0);
        dimming = Dim(stage, 1.6f);
        stage.Film(new Shot(new Vector3(31.2f, -35.2f, -284.4f), new Vector3(34, -32.3f, -288)) { To = new Vector3(32, -35.3f, -283.6f), Seconds = 3, Fov = 52 });
        await At(17);
        Burst(stage, 1);
        storm.Burst(1.4f);
        growing = Swell(stage, 0.9f, 1);
        world.Camera.Shake(1.4f);
        stage.Film(new Shot(new Vector3(34.4f, -35, -283.6f), new Vector3(34, -32.4f, -288)) { To = new Vector3(34.1f, -34.8f, -284.8f), Seconds = 3, Fov = 52 });
        await At(19.75f);
        await dimming;
        world.Sky.Glare = stage.IsSkipping ? 1 : 6;

        // Nobody sees the vault crack in so much light.
        storm.Source = null;
        stage.Dressing.Put(VaultState.After);
        world.Refresh();
        relic = stage.Dressing.Relic;
        relic.Drain();
        relic.Lay(new Vector3(35.3f, -34.86f, -287.1f), new Vector3(0.5f, 0.4f, 1.3f));
        await growing;
        hero.Figure.Scale = Vector3.One;
        hero.Figure.Position = Vector3.Zero;
        dimming = Dim(stage, 1.2f);
        await At(20);

        if (!stage.IsSkipping)
        {
            Burst(stage, 1.2f);
            storm.Burst(2, true);
            storm.Goal = 0;
            world.Pound(hero.GlobalPosition, 2);
            stage.Dressing.Life.Quake(1.3f);
            stage.Kit.Sounds.Play(Noise.ManRoar, hero.GlobalPosition, 2, 0.9f);
        }

        hero.Stance = null;
        hero.Figure.Face.Mood = Mood.Roaring;
        _ = stage.Perform(hero, "Roar", false, 1, 0.1f);
        stage.Film(new Shot(new Vector3(34.8f, -34.75f, -284.5f), new Vector3(34, -33.7f, -288)) { To = new Vector3(33.4f, -34.7f, -283.8f), Seconds = 4.5f, Fov = 48 });
        await At(24.2f);
        hero.Figure.Face.Mood = Mood.Calm;
        hero.Figure.Arm(false);
        _ = stage.Perform(hero, "Hands", false, 1, 0.4f);
        stage.Film(new Shot(new Vector3(32.6f, -33.2f, -285.7f), new Vector3(34, -33.3f, -288)) { To = new Vector3(32.8f, -33.2f, -285.5f), Seconds = 7, Fov = 42 });
        await At(26);
        await stage.Say(hero, "I liked that shirt.");
        await dimming;

        // The battle that follows has a beginning of its own, which whoever has seen all of this has heard already.
        if (stage.IsSkipping)
        {
            stage.Kit.Sounds.Play(null, 0.5f);
        }

        world.Remove(storm);
        hero.IsKept = false;
        await stage.Wait(0.4f);
        hero.Figure.Arm(true);

        Task At(float second)
            => stage.Until(() => world.Clock.Now >= zero + second);
    }

    // He is lifted off the ground, and nothing holds him but the light.
    private async Task Float(Stage stage, float height, float seconds)
    {
        World world = stage.World;
        double begin = world.Clock.Now;

        while (!stage.IsSkipping && world.Clock.Now < begin + seconds)
        {
            float share = (float)(world.Clock.Now - begin) / seconds;
            stage.Hero.Figure.Position = new Vector3(0, height * share * share * (3 - (2 * share)), 0);
            await world.Clock.Wait(0.01f);
        }
    }

    private void Burst(Stage stage, float strength)
    {
        if (stage.IsSkipping)
        {
            return;
        }

        Vector3 place = stage.Hero.Middle;
        stage.Hero.Figure.Flash(new Color(0.86f, 0.7f, 1, 0.95f), 0.8f);
        stage.World.Effects.Flash(place, violet, 26 * strength, 0.9f, 22);
        stage.World.Effects.Ring(stage.Hero.GlobalPosition + new Vector3(0, 0.12f, 0), 16 * strength, violet with { A = 0.9f }, 0.8f);
        stage.World.Effects.Play(MaximumMight.Burst.Motes, place, Vector3.Up, violet, 2.6f * strength);
        stage.World.Effects.Play(MaximumMight.Burst.Sparks, place, Vector3.Up, violet, 2 * strength);
        stage.World.Effects.Dust(stage.Hero.GlobalPosition, 2.6f * strength);
        stage.World.Camera.Shake(1.1f * strength);
        stage.Kit.Sounds.Play(Noise.MagicBurst, place, 0, 0.7f);
    }

    private async Task Dim(Stage stage, float seconds)
    {
        World world = stage.World;
        float from = world.Sky.Glare;
        double begin = world.Clock.Now;

        while (!stage.IsSkipping && world.Clock.Now < begin + seconds)
        {
            float share = (float)(world.Clock.Now - begin) / seconds;
            world.Sky.Glare = Mathf.Lerp(from, 1, 1 - ((1 - share) * (1 - share)));
            await world.Clock.Wait(0.01f);
        }

        world.Sky.Glare = 1;
    }

    private async Task Swell(Stage stage, float from, float to)
    {
        double begin = stage.World.Clock.Now;

        while (!stage.IsSkipping && stage.World.Clock.Now < begin + 0.45f)
        {
            float share = (float)(stage.World.Clock.Now - begin) / 0.45f;

            // A little too far, and back.
            float size = from + ((to - from) * (share + (MathF.Sin(share * MathF.PI) * 0.7f)));
            stage.Hero.Figure.Scale = Vector3.One * size;
            await stage.World.Clock.Wait(0.01f);
        }

        stage.Hero.Figure.Scale = Vector3.One * to;
    }
}
