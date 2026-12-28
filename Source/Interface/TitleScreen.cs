namespace Markwardt.KingdomAction;

/// <summary>The main menu.</summary>
internal sealed partial class TitleScreen : Control
{
    /// <summary>Builds the menu.</summary>
    /// <param name="kit">Everything the screens share.</param>
    public TitleScreen(GameKit kit)
    {
        this.kit = kit;
        SetAnchorsAndOffsetsPreset(LayoutPreset.FullRect);
        Theme = kit.Ui.Theme;
        int? latest = kit.Campaigns.Latest;
        AddChild(new TitleScene(kit, latest is { } slot ? kit.Campaigns.Read(slot)!.Look : new HeroLook()));
        Shade shade = new(false);
        AddChild(shade);
        shade.SetAnchorsAndOffsetsPreset(LayoutPreset.LeftWide);
        shade.OffsetRight = 860;
        front = new Control { MouseFilter = MouseFilterEnum.Ignore };
        AddChild(front);
        front.SetAnchorsAndOffsetsPreset(LayoutPreset.FullRect);
        TextureRect logo = new()
        {
            Texture = ResourceLoader.Load<Texture2D>("res://Assets/Interface/Logo.png"),
            ExpandMode = TextureRect.ExpandModeEnum.IgnoreSize,
            StretchMode = TextureRect.StretchModeEnum.KeepAspectCentered,
            Position = new Vector2(40, 26),
            Size = new Vector2(600, 330),
            MouseFilter = MouseFilterEnum.Ignore
        };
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

        if (latest is not null)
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
        if (Enumerable.Range(0, kit.Campaigns.Count).Where(slot => kit.Campaigns.Read(slot) is null).Cast<int?>().FirstOrDefault() is { } free)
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
    }
}
