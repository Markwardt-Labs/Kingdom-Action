namespace Markwardt.MaximumMight;

/// <summary>The fall: the soldier at the campfire looks out at the burning capital and tells how it came to this, and Ser Aldous tells the squad why they are here.</summary>
internal sealed class FallBeat : IBeat
{
    // Toward the capital from the fire, and to the left of that.
    private readonly Vector3 view = new(MathF.Cos(Mathf.DegToRad(Capital.View)), 0, MathF.Sin(Mathf.DegToRad(Capital.View)));
    private readonly Vector3 aside = new(MathF.Sin(Mathf.DegToRad(Capital.View)), 0, -MathF.Cos(Mathf.DegToRad(Capital.View)));

    /// <inheritdoc />
    public StoryPoint Point => StoryPoint.Fall;

    /// <inheritdoc />
    public Setting Setting => new(new Vector3(-19.4f, -8, 60.7f), Mathf.DegToRad(90 - Capital.View), VaultState.Before) { Squad = [CastId.Fenn, CastId.Wat, CastId.Hob, CastId.Jory, CastId.Tam] };

    /// <inheritdoc />
    public void Prepare(Stage stage)
    {
        Gather(stage);
        Sit(stage, stage.Hero);
        Sit(stage, stage[CastId.Hob]);

        // At first he is seen alone. The others are there once the eye comes back from the capital.
        foreach (Comrade comrade in stage.World.Comrades)
        {
            comrade.Visible = false;
        }
    }

    /// <inheritdoc />
    public async Task Play(Stage stage)
    {
        await Tell(stage);
        await Muster(stage);
    }

    /// <summary>Puts the squad around the fire of their camp, which burns.</summary>
    /// <param name="stage">What the story is told with.</param>
    public void Gather(Stage stage)
    {
        stage.Dressing.Camp.Fire.Strength = 1;
        Vector3 hearth = stage.Dressing.Camp.Hearth;
        (Actor Who, Vector3 Place)[] places =
        [
            (stage.Hero, Seat(stage, "Log_3")),
            (stage[CastId.Hob], Seat(stage, "Log_2")),
            (stage[CastId.Fenn], hearth + (view * 3.1f) + (aside * 0.75f)),
            (stage[CastId.Wat], hearth + new Vector3(2.8f, 0, -0.6f)),
            (stage[CastId.Jory], hearth + new Vector3(0.35f, 0, 2.7f)),
            (stage[CastId.Tam], hearth + new Vector3(1.4f, 0, 2.6f))
        ];

        foreach ((Actor who, Vector3 place) in places)
        {
            Vector3 toFire = hearth - place;
            stage.Put(who, place, MathF.Atan2(toFire.X, toFire.Z));
        }
    }

    // Where one stands who is about to sit down on a log.
    private Vector3 Seat(Stage stage, string log)
    {
        Vector3 wood = stage.World.Shell.Mark(log).Origin;
        return wood + (((stage.Dressing.Camp.Hearth - wood) with { Y = 0 }).Normalized() * 0.65f);
    }

    private void Sit(Stage stage, Actor who)
    {
        who.Figure.Position = ((who.GlobalPosition - stage.Dressing.Camp.Hearth) with { Y = 0 }).Normalized() * 0.45f;
        who.Stance = "Sit";
        who.Figure.Arm(false);
    }

    // One long flight without a cut: from behind him out over the valley to the burning city, along its walls, and back to the fire.
    private async Task Tell(Stage stage)
    {
        World world = stage.World;
        Vector3 hearth = stage.Dressing.Camp.Hearth;

        // The menu may have shown him already. Then the picture goes on from there.
        if (!world.Camera.IsFilming)
        {
            stage.Film(new Shot(hearth - (view * 6.6f) + (aside * 0.7f) + new Vector3(0, 2.2f, 0), hearth + (view * 5) - (aside * 0.2f) + new Vector3(0, 0.9f, 0)));
            stage.Overlay.Bars.Settle();
        }

        stage.Open("fall");
        stage.Kit.Sounds.Play(Tune.Fall, 2);

        if (!stage.IsSkipping)
        {
            await stage.Wait(0.8f);
            Fly(stage, new Vector3(-36, 47, 318), new Vector3(8, 34, 0), new Vector3(-26, 45, 272), new Vector3(12, 36, 0), 14, 9);
            await stage.Narrate("This is Valdrenn, where I grew up. For hundreds of years, there wasn't a single war here.");
            await stage.Narrate("People argued about fences and the price of beer. The gates of Highcrown, our capital, stood open day and night.");
            Fly(stage, new Vector3(30, 34, 222), new Vector3(20, 34, 0), new Vector3(62, 32, 206), new Vector3(20, 34, 0), 12, 7);
            await stage.Narrate("Then the Overlords came. Four of them, from far beyond our borders, each with an army of monsters. And the Chain King, who commands them all.");
            Fly(stage, new Vector3(92, 30, 196), new Vector3(18, 35, 6), new Vector3(108, 38, 182), new Vector3(16, 38, 6), 12, 7);
            await stage.Narrate("That was nine years ago. First we lost the border, then the farms, then the towns. Most of the armies we sent out never came back.");
            Fly(stage, new Vector3(20, 58, 262), new Vector3(16, 38, 0), new Vector3(-10, 60, 300), new Vector3(14, 38, 0), 9, 7);
            await stage.Narrate("Now they're at the walls of Highcrown. If the city falls, it's all over.");
        }

        foreach (Comrade comrade in world.Comrades)
        {
            comrade.Visible = true;
        }
    }

