namespace Markwardt.MaximumMight;

/// <summary>The main menu, which lies over the hero at his campfire.</summary>
internal sealed partial class TitleScreen : Control
{
    /// <summary>Builds the menu.</summary>
    /// <param name="kit">Everything the screens share.</param>
    public TitleScreen(GameKit kit)
    {
        this.kit = kit;
        SetAnchorsAndOffsetsPreset(LayoutPreset.FullRect);
        Theme = kit.Ui.Theme;
        latest = kit.Campaigns.Latest;
        Shade shade = new(false);
        AddChild(shade);
        shade.SetAnchorsAndOffsetsPreset(LayoutPreset.LeftWide);
        shade.OffsetRight = 860;
        front = new Control { MouseFilter = MouseFilterEnum.Ignore };
        AddChild(front);
        front.SetAnchorsAndOffsetsPreset(LayoutPreset.FullRect);
        TextureRect logo = kit.Bench.Emblem("Full", 760);
        logo.Position = new Vector2(30, 20);
        front.AddChild(logo);
        VBoxContainer menu = new();
        front.AddChild(menu);
        menu.SetAnchorsAndOffsetsPreset(LayoutPreset.BottomLeft);
        menu.OffsetLeft = 70;
        menu.OffsetTop = -512;
        menu.AddThemeConstantOverride("separation", 0);

        if (latest is { } last)
        {
            lines.Add(kit.Bench.Line("Continue", () => Continued?.Invoke(last)));
        }

        lines.Add(kit.Bench.Line("New Campaign", Create));

        // One that cannot be read can still be deleted there.
        if (Enumerable.Range(0, kit.Campaigns.Count).Any(slot => !kit.Campaigns.IsFree(slot)))
        {
            lines.Add(kit.Bench.Line("Load Campaign", () => Open(new SlotsPanel(kit, false, picked => Continued?.Invoke(picked), Close))));
        }

        lines.Add(kit.Bench.Line("Hall of Heroes", () => Visited?.Invoke()));
        lines.Add(kit.Bench.Line("Settings", () => Open(new SettingsPanel(kit, Close))));
        lines.Add(kit.Bench.Line("Credits", () => Open(new CreditsPanel(kit, Close))));
        lines.Add(kit.Bench.Line("Quit", () => Quit?.Invoke()));
        lines.ForEach(line => menu.AddChild(line));
        Label version = kit.Bench.Text($"{Godot.ProjectSettings.GetSetting("application/config/version")}", 18, kit.Ui.Ash);
        front.AddChild(version);
        version.SetAnchorsAndOffsetsPreset(LayoutPreset.BottomRight, LayoutPresetMode.Minsize, 18);
    }

    private readonly GameKit kit;
    private readonly int? latest;
    private readonly Control front;
    private readonly List<MenuLine> lines = [];
    private Control? panel;
    private MenuLine? before;

    /// <summary>The player wants to go on with the campaign in a place.</summary>
    public event Action<int>? Continued;

    /// <summary>The player wants to begin a campaign that is to be kept in a place.</summary>
    public event Action<int>? Created;

    /// <summary>The player wants to see the characters.</summary>
    public event Action? Visited;

    /// <summary>The campaign that was played last has been deleted, so that the menu and the hero behind it have to be made anew.</summary>
    public event Action? Outdated;

    /// <summary>The player wants to end the game.</summary>
    public event Action? Quit;

    /// <summary>The panel that is open, or null.</summary>
    public Control? Panel => panel;

    /// <summary>Chooses a line of the menu.</summary>
    /// <param name="text">What it says.</param>
    public void Choose(string text)
        => lines.First(line => line.Text == text).EmitSignal(BaseButton.SignalName.Pressed);

    /// <inheritdoc />
    public override void _Ready()
        => lines[0].GrabFocus();

    private void Create()
    {
        // A free place is taken without a question. Only when there is none does the player have to say which campaign goes.
        if (Enumerable.Range(0, kit.Campaigns.Count).Where(kit.Campaigns.IsFree).Cast<int?>().FirstOrDefault() is { } free)
        {
            Created?.Invoke(free);
        }
        else
        {
            Open(new SlotsPanel(kit, true, picked => Created?.Invoke(picked), Close));
        }
    }

    private void Open(Control next)
    {
        before = lines.Find(line => line.HasFocus());
        front.Visible = false;
        panel = next;
        AddChild(next);
        kit.Sounds.Play(Noise.UiOpen);
    }

    private void Close()
    {
        panel?.QueueFree();
        panel = null;
        front.Visible = true;
        (before ?? lines[0]).GrabFocus();
        kit.Sounds.Play(Noise.UiClose);

        if (kit.Campaigns.Latest != latest)
        {
            Outdated?.Invoke();
        }
    }
}
