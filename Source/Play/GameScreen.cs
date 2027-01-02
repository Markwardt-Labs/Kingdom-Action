namespace Markwardt.MaximumMight;

/// <summary>The game while it is played: tries at the story, one after the other, with everything around them.</summary>
internal sealed partial class GameScreen : Node
{
    /// <summary>Begins to play.</summary>
    /// <param name="kit">Everything the screens share.</param>
    /// <param name="veil">The black sheet.</param>
    /// <param name="slot">The place the campaign is kept in, or null to keep nothing.</param>
    /// <param name="campaign">The campaign.</param>
    /// <param name="pilot">Whoever decides what the hero does, or null for the player.</param>
    /// <param name="isWaiting">Whether the world only gets ready and waits for <see cref="Start"/>, while a menu lies over it.</param>
    public GameScreen(GameKit kit, Veil veil, int? slot, Campaign campaign, IPilot? pilot = null, bool isWaiting = false)
    {
        Name = "Game";
        this.kit = kit;
        this.veil = veil;
        this.slot = slot;
        this.isWaiting = isWaiting;
        Campaign = campaign;
        player = new PlayerPilot(kit.Keys, kit.Settings);
        this.pilot = pilot ?? player;
        AddChild(menus);
        Begin();
    }

    private readonly GameKit kit;
    private readonly Veil veil;
    private int? slot;
    private readonly PlayerPilot player;
    private readonly IPilot pilot;
    private readonly HashSet<string> seen = [];
    private readonly CanvasLayer menus = new() { Layer = 20 };
    private Control? menu;
    private double deadFor = -1;
    private bool isWaiting;
    private bool isAway;
    private bool isRetrying;

    /// <summary>The player wants to go back to the main menu.</summary>
    public event Action? Left;

    /// <summary>The campaign as it is now.</summary>
    public Campaign Campaign { get; private set; }

    /// <summary>The try that is being played.</summary>
    public Session Session { get; private set; } = null!;

    /// <summary>The menu that is open over the game, or null.</summary>
    public Control? Menu => menu;

    /// <summary>Lets the story begin that has been waiting. Nothing of the world is built anew.</summary>
    /// <param name="slot">The place the campaign is kept in.</param>
    /// <param name="campaign">The campaign.</param>
    public void Start(int slot, Campaign campaign)
    {
        this.slot = slot;
        Campaign = campaign;
        isWaiting = false;
        player.Clear();
        Input.MouseMode = Input.MouseModeEnum.Captured;
        Session.Begin(campaign);
    }

    /// <summary>Stops the game and shows what can be done then.</summary>
    public void Pause()
    {
        if (menu is null && !isWaiting && !veil.IsClosing && deadFor < 0)
        {
            isAway = false;
            kit.Sounds.Play(Noise.UiOpen);
            kit.Sounds.IsStill = true;
            GetTree().Paused = true;
            Session.World.IsStill = true;
            Show(new PausePanel(kit, Campaign, slot is not null, Resume, Restart, level => Campaign = Campaign with { Difficulty = level }, Skip, Leave));
        }
    }

    /// <summary>Goes on after a pause.</summary>
    public void Resume()
    {
        isAway = false;
        Hide();
        GetTree().Paused = false;
        kit.Sounds.IsStill = false;
        Session.World.IsStill = false;
        Session.World.Rules = kit.Levels[Campaign.Difficulty];
        player.Clear();
        kit.Sounds.Play(Noise.UiClose);
    }

    /// <summary>Begins again at the last safe point.</summary>
    public void Restart()
        => Retry(() => { });

    /// <summary>Goes straight to a part of the story, as a developer does. Nothing is saved from then on, so that the campaign stays as it was.</summary>
    /// <param name="point">The safe point the part begins with.</param>
    public void Skip(StoryPoint point)
        => Retry(() =>
        {
            Keep();
            slot = null;
            seen.Clear(); // Whoever goes to a part wants to see its scenes, also those seen before.
            kit.Sounds.Play(null, 0.5f); // Not every part begins with music of its own.
            Campaign = Campaign with { Point = point };
        });

    private void Retry(Action first)
    {
        // Whoever presses twice still gets one new world.
        if (isRetrying && veil.IsClosing)
        {
            return;
        }

        isRetrying = true;
        veil.Close(() =>
        {
            isRetrying = false;

            // Whoever had already chosen to leave is on the title screen by now.
            if (!IsInsideTree())
            {
                return;
            }

            first();
            Hide();
            GetTree().Paused = false;
            kit.Sounds.IsStill = false;
            Session.Close();
            RemoveChild(Session);
            Session.QueueFree();
            deadFor = -1;
            player.Clear();
            Begin();
            veil.Open(0.6f);
        }, 0.35f);
    }

