namespace Markwardt.MaximumMight;

/// <summary>The campfire: five stones with five signs on them, as soldiers bury those they could not bring home, and a man who sits down between them. The end for now.</summary>
internal sealed class CampBeat : IBeat
{
    private readonly CastId[] squad = [CastId.Jory, CastId.Tam, CastId.Fenn, CastId.Wat, CastId.Hob];

    /// <inheritdoc />
    public StoryPoint Point => StoryPoint.Camp;

    /// <inheritdoc />
    public Setting Setting => new(new Vector3(-18, -8, 65.4f), Compass.North, VaultState.After);

    /// <inheritdoc />
    public void Prepare(Stage stage)
    {
        stage.Kit.Sounds.Play(Tune.Camp, 3);
        stage.Dressing.Gate.Shut();
    }

    /// <inheritdoc />
    public async Task Play(Stage stage)
    {
        Camp camp = stage.Dressing.Camp;
        await Bury(stage, camp);
        stage.Title(Point);

        while (true)
        {
            await stage.Offer(camp.Hearth + new Vector3(0, 0.9f, 0), 4.4f, "Rest by the fire");
            await Rest(stage, camp);
            await stage.World.Clock.Wait(0.4f);
        }
    }

    // There is nothing of them left to bury, so he does what soldiers do then: a stone for each, and his sign on it.
    private async Task Bury(Stage stage, Camp camp)
    {
        Hero hero = stage.Hero;
        World world = stage.World;
        stage.Open("five stones");
        hero.Figure.Arm(false);
        stage.Put(hero, camp.Hearth + new Vector3(0, 0, 3.2f), Compass.North);
        await stage.Wait(0.3f);
        stage.Film(new Shot(camp.Hearth + new Vector3(2.7f, 1.5f, 6.6f), camp.Hearth + new Vector3(-0.5f, 1.05f, 0)) { To = camp.Hearth + new Vector3(2.3f, 1.4f, 5.9f), Seconds = 7, Fov = 44 });
        await stage.Say(hero, "I can't bury them. The least I can do is give each of them a stone.", Mood.Sad);
        (CastId Who, string Words)[] words =
        [
            (CastId.Hob, "Hob. You never got to tell me about that pie. I'm sorry."),
            (CastId.Wat, "Wat. I'm going to see how this war ends. I promise."),
            (CastId.Jory, "Jory. You went back for your brother. Of course you did."),
            (CastId.Tam, "And Tam. He's right next to you, same as always."),
            (CastId.Fenn, "Ser Aldous. I found the relic, ser. It's in me now. I'll go to the king, just like you wanted.")
        ];

        foreach ((CastId who, string said) in words)
        {
            await Raise(stage, camp, who, said);
        }

        hero.Figure.Arm(true);
        stage.Put(hero, camp.Hearth + new Vector3(0, 0, 1.5f), Compass.North);
        stage.Film(new Shot(camp.Hearth + new Vector3(-3, 0.6f, 2.6f), camp.Hearth + new Vector3(0, 1.15f, 0.3f)) { To = camp.Hearth + new Vector3(-2.7f, 0.7f, 2.85f), AtEnd = camp.Hearth + new Vector3(0, 0.7f, 0), Seconds = 2.4f, Fov = 48 });
        _ = stage.Perform(hero, "Kneel", true, 1, 0.3f);
        await stage.Wait(1.1f);

        if (!stage.IsSkipping)
        {
            stage.Kit.Sounds.Play(Noise.FireLight, camp.Hearth);
        }

        double begin = world.Clock.Now;

        while (!stage.IsSkipping && world.Clock.Now < begin + 1.6f)
        {
            camp.Fire.Strength = (float)(world.Clock.Now - begin) / 1.6f;
            await world.Clock.Wait(0.02f);
        }

        camp.Fire.Strength = 1;
        await stage.Wait(0.6f);
        hero.Figure.Motion.Rest(0.4f);
        hero.Figure.Face.Mood = Mood.Calm;
        stage.Put(hero, camp.Hearth + new Vector3(0.4f, 0, 3), Compass.North);
        stage.Close(0, Compass.North);
    }

