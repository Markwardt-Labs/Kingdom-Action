namespace Markwardt.MaximumMight;

/// <summary>The gatehall: everybody who is left of them, and a beam across the doors.</summary>
internal sealed class GatehallBeat : IBeat
{
    /// <inheritdoc />
    public StoryPoint Point => StoryPoint.Gatehall;

    /// <inheritdoc />
    public Setting Setting => new(new Vector3(0, 0, -21.4f), Compass.South, VaultState.After);

    /// <inheritdoc />
    public void Prepare(Stage stage)
        => stage.Dressing.Life.IsQuaking = true;

    /// <inheritdoc />
    public async Task Play(Stage stage)
    {
        World world = stage.World;
        Foe[] first = await Bar(stage);
        stage.Rouse(first);
        await stage.World.Clock.Until(() => first.Count(foe => foe.IsAlive) <= 1);
        Foe[] second = await stage.Arrive((CastId.Bearer, new Vector3(-1.4f, -3.4f, -28.6f), Compass.South), (CastId.Rusher, new Vector3(1.4f, -3.4f, -28.8f), Compass.South), (CastId.Thrower, new Vector3(0.8f, -4.6f, -31), Compass.South));
        stage.Kit.Sounds.Play(Noise.FoeGrowl, new Vector3(0, -2, -26), 5);
        stage.Hero.Mend(35);
        stage.Muse("And behind me. Good. I was getting bored.");
        stage.Rouse(second);
        await stage.World.Clock.Until(() => first.Concat(second).Count(foe => foe.IsAlive) <= 1);
        Foe[] third = await stage.Arrive((CastId.Rusher, new Vector3(-1.4f, -3.4f, -28.6f), Compass.South), (CastId.Rusher, new Vector3(1.4f, -3.4f, -28.8f), Compass.South), (CastId.Bearer, new Vector3(0, -4, -30), Compass.South), (CastId.Thrower, new Vector3(0.8f, -5, -32), Compass.South));
        stage.Hero.Mend(35);
        stage.Rouse(third);
        await stage.Beat(first.Concat(second).Concat(third));
        stage.Kit.Sounds.Sting(Tune.Victory);
        stage.Kit.Sounds.Play(null, 2.5f);
        await world.Clock.Wait(1.4f);
        stage.Muse("Now. The door.");
        await stage.Offer(new Vector3(0, 2.1f, -1.9f), 2.8f, "Heave the beam aside");
        await Heave(stage);
    }

    private async Task<Foe[]> Bar(Stage stage)
    {
        Hero hero = stage.Hero;
        Beam beam = stage.Dressing.Beam!;
        stage.Open("the barred door");
        stage.Kit.Sounds.Play(Tune.Champion, 1);
        stage.Put(hero, new Vector3(0, 0, -21.2f), Compass.South);
        stage.Send(hero, new Vector3(0, 0, -18.4f), hero.JogSpeed, Compass.South);

        // The picture is on him while they step in behind it.
        stage.Film(new Shot(new Vector3(1.4f, 2, -15.6f), new Vector3(0, 1.8f, -19.6f)) { Blend = 0, To = new Vector3(1.2f, 2, -15.7f), Seconds = 3, Fov = 42 });
        Foe[] foes = stage.Bring(
            (CastId.Rusher, new Vector3(-1.6f, 0, -5.4f), Compass.South),
            (CastId.Rusher, new Vector3(1.6f, 0, -5.2f), Compass.South),
            (CastId.Bearer, new Vector3(0, 0, -7.4f), Compass.South),
            (CastId.Rusher, new Vector3(-3.2f, 0, -8), Compass.North),
            (CastId.Rusher, new Vector3(3.2f, 0, -8.2f), Compass.North));
        await stage.Wait(1.4f);
        stage.Film(new Shot(new Vector3(2.4f, 2.6f, -13.6f), new Vector3(0, 1.9f, -2)) { To = new Vector3(1.6f, 2.2f, -12.4f), AtEnd = new Vector3(0, 1.45f, -5.5f), Seconds = 4, Fov = 46 });

        // The beam comes down as he looks.
        double begin = stage.World.Clock.Now;

        while (!stage.IsSkipping && stage.World.Clock.Now < begin + 1.1f)
        {
            float share = (float)(stage.World.Clock.Now - begin) / 1.1f;
            beam.Carry(Mathf.Lerp(3.6f, 2.2f, share * share), 0.1f * (1 - share));
            await stage.World.Clock.Wait(0.01f);
        }

        beam.Carry(2.2f, 0);

        if (!stage.IsSkipping)
        {
            stage.Kit.Sounds.Play(Noise.Beam, new Vector3(0, 2, -1.8f), 3);
            stage.World.Camera.Shake(0.7f);
            stage.World.Effects.Dust(new Vector3(0, 2, -2), 1.6f);
        }

        stage.Look(hero.GlobalPosition, foes);
        await stage.Shout(foes[2], "THE DOOR IS SHUT! NOBODY LEAVES!");
        stage.Film(new Shot(new Vector3(1.9f, 1.1f, -15.9f), new Vector3(0.1f, 1.6f, -18.4f)) { To = new Vector3(1.6f, 1.05f, -15.4f), Seconds = 7, Fov = 42 });
        await stage.Say(hero, "I have climbed out of a mountain today. Do you really think it will be the door?", Mood.Happy);
        stage.Close(0.9f, Compass.South);
        stage.Title(Point);
        return foes;
    }

