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
        (CastId Who, string Text)[] calls =
        [
            (CastId.Fenn, $"{name}! Keep up!"),
            (CastId.Wat, "Pick your feet up. Nobody is carrying you."),
            (CastId.Hob, $"Hurry, {name}! I do not like being the last one!"),
            (CastId.Fenn, "We go in together or not at all. Come along.")
        ];
        (float Z, (CastId Who, string Text)[] Lines)[] talk =
        [
            (46, [(CastId.Hob, "Is this steep for anybody else?"), (CastId.Wat, "It is a mountain, Hob.")]),
            (27, [(CastId.Jory, "Tam says he is not nervous."), (CastId.Tam, "I said nothing."), (CastId.Jory, "You said it very quietly.")])
        ];
        int called = 0;
        int talked = 0;
        double callAt = 0;

        await stage.World.Clock.Until(() =>
        {
            march.Advance();

            if (march.IsWaiting && stage.World.Clock.Now >= callAt)
            {
                (CastId who, string text) = calls[called++ % calls.Length];
                stage.Call(stage[who], text);
                callAt = stage.World.Clock.Now + 7;
            }
            else if (!march.IsWaiting && talked < talk.Length && stage[CastId.Fenn].GlobalPosition.Z < talk[talked].Z)
            {
                stage.Chat([.. talk[talked++].Lines.Select(line => ((Actor)stage[line.Who], line.Text))]);
            }

            return march.IsOver && stage.Hero.IsAlive && stage.Hero.GlobalPosition is { Z: < 16, Y: > -0.5f };
        });
    }
}