    // On to another picture of the capital, in places of its model.
    private void Fly(Stage stage, Vector3 from, Vector3 at, Vector3 to, Vector3 end, float seconds, float blend)
        => stage.Film(new Shot(Capital.Site * from, Capital.Site * at) { To = Capital.Site * to, AtEnd = Capital.Site * end, Seconds = seconds, Fov = 40, Blend = blend });

    private async Task Muster(Stage stage)
    {
        Hero hero = stage.Hero;
        Comrade fenn = stage[CastId.Fenn];
        Comrade wat = stage[CastId.Wat];
        Comrade hob = stage[CastId.Hob];
        Comrade jory = stage[CastId.Jory];
        Comrade tam = stage[CastId.Tam];
        Vector3 hearth = stage.Dressing.Camp.Hearth;
        Vector3 seat = hero.GlobalPosition;
        stage.Open("muster");
        stage.Kit.Sounds.Play(Tune.Camp, 5);

        foreach (Actor who in stage.World.Friends)
        {
            who.Figure.Arm(false);
        }

        // Back from the capital the way it came until he is in the picture again, then around him to his face, since it is he who is telling this.
        Vector3 behind = seat - (view * 4.4f) + (aside * 0.9f) + new Vector3(0, 2.2f, 0);
        Vector3 beyond = hearth + (view * 5) + new Vector3(0, 0.9f, 0);
        stage.Film(new Shot(behind, beyond) { Fov = 42, Blend = 5.5f });
        await stage.Wait(5.6f);
        stage.Film(new Shot(behind, beyond) { Around = seat, To = hearth + (view * 1.0f) + (aside * 1.25f) + new Vector3(0, 1.35f, 0), AtEnd = seat + new Vector3(0, 1.0f, 0), Seconds = 6.5f, Fov = 42 });
        await stage.Wait(1.2f);
        await stage.Narrate($"And me? I'm {stage.HeroName}. Just a soldier. I'm no captain, and I'm definitely no hero. On a good day, I'm decent with a sword.");
        stage.Film(new Shot(hearth - (view * 4.6f) - (aside * 1.5f) + new Vector3(0, 2.0f, 0), hearth + (view * 3) + (aside * 0.3f) + new Vector3(0, 1.1f, 0)) { To = hearth - (view * 3.6f) - (aside * 1.5f) + new Vector3(0, 1.8f, 0), Seconds = 9, Fov = 40 });
        await stage.Narrate("But tonight I'm with Ser Aldous Fenn, the best knight we have left. The king sent him on a secret mission, and it might just win us the war.");

        stage.Look(fenn.GlobalPosition, wat, jory, tam);
        Film(stage, fenn, 0.15f, 2.6f);
        await stage.Say(fenn, "We made it through the pass. I know what it cost us, and I'm proud of every one of you.", Mood.Happy);
        Film(stage, hob, -0.45f, 2.2f, 1.05f);
        await stage.Say(hob, "There were thirty of us when we left Highcrown, ser. Now there's six. I counted twice, in case I got it wrong.", Mood.Sad);
        Film(stage, wat, 0.4f, 2.1f);
        await stage.Say(wat, "We lost eight at the ford and nine on Gallow Bridge. Then seven more in the pass.", Mood.Grim);
        stage.Film(new Shot(hearth + new Vector3(-0.2f, 1.65f, -0.7f), hearth + new Vector3(0.45f, 1.45f, 2.65f)) { To = hearth + new Vector3(-0.1f, 1.65f, -0.5f), Seconds = 9, Fov = 40 });
        await stage.Say(tam, "Piers was still alive when the rocks came down. I could hear him calling for us.", Mood.Sad);
        await stage.Say(jory, "Tam. Don't.", Mood.Sad);
        Film(stage, fenn, -0.2f, 2.3f);
        await stage.Say(fenn, "It's all right, Jory. Let him talk. When we get home, I'll tell the king every one of their names myself.");

        // What he says of one of them is seen with both of them in the picture, so that the name gets a face.
        stage.Look(wat.GlobalPosition, fenn);
        stage.Look(fenn.GlobalPosition, wat);
        Pair(stage, fenn, wat);
        await stage.Say(fenn, "Wat, I saw you carry Jory across that river. You had an arrow in your leg the whole way.", Mood.Happy);
        Film(stage, wat, 0.4f, 2.1f);
        await stage.Say(wat, "It was only a small arrow, ser.");
        stage.Look(hob.GlobalPosition, fenn);
        stage.Look(fenn.GlobalPosition, hob);

        // He is only about to turn, so the picture is not taken from where he looks now.
        Vector3 toHob = (hob.GlobalPosition - fenn.GlobalPosition).Normalized() + (hearth - fenn.GlobalPosition).Normalized();
        Film(stage, fenn, MathF.Atan2(toHob.X, toHob.Z) - fenn.Yaw, 2.2f);
        await stage.Say(fenn, "And Hob. Every day you've told me we're all going to die, and every day you've kept walking. That takes courage.", Mood.Happy);
        Film(stage, hob, -0.45f, 2.2f, 1.05f);
        await stage.Say(hob, "I did think about running away, ser. I just didn't want to do it alone.");

        stage.Look(seat, fenn);
        stage.Film(new Shot(new Vector3(-4, 2.2f, 27), new Vector3(0, 3.6f, 0)) { To = new Vector3(-1.5f, 1.8f, 19), AtEnd = new Vector3(0, 4.4f, 0), Seconds = 10, Fov = 50 });
        await stage.Say(fenn, "Now, here's why we came. That up there is the Founder's Vault. It's a temple, as old as the city, and nobody has been inside for hundreds of years.");
        Film(stage, fenn, 0.1f, 2.4f);
        await stage.Say(fenn, "There's a relic at the bottom of it, something very powerful. We're going to find it and bring it back to the king.");
        Film(stage, hero, 0.35f, 2.2f, 1.05f);
        await stage.Say(hero, "What does it do, ser?");
        Film(stage, fenn, -0.15f, 2.2f);
        await stage.Say(fenn, "Honestly? I don't know. The king's books say it can win a war, and right now that's good enough for me.");
        await stage.Say(fenn, "All right, on your feet. They're still hunting us, and I want to be inside before they catch up.");

        await stage.Darken(0.4f);

        foreach (Actor who in new Actor[] { hero, hob })
        {
            who.Figure.Position = Vector3.Zero;
            who.Stance = null;
        }

        foreach (Actor who in stage.World.Friends)
        {
            who.Figure.Arm(true);
        }

        stage.Lighten(0.6f);
        stage.Close(0, Compass.North);
    }

