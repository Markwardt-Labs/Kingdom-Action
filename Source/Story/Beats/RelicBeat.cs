namespace Markwardt.MaximumMight;

/// <summary>The relic: a fight that cannot be won, and what the Wellstone makes of the man who holds it.</summary>
internal sealed class RelicBeat : IBeat
{
    private readonly Color violet = new(0.7f, 0.45f, 1);

    /// <inheritdoc />
    public StoryPoint Point => StoryPoint.Relic;

    /// <inheritdoc />
    public Setting Setting => new(new Vector3(34, -36, -269.4f), Compass.North, VaultState.Before);

    /// <inheritdoc />
    public void Prepare(Stage stage)
        => stage.Kit.Sounds.Play(Tune.Relic, 2.5f);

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
        stage.Open("the wellstone");
        stage.Send(hero, new Vector3(34, -36, -274.4f), 1.6f, Compass.North);
        stage.Film(new Shot(new Vector3(34.9f, -34.1f, -268.4f), new Vector3(34, -33.6f, -290)) { To = new Vector3(34.7f, -34.1f, -271.6f), Seconds = 6, Fov = 50 });
        await stage.Wait(4.2f);
        stage.Film(new Shot(new Vector3(37.4f, -34.4f, -293), new Vector3(33.4f, -33.4f, -288)) { To = new Vector3(36.2f, -34.2f, -293.4f), AtEnd = new Vector3(33.9f, -33.6f, -285), Seconds = 8, Fov = 44 });
        await stage.Wait(2.6f);
        await stage.Think("It is not a story.");
        stage.Film(new Shot(new Vector3(33.3f, -34.4f, -276.2f), new Vector3(34, -34.5f, -274.4f)) { Seconds = 6, Fov = 40 });
        await stage.Think("I do not even know how one picks it up.", Mood.Afraid);
        stage.Close(1.2f, Compass.North);
        stage.Title(Point);
        hero.IsSolemn = true;
    }

    // They come from everywhere, and there is no end to them.
    private async Task Lose(Stage stage)
    {
        Hero hero = stage.Hero;
        World world = stage.World;
        await stage.Reach(place => place.Z < -281.4f);
        IReadOnlyList<PassageGrate> grates = stage.Dressing.Grates;

        // Whoever can get behind a grate unseen waits there until it breaks.
        Foe[][] waiting = [.. grates.Select(grate => IsFree(stage, grate) ? Come(stage, grate) : [])];

        foreach (PassageGrate grate in grates)
        {
            grate.Rattle();
            await world.Clock.Wait(0.22f);
        }

        stage.Muse("No. Not now.");
        await world.Clock.Wait(0.8f);
        hero.IsSolemn = false;
        hero.IsKept = true;
        stage.Kit.Sounds.Play(Tune.FirstBlood, 0.6f);

        for (int index = 0; index < grates.Count; index++)
        {
            grates[index].Rattle();
            await world.Clock.Wait(0.3f);
            grates[index].Break();
            stage.Rouse(waiting[index]);
        }

        stage.Bar(new Vector3(34, -36, -268), new Vector3(6, 5, 0.6f), "There is nothing back there but more of them.");
        double end = world.Clock.Now + 42;
        int next = 0;

        while (hero.Health > 22 && world.Clock.Now < end)
        {
            await world.Clock.Wait(1.1f);

            // More of them come out of whichever passage he is not looking into.
            if (world.Foes.Count(foe => foe.IsAlive) < 7 && Enumerable.Range(next, grates.Count).Select(index => grates[index % grates.Count]).FirstOrDefault(grate => IsFree(stage, grate)) is { } way)
            {
                next++;
                stage.Rouse(Come(stage, way));
            }
        }

        stage.Unbar();
    }

    private Foe[] Come(Stage stage, PassageGrate grate)
    {
        float yaw = MathF.Atan2(grate.Inward.X, grate.Inward.Z);
        return stage.Bring([.. Behind(grate).Select(place => (CastId.Rusher, place, yaw))]);
    }

    private bool IsFree(Stage stage, PassageGrate grate)
        => !Behind(grate).Any(stage.IsWatched);

    // Where two of them stand in the passage behind a grate.
    private Vector3[] Behind(PassageGrate grate)
    {
        Vector3 aside = new(grate.Inward.Z, 0, -grate.Inward.X);
        return [grate.GlobalPosition - (grate.Inward * 3) + (aside * 0.8f), grate.GlobalPosition - (grate.Inward * 4.4f) - (aside * 0.8f)];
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
        stage.Film(new Shot(new Vector3(34.5f, -33.4f, -284.5f), new Vector3(34, -33.7f, -286.2f)) { Blend = 0, Seconds = 3, Fov = 36 });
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
        stage.Film(new Shot(new Vector3(37.3f, -33.7f, -287.2f), new Vector3(34.1f, -34.1f, -288.4f)) { To = new Vector3(36.7f, -33.8f, -287.6f), AtEnd = new Vector3(34.1f, -34, -289), Seconds = 9, Fov = 38 });
        await stage.Go(hero, new Vector3(34, -35, -288.4f), 0.8f, Compass.North);
        await stage.Say(hero, "Sorry, Fenn. It should have been you.", Mood.Sad);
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
            float turn = Mathf.DegToRad(-80 + (index * 27));
            stage.Send(foes[index], new Vector3(34 + (MathF.Sin(turn) * 2.7f), -35, -288 + (MathF.Cos(turn) * 2.7f)), 1.15f, turn + MathF.PI);
        }

        stage.Film(new Shot(new Vector3(31.4f, -34.4f, -285.6f), new Vector3(34, -34.3f, -288.3f)) { To = new Vector3(32.4f, -34.3f, -286), Seconds = 6, Fov = 40 });
        await At(1.2f);
        await stage.Say(hero, "At least... I found it.", Mood.Hurt);
        await At(4.6f);
        stage.Film(new Shot(new Vector3(34.5f, -33.2f, -289.7f), new Vector3(34, -33.4f, -285)) { To = new Vector3(34.4f, -33.4f, -289.5f), Seconds = 3.4f, Fov = 46 });
        Foe last = foes[Math.Min(3, foes.Length - 1)];
        string raise = last.Kind.Second.Clip;
        float impact = last.Kind.Second.Impacts[0];
        await At(MathF.Max(4.7f, 7.6f - impact));

        if (!stage.IsSkipping)
        {
            last.Figure.Motion.Perform(raise, 0.15f, 1, 0, impact - 0.12f, true);
            stage.Kit.Sounds.Play(Noise.FoeAttack, last.GlobalPosition);
        }

        await At(7.72f);

        if (!stage.IsSkipping)
        {
            stage.Kit.Sounds.Play(Noise.RelicBurst, relic.GlobalPosition, 3);
        }

        await At(8);
        Burst(stage, 1);
        world.Sky.Glare = 5;
        relic.Power = 4;
        hero.Figure.Motion.Rest(0);
        hero.Stance = hero.Figure.Motion.Knows("Lifted") ? "Lifted" : "Airborne";

        foreach (Foe foe in foes)
        {
            Vector3 way = hero.WayTo(foe.GlobalPosition).Normalized();
            foe.Stay();
            foe.Suffer(new Hit(null, 1000, way, 13, true));
        }

        stage.Film(new Shot(new Vector3(34.6f, -34.6f, -281), new Vector3(34, -33.7f, -288)) { To = new Vector3(33.6f, -34.7f, -282.6f), Seconds = 3.2f, Fov = 46 });
        _ = Dim(stage, 2.4f);
        await At(11);
        Burst(stage, 0.6f);
        _ = Swell(stage, 1, 1.05f);
        stage.Film(new Shot(new Vector3(35.8f, -33.6f, -285.4f), new Vector3(34, -33.7f, -288)) { To = new Vector3(35.3f, -33.4f, -285.7f), Seconds = 3, Fov = 36 });
        await At(14);
        Burst(stage, 0.8f);
        world.Sky.Glare = MathF.Max(world.Sky.Glare, 3.6f);
        hero.Rise();
        hero.Stance = hero.Figure.Motion.Knows("Lifted") ? "Lifted" : "Airborne";
        hero.Figure.Scale = Vector3.One * 0.9f;
        _ = Dim(stage, 1.6f);
        stage.Film(new Shot(new Vector3(31.9f, -34.7f, -285.2f), new Vector3(34, -33.6f, -288)) { To = new Vector3(32.4f, -34.8f, -284.6f), Seconds = 3, Fov = 40 });
        await At(17);
        Burst(stage, 1);
        _ = Swell(stage, 0.9f, 1);
        world.Camera.Shake(1.4f);
        stage.Film(new Shot(new Vector3(34.3f, -34.6f, -284.3f), new Vector3(34, -33.5f, -288)) { To = new Vector3(34.1f, -34.5f, -285), Seconds = 3, Fov = 42 });
        await At(19.75f);
        world.Sky.Glare = stage.IsSkipping ? 1 : 6;

        // Nobody sees the vault crack in so much light.
        stage.Dressing.Put(VaultState.After);
        world.Refresh();
        relic = stage.Dressing.Relic;
        relic.Drain();
        relic.Lay(new Vector3(35.3f, -34.86f, -287.1f), new Vector3(0.5f, 0.4f, 1.3f));
        hero.Figure.Scale = Vector3.One;
        _ = Dim(stage, 1.2f);
        await At(20);

        if (!stage.IsSkipping)
        {
            Burst(stage, 1.2f);
            stage.Dressing.Life.Quake(1.3f);
            stage.Kit.Sounds.Play(Noise.ManRoar, hero.GlobalPosition, 2, 0.9f);
        }

        hero.Stance = null;
        hero.Figure.Face.Mood = Mood.Roaring;
        _ = stage.Perform(hero, hero.Figure.Motion.Knows("Roar") ? "Roar" : "Rally", false, 1, 0.1f);
        stage.Film(new Shot(new Vector3(34.8f, -34.75f, -284.9f), new Vector3(34, -33.7f, -288)) { To = new Vector3(33.4f, -34.7f, -284.2f), Seconds = 4.5f, Fov = 46 });
        await At(24.2f);
        hero.Figure.Face.Mood = Mood.Calm;
        hero.Figure.Arm(false);
        _ = stage.Perform(hero, hero.Figure.Motion.Knows("Hands") ? "Hands" : "Listen", false, 1, 0.4f);
        stage.Film(new Shot(new Vector3(32.8f, -33.4f, -286.1f), new Vector3(34, -33.55f, -288)) { To = new Vector3(33, -33.4f, -285.9f), Seconds = 7, Fov = 40 });
        await At(26);
        await stage.Say(hero, "I liked that shirt.");
        hero.IsKept = false;
        await stage.Wait(0.4f);
        hero.Figure.Arm(true);

        Task At(float second)
            => stage.Until(() => world.Clock.Now >= zero + second);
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
