namespace Markwardt.MaximumMight;

/// <summary>Goes from one screen of the game to another: behind a black sheet, and past a loading screen when something is not there yet.</summary>
internal sealed partial class Screens : Node
{
    /// <summary>Takes over the window.</summary>
    /// <param name="kit">Everything the screens share.</param>
    public Screens(GameKit kit)
    {
        Kit = kit;
        Name = "Screens";
        ProcessMode = ProcessModeEnum.Always;
        AddChild(Veil);
        AddChild(new CursorRepeat(kit.Keys));
    }

    private readonly CastId[] storyCast = [CastId.Soldier, CastId.Champion, CastId.Fenn, CastId.Hob, CastId.Wat, CastId.Jory, CastId.Tam, CastId.Rusher, CastId.Bearer, CastId.Thrower, CastId.Headsman];
    private readonly string[] props = ["Blade", "Boulder_1", "Boulder_2", "Boulder_3", "Boulder_4", "BridgeSpan", "Campfire", "Chandelier", "CrumbleSlab", "CrumbleSlabBroken", "Dart", "DartBolt", "DoorGreat", "DoorWood", "DoorWoodBroken", "Grate", "Heartquake", "HeartquakeDrained", "Log", "NameStone_1", "NameStone_2", "NameStone_3", "NameStone_4", "NameStone_5", "Portcullis", "PowderKeg", "RockPile"];
    private Node? screen;
    private GameScreen? waiting;
    private Vigil? vigil;
    private bool isRehearsed = DisplayServer.GetName() == "headless";
    private Rehearsal? rehearsal;

    /// <summary>Everything the screens share.</summary>
    public GameKit Kit { get; }

    /// <summary>The black sheet.</summary>
    public Veil Veil { get; } = new();

    // Everything the story needs. The menu needs it as well, since the story goes on in the world that is seen behind it.
    private string[] Places => [.. Enum.GetValues<VaultArea>().Select(Kit.Scenery.PathOf), .. props.Select(Kit.Scenery.PathOf), Capital.ModelPath];

    /// <summary>What is shown now.</summary>
    public Node? Current => screen is LoadingScreen ? null : screen;

    /// <summary>Shows the main menu.</summary>
    public void ShowTitle()
        => Camp(() =>
        {
            Campaign? last = Kit.Campaigns.Latest is { } latest ? Kit.Campaigns.Read(latest) : null;
            vigil!.Show(last is { IsReborn: true } ? CastId.Champion : CastId.Soldier, last?.Look ?? new HeroLook());
            Kit.Sounds.Play(Tune.Title);
            TitleScreen title = new(Kit);
            title.Continued += Continue;
            title.Created += ShowCreator;
            title.Visited += () => ShowHall();
            title.Outdated += ShowTitle;
            title.Quit += Leave;
            return title;
        });

    /// <summary>Shows everybody in the game.</summary>
    /// <param name="first">Who stands there at first.</param>
    public void ShowHall(CastId first = CastId.Soldier)
        => Go([first], [Kit.Scenery.PathOf(VaultArea.Gatehall)], "Gathering the heroes", () =>
        {
            Kit.Sounds.Play(Tune.Viewer);
            HeroLook look = Kit.Campaigns.Latest is { } slot ? Kit.Campaigns.Read(slot)!.Look : new HeroLook();
            HallScreen hall = new(Kit, new HallStage(Kit), look, first);
            hall.Left += ShowTitle;
            return hall;
        });

    /// <summary>Lets the player make a hero, who then begins his story right where he sits.</summary>
    /// <param name="slot">The place the campaign is to be kept in.</param>
    public void ShowCreator(int slot)
        => Camp(() =>
        {
            CreatorScreen creator = new(Kit, vigil!);
            creator.Left += ShowTitle;
            creator.Made += campaign => Begin(slot, campaign);
            return creator;
        });

    /// <summary>Plays the story.</summary>
    /// <param name="slot">The place the campaign is kept in, or null to keep nothing.</param>
    /// <param name="campaign">The campaign.</param>
    /// <param name="pilot">Whoever decides what the hero does, or null for the player.</param>
    public void Play(int? slot, Campaign campaign, IPilot? pilot = null)
        => Go(storyCast, Places, Kit.Places[campaign.Point], () =>
        {
            GameScreen game = new(Kit, Veil, slot, campaign, pilot);
            game.Left += ShowTitle;
            return game;
        });

    /// <summary>Goes on with a campaign, or shows the menu anew when its file has gone in the meantime.</summary>
    /// <param name="slot">The place the campaign is kept in.</param>
    public void Continue(int slot)
    {
        if (Kit.Campaigns.Read(slot) is { } campaign)
        {
            Play(slot, campaign);
        }
        else
        {
            ShowTitle();
        }
    }

