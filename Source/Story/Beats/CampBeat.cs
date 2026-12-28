namespace Markwardt.KingdomAction;

/// <summary>The campfire: five swords in the ground, and a man who sits down between them. The end for now.</summary>
internal sealed class CampBeat : IBeat
{
    private readonly CastId[] squad = [CastId.Jory, CastId.Hob, CastId.Fenn, CastId.Wat, CastId.Tam];

    /// <inheritdoc />
    public StoryPoint Point => StoryPoint.Camp;

    /// <inheritdoc />
    public Setting Setting => new(new Vector3(-18, -8, 65.4f), Compass.North, VaultState.After);

    /// <inheritdoc />
    public void Prepare(Stage stage)
        => stage.Kit.Sounds.Play(Tune.Camp, 3);

    /// <inheritdoc />
    public async Task Play(Stage stage)
    {
        Camp camp = stage.Dressing.Camp;
        await Plant(stage, camp);
        stage.Title(Point);

        while (true)
        {
            await stage.Offer(camp.Hearth + new Vector3(0, 0.9f, 0), 4.4f, "Rest by the fire");
            await Rest(stage, camp);
            await stage.World.Clock.Wait(0.4f);
        }
    }

    private async Task Plant(Stage stage, Camp camp)
    {
        Hero hero = stage.Hero;
        World world = stage.World;
        stage.Open("five swords");
        stage.Put(hero, camp.Hearth + new Vector3(0, 0, 3.2f), Compass.North);
        await stage.Wait(0.3f);
        stage.Film(new Shot(camp.Hearth + new Vector3(2.7f, 1.5f, 6.6f), camp.Hearth + new Vector3(-0.5f, 1.05f, 0)) { To = camp.Hearth + new Vector3(2.3f, 1.4f, 5.9f), Seconds = 7, Fov = 44 });
        await stage.Say(hero, "The road goes on from here. You have all walked far enough.", Mood.Sad);
        Vector3 point = hero.Figure.Motion.JointAt("Plant", hero.Figure.Motion.LengthOf("Plant") - 0.05f, "WeaponR") * new Vector3(0, hero.Figure.WeaponLength, 0);
        float reach = new Vector2(point.X, point.Z).Length();
        (CastId Who, string Words)[] words =
        [
            (CastId.Hob, "Hob. Finish your sentence. There is time now."),
            (CastId.Wat, "Wat. I will tell you how it ends."),
            (CastId.Jory, "Jory."),
            (CastId.Tam, "And Tam. Side by side."),
            (CastId.Fenn, "Ser Aldous Fenn. The champion they were waiting for.")
        ];

        foreach ((CastId who, string said) in words)
        {
            int index = Array.IndexOf(squad, who);
            Transform3D grave = camp.Grave(index);
            Vector3 stand = grave.Origin + ((camp.Hearth - grave.Origin) with { Y = 0 }).Normalized() * reach;
            Vector3 way = grave.Origin - stand;
            stage.Put(hero, stand, MathF.Atan2(way.X, way.Z));
            Vector3 aside = new Vector3(way.Z, 0, -way.X).Normalized() * (index < 2 ? 1 : -1);
            stage.Film(new Shot(stand + (way.Normalized() * (who == CastId.Fenn ? -0.3f : 1.3f)) + (aside * 3.9f) + new Vector3(0, 1.2f, 0), stand + (way * 0.5f) + new Vector3(0, 1.2f, 0)) { AtEnd = stand + (way * 0.5f) + new Vector3(0, 0.92f, 0), Seconds = 3, Fov = 42 });
            Task planting = stage.Perform(hero, "Plant", true, 1, 0.1f);
            await stage.Wait(0.64f);

            if (!stage.IsSkipping)
            {
                stage.Kit.Sounds.Play(Noise.SwordPlant, grave.Origin);
                world.Effects.Play(Burst.Chips, grave.Origin + new Vector3(0, 0.2f, 0), Vector3.Up, null, 0.5f);
            }

            await stage.Say(hero, said, Mood.Sad);
            await planting;
            hero.Figure.Motion.Rest(0);

            // Until here it was the one in his hands.
            world.Add(new PlantedSword(world, who, grave, false), VaultArea.Outside);
        }

        stage.Put(hero, camp.Hearth + new Vector3(0, 0, 1.5f), Compass.North);
        stage.Film(new Shot(camp.Hearth + new Vector3(-3, 0.6f, 2.6f), camp.Hearth + new Vector3(0, 0.7f, 0)) { To = camp.Hearth + new Vector3(-2.6f, 0.7f, 2.9f), Seconds = 6, Fov = 44 });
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
        stage.Close(1.2f, Compass.North);
    }

    private async Task Rest(Stage stage, Camp camp)
    {
        Hero hero = stage.Hero;
        World world = stage.World;
        stage.Open($"rest {world.Clock.Now}");
        await stage.Darken(0.5f);
        Transform3D log = world.Shell.Mark("Log_1");
        Vector3 toFire = ((camp.Hearth - log.Origin) with { Y = 0 }).Normalized();
        stage.Put(hero, log.Origin + (toFire * 0.7f), MathF.Atan2(toFire.X, toFire.Z));
        hero.Stance = "Rest";
        hero.Figure.Arm(false);

        // He would never get so near to the log on his feet.
        hero.Figure.Position = toFire * -0.4f;
        hero.Mend(100);
        stage.Film(new Shot(camp.Hearth + new Vector3(-3.6f, 1.2f, 3.4f), camp.Hearth + new Vector3(0.5f, 0.6f, -0.6f)) { To = camp.Hearth + new Vector3(-5.4f, 2.6f, 5.6f), AtEnd = camp.Hearth + new Vector3(0, 1.1f, -2), Seconds = 16, Fov = 46 });
        stage.Lighten(1.2f);
        await stage.Wait(2);
        await stage.Think("Six went in.", Mood.Sad);
        await stage.Wait(0.8f);
        await stage.Say(hero, "One came out. But not the one who went in.", Mood.Calm);
        await stage.Wait(1.4f);
        await stage.End();
        hero.Figure.Position = Vector3.Zero;
        hero.Figure.Arm(true);
        hero.Stance = null;
        stage.Put(hero, camp.Hearth + new Vector3(0.4f, 0, 3), Compass.North);
        stage.Close(1, Compass.North);
    }
}
