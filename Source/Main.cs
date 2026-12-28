namespace Markwardt.KingdomAction;

/// <summary>The root of the game.</summary>
internal sealed partial class Main : Node
{
    private SoundStage? sounds;

    /// <summary>What the player has set.</summary>
    [Inject]
    public required ISettingsStore Settings { get; init; }

    /// <summary>Draws the picture as the player has set it.</summary>
    [Inject]
    public required IGraphics Graphics { get; init; }

    /// <summary>The input actions.</summary>
    [Inject]
    public required IInputBindings Keys { get; init; }

    /// <summary>The player's campaigns.</summary>
    [Inject]
    public required ICampaignStore Campaigns { get; init; }

    /// <summary>Everybody in the game.</summary>
    [Inject]
    public required ICastBook Cast { get; init; }

    /// <summary>The colors a hero can have.</summary>
    [Inject]
    public required IPalette Palette { get; init; }

    /// <summary>What each difficulty means.</summary>
    [Inject]
    public required IDifficultyBook Levels { get; init; }

    /// <summary>What the parts of the story are called.</summary>
    [Inject]
    public required IPlaceNames Places { get; init; }

    /// <summary>The fonts and colors.</summary>
    [Inject]
    public required IUiKit Ui { get; init; }

    /// <summary>Makes the bodies.</summary>
    [Inject]
    public required IFigureStore Figures { get; init; }

    /// <summary>The models of places.</summary>
    [Inject]
    public required ISceneryStore Scenery { get; init; }

    /// <summary>The screens, once the game has begun.</summary>
    public Screens? Screens { get; private set; }

    /// <inheritdoc />
    public override void _Ready()
    {
        // Launching the tests begins with this scene as well, but without the services it needs.
        if (Keys is null)
        {
            SetProcessInput(false);
            return;
        }

        LaunchOptions options = new(OS.GetCmdlineUserArgs());
        Keys.Install();
        Keys.Overrides = Settings.Bindings;
        Graphics.ApplyWindow();
        Graphics.Apply(GetViewport());
        GetTree().AutoAcceptQuit = false;
        sounds = new SoundStage(Settings);
        AddChild(sounds);
        Screens = new Screens(new GameKit(Settings, Graphics, Keys, Campaigns, Cast, Palette, Levels, Places, Ui, Figures, Scenery, sounds));
        AddChild(Screens);
#if DEBUG
        if (options.Auto is { } script)
        {
            AddChild(new AutoPilot(Screens, options, script));
            return;
        }
#endif
        if (options.Point is { } point)
        {
            Screens.Play(null, new Campaign { Name = "Alden", Look = new HeroLook(), Point = point });
            return;
        }

        Screens.ShowTitle();
    }

    /// <inheritdoc />
    public override void _Input(InputEvent @event)
        => Keys.Notice(@event);

    /// <inheritdoc />
    public override void _Notification(int what)
    {
        if (what == NotificationWMCloseRequest)
        {
            Screens?.Leave();
        }
    }
}
