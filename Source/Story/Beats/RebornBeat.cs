namespace Markwardt.KingdomAction;

/// <summary>Reborn: the first fight in the new body, one or two at a time, and then all of them.</summary>
internal sealed class RebornBeat : IBeat
{
    /// <inheritdoc />
    public StoryPoint Point => StoryPoint.Reborn;

    /// <inheritdoc />
    public Setting Setting => new(new Vector3(34, -35, -288), Compass.South, VaultState.After);

    /// <inheritdoc />
    public void Prepare(Stage stage)
        => stage.Kit.Sounds.Play(Tune.Champion);

    /// <inheritdoc />
    public async Task Play(Stage stage)
    {
        Hero hero = stage.Hero;
        IInputBindings keys = stage.Kit.Keys;
        stage.Bar(new Vector3(34, -36, -269), new Vector3(7, 5, 0.6f), "Not yet. I have waited all day for this.");
        Foe[] brave = await Meet(stage);
        int blows = 0;
        int heavies = 0;
        hero.Struck += Count;
        stage.Rouse(brave);
        stage.Hint("Attack, and keep attacking", keys.Light);
        await stage.Beat(brave);
        await stage.World.Clock.Wait(0.5f);
        stage.Muse("Oh, I could get used to this.");
        Foe[] two = From(stage, 0, 3);
        stage.Rouse(two);
        heavies = 0;
        stage.Hint("Heavy attack", keys.Heavy);
        await stage.World.Clock.Until(() => heavies > 0 || two.All(foe => !foe.IsAlive));
        await stage.World.Clock.Wait(0.6f);
        stage.Hint("End a combo with a heavy attack", keys.Light, keys.Light, keys.Heavy);
        await stage.Beat(two);
        Foe[] rest = [.. From(stage, 1, 2), .. From(stage, 0, 3)];
        stage.Rouse(rest);
        _ = stage.Teach("Dodge", () => hero.State == HeroState.Dodge, 14, keys.Dodge);
        await stage.Beat(rest);
        hero.Struck -= Count;
        await stage.World.Clock.Wait(0.6f);
        await Wake(stage);
        await stage.Reach(place => place.Z > -262.4f);

        void Count(Blow blow)
        {
            blows++;
            heavies += blow.IsHeavy ? 1 : 0;
        }
    }

    private async Task<Foe[]> Meet(Stage stage)
    {
        Hero hero = stage.Hero;
        stage.Open("his turn");
        stage.Put(hero, new Vector3(34, -35, -288), Compass.South);
        Foe[] foes = stage.Bring((CastId.Rusher, new Vector3(34.4f, -36, -275.6f), Compass.North));
        stage.Send(foes[0], new Vector3(34.2f, -36, -280.2f), 4.4f, Compass.North);
        stage.Film(new Shot(new Vector3(32.6f, -32.9f, -290), new Vector3(34.2f, -34.6f, -281)) { Seconds = 4, Fov = 42 });
        await stage.Until(() => foes[0].Errand is null);
        await stage.Wait(0.5f);
        foes[0].Figure.Face.Mood = Mood.Afraid;
        stage.Film(new Shot(new Vector3(33.7f, -34.7f, -278.5f), new Vector3(34, -33.7f, -288)) { Seconds = 6, Fov = 34 });
        await stage.Wait(0.9f);
        await stage.Say(hero, "You came a long way down for this.", Mood.Happy);
        stage.Close(0.8f, Compass.South);
        return foes;
    }

    private Foe[] From(Stage stage, params int[] which)
        => stage.Bring([.. which.Select(index =>
        {
            PassageGrate grate = stage.Dressing.Grates[index];
            return (CastId.Rusher, grate.GlobalPosition - (grate.Inward * 2.5f), MathF.Atan2(grate.Inward.X, grate.Inward.Z));
        })]);

    // The old traps wake, and the mountain wants its hall back.
    private async Task Wake(Stage stage)
    {
        Hero hero = stage.Hero;
        stage.Open("the vault wakes");
        stage.Put(hero, new Vector3(34, -36, -276.5f), Compass.South);
        stage.Kit.Sounds.Play(Tune.Escape, 2);
        stage.Dressing.Life.Quake(1.4f);
        stage.Look(new Vector3(34, -20, -270), hero);
        stage.Film(new Shot(hero.GlobalPosition + new Vector3(0.6f, 0.5f, 3.4f), hero.GlobalPosition + new Vector3(0, 2.2f, -2)) { AtEnd = hero.GlobalPosition + new Vector3(0, 4, -3), Seconds = 3.4f, Fov = 52 });
        await stage.Wait(2);
        stage.Dressing.Life.Quake(1);
        stage.Film(new Shot(hero.GlobalPosition + new Vector3(1.1f, 1.75f, 2.1f), hero.GlobalPosition + new Vector3(0, 1.7f, 0)) { Seconds = 8, Fov = 40 });
        await stage.Say(hero, "The mountain wants its hall back. Fine.", Mood.Calm);
        await stage.Say(hero, "Five of us are still down here. I am not leaving without their swords.", Mood.Grim);
        stage.Dressing.Life.IsQuaking = true;
        stage.Unbar();
        stage.Close(1, Compass.South);
        _ = stage.Teach("Hold while running to sprint", () => hero.Drive.Length() > 8, 9, stage.Kit.Keys.Dodge);
    }
}