    /// <summary>Writes the campaign down as it is now, which goes on from the last safe point.</summary>
    public void Keep()
    {
        if (slot is { } place)
        {
            kit.Campaigns.Write(place, Campaign with { Saved = DateTimeOffset.Now });
        }
    }

    /// <inheritdoc />
    public override void _EnterTree()
    {
        Input.JoyConnectionChanged += Plug;

        if (menu is null && !isWaiting)
        {
            Input.MouseMode = Input.MouseModeEnum.Captured;
        }
    }

    /// <inheritdoc />
    public override void _ExitTree()
    {
        Input.JoyConnectionChanged -= Plug;
        Input.MouseMode = Input.MouseModeEnum.Visible;
        kit.Sounds.IsStill = false;
        Session.Close();
    }

    /// <inheritdoc />
    public override void _Process(double delta)
    {
        if (menu is null && !isWaiting)
        {
            Campaign = Campaign with { Seconds = Campaign.Seconds + Math.Min(delta, 0.25) };
        }

        if (menu is not null)
        {
            Session.World.Camera.Widen();
        }

        if (isAway)
        {
            // It could not be paused at once, behind the black sheet.
            Pause();
        }

        if (Session.Stage.IsScene)
        {
            // Nothing pressed just before a scene happens after it.
            player.Clear();
        }

        if (deadFor >= 0)
        {
            deadFor += delta;

            if (deadFor > 1.7 && menu is null)
            {
                Show(new DeathPanel(kit, Restart, Leave));
            }
        }
    }

    /// <inheritdoc />
    public override void _UnhandledInput(InputEvent @event)
    {
        if (isWaiting)
        {
            return;
        }

        if (@event.IsActionPressed(kit.Keys.Pause) && menu is null)
        {
            GetViewport().SetInputAsHandled();
            Pause();
        }
        else if (menu is null && !Session.Stage.IsScene)
        {
            // What is pressed in a scene goes on in its talk, and must not make the hero jump or strike once it is over.
            player.Notice(@event);
        }
    }

    /// <inheritdoc />
    public override void _Notification(int what)
    {
        if (what is not (int)NotificationApplicationFocusOut and not (int)NotificationApplicationFocusIn || !IsInsideTree() || pilot != player)
        {
            return;
        }

        isAway = what == NotificationApplicationFocusOut;

        // Nobody wants to be struck while looking at another window.
        if (isAway)
        {
            Pause();
        }
    }

    private void Begin()
    {
        Session = new Session(kit, pilot, Campaign, seen, veil, isWaiting);
        Session.Stage.Saved += Save;
        Session.Stage.Ended += End;
        Session.Died += Die;
        AddChild(Session);
    }

    private void Save(StoryPoint point)
    {
        bool isNew = point != Campaign.Point;
        Campaign = Campaign with { Point = point, Saved = DateTimeOffset.Now };

        if (slot is { } place)
        {
            bool isKept = kit.Campaigns.Write(place, Campaign);

            if (isNew || !isKept)
            {
                Session.Overlay.Notes.Save(isKept);
            }
        }
    }

    private void Die()
    {
        Campaign = Campaign with { Falls = Campaign.Falls + 1 };
        deadFor = 0;
        kit.Sounds.Play(null, 1);
        kit.Sounds.Sting(Tune.Death);
        Keep();
    }

    private void End()
        => Show(new EndPanel(kit, Campaign, slot is not null, () =>
        {
            Hide();
            player.Clear();
            Session.Stage.Rise();
        }, Leave));

    private void Leave()
    {
        Session.World.IsStill = true;
        Keep();
        Left?.Invoke();
    }

    // A gamepad with an empty battery must not leave the hero standing among his enemies.
    private void Plug(long device, bool isThere)
    {
        if (pilot == player && !isWaiting && kit.Keys.IsPad)
        {
            isAway = !isThere;

            if (isAway)
            {
                Pause();
            }
        }
    }

    private void Show(Control next)
    {
        menu = next;
        menus.AddChild(next);
        Input.MouseMode = Input.MouseModeEnum.Visible;
    }

    private void Hide()
    {
        menu?.QueueFree();
        menu = null;
        Input.MouseMode = Input.MouseModeEnum.Captured;
    }
}