    private async Task Heave(Stage stage)
    {
        Hero hero = stage.Hero;
        World world = stage.World;
        Beam beam = stage.Dressing.Beam!;
        stage.Open("the beam");
        stage.Film(new Shot(new Vector3(3.4f, 1.3f, -5.4f), new Vector3(0, 1.7f, -2)) { To = new Vector3(3, 1.2f, -5), Seconds = 6, Fov = 44 });
        await stage.Go(hero, new Vector3(0, 0, -2.55f), 2.6f, Compass.South);
        hero.Figure.Arm(false);
        hero.Figure.Face.Mood = Mood.Hurt;
        bool isKnown = hero.Figure.Motion.Knows("Heave");
        _ = stage.Perform(hero, isKnown ? "Heave" : "Push", false, 1, 0.25f);
        stage.Kit.Sounds.Play(Noise.ManEffort, hero.GlobalPosition, 2, hero.Member.Pitch);
        double begin = world.Clock.Now;
        float lift = isKnown ? HeaveLift(hero) : 1.6f;

        while (!stage.IsSkipping && world.Clock.Now < begin + lift)
        {
            float share = (float)(world.Clock.Now - begin) / lift;
            beam.Carry(2.2f + (0.75f * share * share) + (MathF.Sin(share * 50) * 0.012f), 0.05f * MathF.Sin(share * 7));
            await world.Clock.Wait(0.01f);
        }

        stage.Kit.Sounds.Play(Noise.ManRoar, hero.GlobalPosition, -3, 0.95f);
        beam.Throw();
        await stage.Wait(1.5f);
        hero.Figure.Arm(true);
        hero.Figure.Face.Mood = Mood.Calm;
        stage.Dressing.Life.Quake(1.5f);
        await stage.Wait(0.6f);
        hero.Stance = "Push";
        stage.Dressing.Doors.Swing(1, stage.IsSkipping ? 0.01f : 3.4f);
        stage.Kit.Sounds.Play(Tune.Dawn, 0.2f);
        world.Seen = VaultArea.Gatehall;
        stage.Film(new Shot(new Vector3(-1.1f, 1.2f, -7.4f), new Vector3(0, 1.9f, 0)) { To = new Vector3(-0.7f, 1.5f, -6.2f), Seconds = 5, Fov = 46 });
        await stage.Wait(2.4f);
        hero.Stance = null;
        await stage.Wait(0.6f);
        stage.Send(hero, new Vector3(0, 0, 3.6f), hero.JogSpeed, Compass.South);
        await stage.Wait(1.3f);
    }

    // When the arms are up, in the movement that throws the beam.
    private float HeaveLift(Hero hero)
        => hero.Figure.Motion.LengthOf("Heave") * 0.6f;
}
