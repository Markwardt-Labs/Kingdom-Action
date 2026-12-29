namespace Markwardt.MaximumMight;

/// <summary>The fall: the capital in peace and under siege, and the squad around its last fire before the temple.</summary>
internal sealed class FallBeat : IBeat
{
    /// <inheritdoc />
    public StoryPoint Point => StoryPoint.Fall;

    /// <inheritdoc />
    public Setting Setting => new(new Vector3(-16.4f, -8, 63.1f), Compass.North, VaultState.Before) { Squad = [CastId.Fenn, CastId.Wat, CastId.Hob, CastId.Jory, CastId.Tam] };

    /// <inheritdoc />
    public void Prepare(Stage stage)
        => Gather(stage);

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
            (stage.Hero, Seat(stage, "Log_1")),
            (stage[CastId.Hob], Seat(stage, "Log_2")),
            (stage[CastId.Fenn], hearth + new Vector3(0.4f, 0, -2.4f)),
            (stage[CastId.Wat], hearth + new Vector3(2.8f, 0, -0.6f)),
            (stage[CastId.Jory], hearth + new Vector3(-2.1f, 0, -1.8f)),
            (stage[CastId.Tam], hearth + new Vector3(-3, 0, -0.8f))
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

    // The city itself, seen from the hills across the river: first in peace, then, from the very place the eye has come to, under siege.
    private async Task Tell(Stage stage)
    {
        World world = stage.World;
        stage.Open("fall");
        stage.Overlay.Bars.Settle();
        stage.Kit.Sounds.Play(Tune.Dawn, 0.5f);

        if (!stage.IsSkipping)
        {
            Capital capital = world.Add(new Capital(stage.Kit.Scenery));
            world.Elsewhere = world.Airs.Peace;
            world.Refresh();
            View(stage, new Vector3(-80, 78, 470), new Vector3(6, 44, 0), new Vector3(-34, 50, 325), new Vector3(12, 40, 0), 22);
            await stage.Narrate("This is Valdrenn. Home. For as long as anybody's grandmother can remember, and her grandmother before her, there has been peace here.");
            await stage.Narrate("Farmers quarreled over fences. The king opened the harvest fair. The gates of Highcrown stood open, day and night, for hundreds of years.");

            stage.Kit.Sounds.Play(Tune.Fall, 0.2f);
            capital.IsBesieged = true;
            world.Elsewhere = world.Airs.Siege;
            world.Refresh();
            View(stage, new Vector3(-34, 50, 325), new Vector3(12, 40, 0), new Vector3(-22, 54, 345), new Vector3(12, 42, 0), 11);
            await stage.Narrate("Then the four Overlords came out of the lands beyond our borders, each with an army of monsters behind, and a Chain King to lead them all.");
            View(stage, new Vector3(262, 40, 196), new Vector3(20, 36, 10), new Vector3(226, 38, 226), new Vector3(20, 38, 10), 11);
            await stage.Narrate("That was nine years ago. The frontier went first, then the farms, then the towns. Every army we sent out came back smaller, if it came back.");
            View(stage, new Vector3(-86, 40, 270), new Vector3(20, 40, 0), new Vector3(-120, 84, 430), new Vector3(14, 44, 0), 12);
            await stage.Narrate("Now they are at the walls of Highcrown. When the city goes, there will not be much of a kingdom left to save.");
            await stage.Darken(1.2f);
            world.Remove(capital);
            world.Elsewhere = null;
            world.Refresh();
        }
    }

    private void View(Stage stage, Vector3 from, Vector3 at, Vector3 to, Vector3 end, float seconds)
        => stage.Film(new Shot(Capital.Site + from, Capital.Site + at) { To = Capital.Site + to, AtEnd = Capital.Site + end, Seconds = seconds, Fov = 36 });