    private async Task Raise(Stage stage, Camp camp, CastId who, string words)
    {
        Hero hero = stage.Hero;
        int index = Array.IndexOf(squad, who);
        Transform3D grave = camp.Grave(index);
        Vector3 inward = ((camp.Hearth - grave.Origin) with { Y = 0 }).Normalized();
        Vector3 stand = grave.Origin + (inward * 0.52f);
        float yaw = MathF.Atan2(-inward.X, -inward.Z);
        Vector3 aside = new Vector3(inward.Z, 0, -inward.X) * (index < 2 ? -1 : 1);

        // The second of the movement in which the stone touches the ground.
        float down = 0.95f;

        if (stage.IsSkipping)
        {
            camp.Remember(who, index);
            return;
        }

        // Rock that three men could not have moved, carried like a loaf of bread.
        Node3D? load = stage.Kit.Scenery.Make(stage.Kit.Scenery.PathOf(camp.StoneOf(who)));
        stage.Put(hero, stand + (inward * 1.9f), yaw);
        hero.Stance = "CarryStone";
        hero.Figure.Arm(false);

        if (load is not null)
        {
            // What he carries would push him away.
            load.FindChildren("*", nameof(StaticBody3D), true, false).ToList().ForEach(body => body.Free());
            stage.World.AddChild(load);
        }

        // All but the outer two have other stones beside them, which would stand in the picture.
        (float Back, float Aside) angle = index switch { 0 or 4 => (0, 1), 2 => (2.2f, 0.75f), _ => (1.7f, 0.85f) };
        Vector3 back = inward * angle.Back;
        aside *= angle.Aside;
        stage.Film(new Shot(stand + back + (inward * 0.4f) + (aside * 4) + new Vector3(0, 1.4f, 0), stand + new Vector3(0, 1.2f, 0)) { To = stand + back + (aside * 3.6f) + new Vector3(0, 1.4f, 0), AtEnd = grave.Origin + (inward * 0.25f) + new Vector3(0, 1.22f, 0), Seconds = 5, Fov = 46 });
        stage.Send(hero, stand, 1.5f, yaw);
        Hold();
        await stage.World.Clock.Until(() =>
        {
            Hold();
            return stage.IsSkipping || hero.Errand is null;
        });
        hero.Stance = null;
        hero.Figure.Motion.Perform("SetStone", 0.12f, 1, 0, -1, true);
        await stage.World.Clock.Until(() =>
        {
            Hold();
            return stage.IsSkipping || hero.Figure.Motion.ActTime >= 1.74f;
        });
        load?.QueueFree();
        camp.Remember(who, index);

        if (!stage.IsSkipping)
        {
            stage.World.Pound(grave.Origin, 0.6f);
        }

        await stage.Say(hero, words, Mood.Sad);
        await stage.Wait(0.3f);
        hero.Figure.Motion.Rest(0);

        // Between both hands, and in the end where it is to stand.
        void Hold()
        {
            if (load is null)
            {
                return;
            }

            Vector3 middle = hero.Figure.Joint("LeftHand").Origin.Lerp(hero.Figure.Joint("RightHand").Origin, 0.5f);
            Transform3D held = new(new Basis(Vector3.Up, hero.Yaw + MathF.PI), middle + (hero.Ahead * 0.115f) - new Vector3(0, 0.58f, 0));
            float time = hero.Figure.Motion.Act == "SetStone" ? hero.Figure.Motion.ActTime : 0;

            // It stands loosely first, and then he leans on it.
            Transform3D stood = grave with { Origin = grave.Origin + new Vector3(0, 0.1f * (1 - Mathf.SmoothStep(1.55f, 1.74f, time)), 0) };
            load.GlobalTransform = held.InterpolateWith(stood, Mathf.SmoothStep(down * 0.5f, down, time));
        }
    }

    private async Task Rest(Stage stage, Camp camp)
    {
        Hero hero = stage.Hero;
        World world = stage.World;
        stage.Open($"rest {world.Clock.Now}");
        await stage.Darken(0.5f);
        Vector3 front = camp.Front("Log_1");
        stage.Put(hero, world.Shell.Mark("Log_1").Origin + (front * 0.7f), MathF.Atan2(front.X, front.Z));
        hero.Stance = "Rest";
        hero.Figure.Arm(false);

        // He would never get so near to the log on his feet.
        hero.Figure.Position = front * -0.4f;
        hero.Mend(100);
        stage.Film(new Shot(camp.Hearth + new Vector3(-3.6f, 1.2f, 3.4f), camp.Hearth + new Vector3(0.5f, 0.6f, -0.6f)) { To = camp.Hearth + new Vector3(-5.4f, 2.6f, 5.6f), AtEnd = camp.Hearth + new Vector3(0, 1.1f, -2), Seconds = 16, Fov = 46 });
        stage.Lighten(1.2f);
        await stage.Wait(2);
        await stage.Think("Six of us went in there.", Mood.Sad);
        await stage.Wait(0.8f);
        await stage.Say(hero, "I'm the only one who came out. And I'm not even sure I'm still me.", Mood.Calm);
        await stage.Wait(1.4f);

        // What is written about the end stands on the right, so he moves over to the left.
        stage.Film(new Shot(camp.Hearth + new Vector3(-5.4f, 2.6f, 5.6f), camp.Hearth + new Vector3(3.1f, -0.1f, 1.8f)) { Fov = 46, Blend = 2.6f });
        await stage.Wait(1.6f);
        await stage.End();
        hero.Figure.Position = Vector3.Zero;
        hero.Figure.Arm(true);
        hero.Stance = null;
        stage.Put(hero, camp.Hearth + new Vector3(0.4f, 0, 3), Compass.North);
        stage.Close(1, Compass.North);
    }
}