    // A picture of two who talk, from the side on which the fire is.
    private void Pair(Stage stage, Actor one, Actor other)
    {
        Vector3 middle = (one.GlobalPosition + other.GlobalPosition) * 0.5f;
        Vector3 between = (other.GlobalPosition - one.GlobalPosition) with { Y = 0 };
        Vector3 side = new Vector3(-between.Z, 0, between.X).Normalized();

        if (side.Dot(stage.Dressing.Camp.Hearth - middle) < 0)
        {
            side = -side;
        }

        Vector3 at = middle + new Vector3(0, 1.2f, 0);
        Vector3 from = at + (side * MathF.Max(3.4f, between.Length() * 1.1f)) + new Vector3(0, 0.45f, 0);
        stage.Film(new Shot(from, at) { To = from - (side * 0.2f), Seconds = 8, Fov = 42 });
    }

    // A picture of somebody from the front, a little from the side.
    private void Film(Stage stage, Actor who, float turn, float far, float height = 1.5f)
    {
        Vector3 way = new(MathF.Sin(who.Yaw + turn), 0, MathF.Cos(who.Yaw + turn));
        Vector3 at = who.GlobalPosition + new Vector3(0, height, 0);
        Vector3 from = at + (way * far) + new Vector3(0, 0.12f, 0);
        stage.Film(new Shot(from, at) { To = from - (way * 0.14f), Seconds = 7, Fov = 38 });
    }
}
