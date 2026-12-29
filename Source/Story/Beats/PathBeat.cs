namespace Markwardt.MaximumMight;

/// <summary>The path: up from the camp to the great doors behind Ser Aldous, who waits for whoever dawdles.</summary>
internal sealed class PathBeat : IBeat
{
    private readonly Vector3[] way =
    [
        new(-17, -8, 59.4f), new(-13, -8, 58), new(-8.4f, -8, 56), new(-3.6f, -6.6f, 52.8f), new(0.8f, -5.3f, 48.5f), new(4.4f, -4.2f, 43.5f),
        new(4.6f, -3.1f, 38), new(2.2f, -2.2f, 33), new(0, -1.6f, 28.4f), new(0, 0, 23)
    ];

    /// <inheritdoc />
    public StoryPoint Point => StoryPoint.Path;

    /// <inheritdoc />
    public Setting Setting => new FallBeat().Setting;

    /// <inheritdoc />
    public void Prepare(Stage stage)
    {
        stage.Kit.Sounds.Play(Tune.Camp, 2.5f);

        // Whoever comes here from the scene before is at the fire already.
        if (stage[CastId.Fenn].GlobalPosition.DistanceTo(stage.Dressing.Camp.Hearth) > 3.5f)
        {
            new FallBeat().Gather(stage);
        }

        stage.Dressing.Camp.Fire.Strength = 1;
    }

    /// <inheritdoc />
    public async Task Play(Stage stage)
    {
        string name = stage.HeroName;
        stage.Title(Point);
        March march = new(stage.World, way,
        [
            (stage[CastId.Fenn], 0, new Vector3(0.4f, 0, 6.2f)),
            (stage[CastId.Wat], -0.8f, new Vector3(-2, 0, 7.9f)),
            (stage[CastId.Jory], 0.8f, new Vector3(-3.7f, 0, 10.4f)),
            (stage[CastId.Tam], -0.8f, new Vector3(-2.6f, 0, 11.4f)),
            (stage[CastId.Hob], 0.6f, new Vector3(3.9f, 0, 10.2f))
        ]);
        Vector3 start = stage.Hero.GlobalPosition;
        _ = stage.Teach("Move", () => stage.Hero.GlobalPosition.DistanceTo(start) > 3, 14, stage.Kit.Keys.MoveForward, stage.Kit.Keys.MoveLeft, stage.Kit.Keys.MoveBack, stage.Kit.Keys.MoveRight);
        Task led = stage.Lead(march, place => march.IsOver && place is { Z: < 16, Y: > -0.5f },
            (CastId.Fenn, $"{name}! Keep up!"),
            (CastId.Wat, "Come on, move! Nobody's going to carry you!"),
            (CastId.Hob, $"Hurry up, {name}! I don't want to be at the back!"),
            (CastId.Fenn, "We're not going in without you. Come on!"));
        await stage.World.Clock.Until(() => !march.IsWaiting && stage.Hero.GlobalPosition.DistanceTo(start) > 3);
        stage.Chat((stage[CastId.Jory], "What's in the keg, Wat?"), (stage[CastId.Wat], "It's for emergencies."), (stage[CastId.Jory], "So it's wine. Can I have some?"), (stage[CastId.Wat], "No."), (stage[CastId.Jory], "Just a sip?"), (stage[CastId.Wat], "No, Jory."));
        await led;

        // What is in that keg matters later, so whoever ran ahead still hears of it.
        await stage.Listen();
    }
}
