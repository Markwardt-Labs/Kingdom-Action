namespace Markwardt.MaximumMight;

/// <summary>Up the shaft through which the masons hoisted their stones, from stage to stage.</summary>
internal sealed class ShaftBeat : IBeat
{
    /// <inheritdoc />
    public StoryPoint Point => StoryPoint.Shaft;

    /// <inheritdoc />
    public Setting Setting => new(new Vector3(74, -35, -311.6f), Compass.South, VaultState.After);

    /// <inheritdoc />
    public void Prepare(Stage stage)
    {
        stage.Kit.Sounds.Play(Tune.Escape);
        new RebornBeat().Abandon(stage);
        stage.Dressing.Life.IsQuaking = true;
    }

    /// <inheritdoc />
    public async Task Play(Stage stage)
    {
        Hero hero = stage.Hero;
        IInputBindings keys = stage.Kit.Keys;
        stage.Title(Point);
        await stage.Reach(place => place.Z > -308);
        stage.Muse("It goes straight up. Of course it does.");
        await stage.Teach("Jump. Hold it to jump higher", () => hero.GlobalPosition.Y > -33.6f, float.PositiveInfinity, keys.Jump);
        _ = stage.Teach("Jump at a ledge to grab it, then push toward it to climb", () => hero.State == HeroState.Climb || hero.GlobalPosition.Y > -24.8f, float.PositiveInfinity, keys.Jump, keys.MoveForward);
        await stage.Reach(place => place.Y > -24.8f);
        stage.Dressing.Life.Quake(1.3f);
        stage.Muse("Please don't collapse until I'm out of here!");
        await stage.Reach(place => place.Y > -11.6f);
        stage.Dressing.Life.Quake(1.1f);
        await stage.Reach(place => place.Y > -11.6f && place.Z > -284);
    }
}