    private async Task Muster(Stage stage)
    {
        Hero hero = stage.Hero;
        Comrade fenn = stage[CastId.Fenn];
        Comrade wat = stage[CastId.Wat];
        Comrade hob = stage[CastId.Hob];
        Comrade jory = stage[CastId.Jory];
        Comrade tam = stage[CastId.Tam];
        Vector3 hearth = stage.Dressing.Camp.Hearth;
        stage.Open("muster");
        stage.Overlay.Bars.Settle();
        stage.Kit.Sounds.Play(Tune.Camp, 2.5f);
        Actor[] seated = [hero, hob];

        foreach (Actor who in seated)
        {
            Vector3 back = ((who.GlobalPosition - hearth) with { Y = 0 }).Normalized();
            who.Figure.Position = back * 0.45f;
            who.Stance = "Sit";
        }

        foreach (Actor who in stage.World.Friends)
        {
            who.Figure.Arm(false);
        }

        // Him first, since it is he who is telling this.
        Vector3 seat = hero.GlobalPosition;
        stage.Film(new Shot(hearth + new Vector3(0.1f, 1.35f, -1.1f), seat + new Vector3(0, 1.05f, 0)) { To = hearth + new Vector3(0.3f, 1.3f, -0.6f), Seconds = 9, Fov = 36 });
        stage.Lighten(1.6f);
        await stage.Narrate($"And me? I am {stage.HeroName}. A soldier. No captain, no hero. I am decent with a sword, on a good day.");
        stage.Film(new Shot(hearth + new Vector3(0.6f, 2.3f, 6.6f), hearth + new Vector3(0, 0.9f, -1)) { To = hearth + new Vector3(-0.4f, 2, 5.6f), Seconds = 9, Fov = 46 });
        await stage.Narrate("But tonight I march with Ser Aldous Fenn, the greatest hero we have left, on a secret errand that might yet turn the war.");

        stage.Look(fenn.GlobalPosition, wat, jory, tam);
        Film(stage, fenn, 0.15f, 2.6f);
        await stage.Say(fenn, "Look at you. Every one at this fire came through that pass on their own two feet. Well done.", Mood.Happy);
        Film(stage, hob, -0.45f, 2.2f, 1.05f);
        await stage.Say(hob, "Thirty of us rode out of Highcrown, ser. I count six. I counted twice.", Mood.Sad);
        Film(stage, wat, 0.4f, 2.1f);
        await stage.Say(wat, "Eight at the ford. Nine on Gallow Bridge. The rest in the pass, by twos and threes.", Mood.Grim);
        Film(stage, tam, -0.35f, 2.1f);
        await stage.Say(tam, "Young Piers was still calling when the rocks came down.", Mood.Sad);
        await stage.Say(jory, "Do not, Tam.", Mood.Sad);
        Film(stage, fenn, -0.2f, 2.3f);
        await stage.Say(fenn, "No. Let him. I will say every one of their names to the king myself. Tonight I need the six of us.");

        // What he says of one of them is seen with both of them in the picture, so that the name gets a face.
        stage.Look(wat.GlobalPosition, fenn);
        stage.Look(fenn.GlobalPosition, wat);
        Pair(stage, fenn, wat);
        await stage.Say(fenn, "Wat. You carried Jory across that ford with an arrow in your leg. Do not think I missed it.", Mood.Happy);
        Film(stage, wat, 0.4f, 2.1f);
        await stage.Say(wat, "It was a small arrow, ser.");
        stage.Look(hob.GlobalPosition, fenn);
        stage.Look(fenn.GlobalPosition, hob);
        Pair(stage, fenn, hob);
        await stage.Say(fenn, "And Hob. You have complained for thirty leagues and not once turned round. That is braver than you think.", Mood.Happy);
        Film(stage, hob, -0.45f, 2.2f, 1.05f);
        await stage.Say(hob, "I did think about it, ser. At length.");

        stage.Look(seat, fenn);
        stage.Film(new Shot(new Vector3(-4, 2.2f, 27), new Vector3(0, 3.6f, 0)) { To = new Vector3(-1.5f, 1.8f, 19), AtEnd = new Vector3(0, 4.4f, 0), Seconds = 10, Fov = 50 });
        await stage.Say(fenn, "Now, up there. That is the Founder's Vault, a temple as old as the city, cut into the mountain and shut ever since. Nobody goes in.");
        Film(stage, fenn, 0.1f, 2.4f);
        await stage.Say(fenn, "Somewhere at the bottom of it lies a relic, a thing of great power. The king wants it in his hands, and we are going to put it there.");
        Film(stage, hero, 0.35f, 2.2f, 1.05f);
        await stage.Say(hero, "What does it do, ser?");
        Film(stage, fenn, -0.15f, 2.2f);
        await stage.Say(fenn, "Wins wars, if the king's books are honest. I did not think it wise to ask him twice.");
        await stage.Say(fenn, "Up you get. I want to be through that door before anything on our trail catches us.");

        await stage.Darken(0.4f);

        foreach (Actor who in seated)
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