    /// <summary>Ends the game.</summary>
    public void Leave()
    {
        (screen as GameScreen)?.Keep();
        Kit.Settings.Save();
        Kit.Sounds.Play(null, 0.4f);
        Veil.Close(() => GetTree().Quit(), 0.5f);
        Veil.IsLast = true;
    }

    // One menu follows another over the same campfire without the black sheet. From anywhere else the way there leads behind it.
    private void Camp(Func<Control> make)
    {
        if (vigil is not null)
        {
            Control next = make();
            Fade((Control)screen!);
            screen = next;
            next.Modulate = Colors.White with { A = 0 };
            AddChild(next);
            CreateTween().TweenProperty(next, "modulate:a", 1, 0.45f).SetDelay(0.15f);
            return;
        }

        Go(storyCast, Places, Kit.Places[StoryPoint.Fall], () =>
        {
            waiting = new GameScreen(Kit, Veil, null, new Campaign { Name = "Soldier", Look = new HeroLook() }, isWaiting: true);
            AddChild(waiting);
            vigil = new Vigil(Kit, waiting.Session.World);
            waiting.AddChild(vigil);
            Control first = make();
            vigil.Settle();
            return first;
        });
    }

    private void Begin(int slot, Campaign campaign)
    {
        if (vigil is null || waiting is not { } game)
        {
            return;
        }

        Vigil watcher = vigil;
        Kit.Campaigns.Write(slot, campaign);
        Fade((Control)screen!);
        screen = game;
        waiting = null;
        vigil = null;
        watcher.Show(CastId.Soldier, campaign.Look);
        watcher.Rest(() =>
        {
            watcher.Leave();
            game.Left += ShowTitle;
            game.Start(slot, campaign);
        });
    }

    private void Fade(Control old)
    {
        old.ProcessMode = ProcessModeEnum.Disabled;
        old.FindChildren("*", nameof(BaseButton), true, false).OfType<BaseButton>().ToList().ForEach(button => button.Disabled = true);
        Tween tween = CreateTween();
        tween.TweenProperty(old, "modulate:a", 0, 0.4f);
        tween.TweenCallback(Callable.From(old.QueueFree));
    }

    private void Go(CastId[] who, string[] places, string words, Func<Node> make)
    {
        if (Veil.IsClosing)
        {
            return;
        }

        Veil.Close(() =>
        {
            Drop();
            GetTree().Paused = false;
            Engine.TimeScale = 1;
            Kit.Figures.Order(who);
            Kit.Scenery.Order(places);

            if (Loaded() < 1)
            {
                Wait(words, make);
            }
            else
            {
                Put(make());
            }
        });
    }

    private float Loaded()
        => (Kit.Figures.Progress() + Kit.Scenery.Progress()) * 0.5f;

    private void Wait(string words, Func<Node> make)
    {
        LoadingScreen loading = new(Kit.Bench, Loaded, words) { Rest = isRehearsed ? null : () => rehearsal?.Progress ?? (isRehearsed ? 1 : 0) };
        loading.Loaded += () =>
        {
            if (isRehearsed)
            {
                Veil.Close(Next, 0.3f);
            }
            else
            {
                // It is not over yet, so that what is seen stays until it is.
                Callable.From(Stay).CallDeferred();
            }
        };
        Put(loading);

        void Stay()
        {
            Veil.Cover(loading);
            screen = null;
            Next();
        }

        void Next()
        {
            Drop();
            Put(make());
        }
    }

    private void Put(Node next)
    {
        screen = next;
        AddChild(next);
        MoveChild(next, 0);

        if (isRehearsed || (next as GameScreen ?? waiting)?.Session.World is not { } world)
        {
            Veil.Open();
            return;
        }

        isRehearsed = true;
        rehearsal = new(Kit, world, [.. props.Select(Kit.Scenery.PathOf)]);
        rehearsal.Done += () =>
        {
            rehearsal = null;
            Veil.Open();
        };
        world.AddChild(rehearsal);
    }

    private void Drop()
    {
        if (waiting is not null)
        {
            RemoveChild(waiting);
            waiting.QueueFree();
        }

        waiting = null;
        vigil = null;
        screen?.QueueFree();

        if (screen is not null)
        {
            RemoveChild(screen);
        }

        if (screen is HallScreen)
        {
            Kit.Figures.Keep(storyCast);
            GetTree().Connect(SceneTree.SignalName.ProcessFrame, Callable.From(Collect), (uint)ConnectFlags.OneShot);
        }

        screen = null;
    }

    // Models stay in the memory of the card until the runtime notices that nobody holds them: first what holds the others, then those.
    private void Collect()
    {
        for (int turn = 0; turn < 3; turn++)
        {
            GC.Collect();
            GC.WaitForPendingFinalizers();
        }
    }
}
