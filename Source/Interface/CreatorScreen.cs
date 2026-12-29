namespace Markwardt.MaximumMight;

/// <summary>Lets the player name the hero, choose the colors of his skin, hair and eyes, and how hard the game is.</summary>
internal sealed partial class CreatorScreen : Control
{
    /// <summary>Builds the screen.</summary>
    /// <param name="kit">Everything the screens share.</param>
    /// <param name="stage">The place he stands in.</param>
    public CreatorScreen(GameKit kit, HallStage stage)
    {
        this.kit = kit;
        this.stage = stage;
        SetAnchorsAndOffsetsPreset(LayoutPreset.FullRect);
        Theme = kit.Ui.Theme;
        AddChild(stage);
        Shade shade = new(false);
        AddChild(shade);
        shade.SetAnchorsAndOffsetsPreset(LayoutPreset.LeftWide);
        shade.OffsetRight = 1000;
        front = new VBoxContainer { Position = new Vector2(70, 40) };
        front.AddThemeConstantOverride("separation", 8);
        AddChild(front);
        front.AddChild(kit.Bench.Heading("The Last Man", 54));
        front.AddChild(kit.Bench.Passage("Six soldiers are going into the Founder's Vault. You're one of them. What do you look like?", 620, 21, kit.Ui.Ash));
        front.AddChild(Head("Name"));
        HBoxContainer row = new();
        row.AddThemeConstantOverride("separation", 10);
        front.AddChild(row);
        name = new LineEdit { PlaceholderText = "Write a name", MaxLength = rules.LongestName, CustomMinimumSize = new Vector2(380, 56), CaretBlink = true, ContextMenuEnabled = false };
        name.TextChanged += _ =>
        {
            kit.Sounds.Play(Noise.UiType, -6);
            Check();
        };
        name.TextSubmitted += _ => skins!.GrabFocus();
        name.GuiInput += OnNameInput;
        row.AddChild(name);
        row.AddChild(kit.Bench.Plate("Any name", () =>
        {
            name.Text = names.Pick(Random.Shared, name.Text);
            Check();
        }, 200));
        skins = Colors("Skin", kit.Palette.Skins, look.Skin, index => Wear(look with { Skin = index }));
        hairs = Colors("Hair", kit.Palette.Hairs, look.Hair, index => Wear(look with { Hair = index }));
        eyes = Colors("Eyes", kit.Palette.Eyes, look.Eyes, index => Wear(look with { Eyes = index }));
        front.AddChild(Head("Difficulty"));
        HBoxContainer levels = new();
        levels.AddThemeConstantOverride("separation", 8);
        front.AddChild(levels);

        foreach (Difficulty level in Enum.GetValues<Difficulty>())
        {
            Button plate = kit.Bench.Plate(kit.Levels[level].Name, () => Set(level), 194, 52);
            plate.ToggleMode = true;
            levels.AddChild(plate);
            plates.Add(level, plate);
        }

        about = kit.Bench.Passage("", 620, 20, kit.Ui.Ash);
        about.CustomMinimumSize = new Vector2(620, 56);
        front.AddChild(about);
        HBoxContainer foot = new();
        foot.AddThemeConstantOverride("separation", 14);
        front.AddChild(foot);
        begin = kit.Bench.Plate("Begin", Begin, 290, 66);
        begin.AddThemeFontSizeOverride("font_size", 30);
        foot.AddChild(begin);
        foot.AddChild(kit.Bench.Plate("Back", () => Left?.Invoke(), 200, 66));
        Button other = kit.Bench.Plate("See who he becomes", Change, 300, 50);
        other.ToggleMode = true;
        AddChild(other);
        other.SetAnchorsAndOffsetsPreset(LayoutPreset.BottomRight);
        other.OffsetLeft = -430;
        other.OffsetRight = -110;
        other.OffsetTop = -84;
        other.OffsetBottom = -34;
        Set(Difficulty.Knight);
        Show(CastId.Soldier);
        Check();
    }

    private readonly GameKit kit;
    private readonly HallStage stage;
    private readonly CampaignRules rules = new();
    private readonly NameBook names = new();
    private readonly VBoxContainer front;
    private readonly LineEdit name;
    private readonly SwatchRow skins;
    private readonly SwatchRow hairs;
    private readonly SwatchRow eyes;
    private readonly Label about;
    private readonly Button begin;
    private readonly Dictionary<Difficulty, Button> plates = [];
    private HeroLook look = new();
    private Difficulty difficulty = Difficulty.Knight;
    private LetterBoard? board;

    /// <summary>The hero is ready.</summary>
    public event Action<Campaign>? Made;

    /// <summary>The player wants to go back.</summary>
    public event Action? Left;

    /// <summary>What the hero looks like now.</summary>
    public HeroLook Look => look;

    /// <summary>Whether what is written is a name.</summary>
    public bool HasName => rules.Clean(name.Text).Length > 0;

    /// <summary>Writes a name.</summary>
    /// <param name="text">The name.</param>
    public void Write(string text)
    {
        name.Text = text;
        Check();
    }

    /// <summary>Chooses colors.</summary>
    /// <param name="next">The colors.</param>
    public void Choose(HeroLook next)
    {
        skins.Pick(next.Skin);
        hairs.Pick(next.Hair);
        eyes.Pick(next.Eyes);
    }

    /// <summary>Shows the other of the two bodies the hero has in the game.</summary>
    public void Change()
        => Show(stage.Shown?.Member.Id == CastId.Soldier ? CastId.Champion : CastId.Soldier);

    /// <summary>Begins the campaign, if there is a name.</summary>
    public void Begin()
    {
        string given = rules.Clean(name.Text);

        if (given.Length == 0)
        {
            kit.Sounds.Play(Noise.UiError);
            name.GrabFocus();
            return;
        }

        kit.Sounds.Play(Noise.UiStart);
        Made?.Invoke(new Campaign { Name = given, Look = look, Difficulty = difficulty, Saved = DateTimeOffset.UtcNow });
    }

    /// <inheritdoc />
    public override void _Ready()
        => name.GrabFocus();

    /// <inheritdoc />
    public override void _Process(double delta)
        => stage.Turn(Input.GetAxis(kit.Keys.LookLeft, kit.Keys.LookRight) * (float)delta * 3);

    /// <inheritdoc />
    public override void _GuiInput(InputEvent @event)
    {
        switch (@event)
        {
            case InputEventMouseMotion motion when motion.ButtonMask != 0:
                stage.Turn(motion.ScreenRelative.X * 0.0085f);
                break;

            case InputEventMouseButton { Pressed: true, ButtonIndex: MouseButton.WheelUp }:
                stage.Approach(0.14f);
                break;

            case InputEventMouseButton { Pressed: true, ButtonIndex: MouseButton.WheelDown }:
                stage.Approach(-0.14f);
                break;
        }
    }

    /// <inheritdoc />
    public override void _UnhandledInput(InputEvent @event)
    {
        if (board is null && @event.IsActionPressed("ui_cancel"))
        {
            GetViewport().SetInputAsHandled();
            kit.Sounds.Play(Noise.UiBack);
            Left?.Invoke();
        }
    }

    private void OnNameInput(InputEvent @event)
    {
        if (@event is InputEventJoypadButton { Pressed: true, ButtonIndex: JoyButton.A })
        {
            name.AcceptEvent();
            board = new LetterBoard(kit, name.Text, written =>
            {
                Write(written);
                Drop();
            }, Drop);
            AddChild(board);
        }
    }

    private void Drop()
    {
        board?.QueueFree();
        board = null;
        name.GrabFocus();
    }

    private void Show(CastId who)
    {
        stage.Show(who, look, kit.Cast[who].Accent);
        stage.Shown!.Motion.Repeat("Idle", 0);
        stage.Shift = 0.2f;
    }

    private void Wear(HeroLook next)
    {
        look = next;
        stage.Shown?.Tint(look);
    }

    private void Set(Difficulty level)
    {
        difficulty = level;
        about.Text = kit.Levels[level].About;

        foreach ((Difficulty each, Button plate) in plates)
        {
            plate.SetPressedNoSignal(each == level);
        }
    }

    private void Check()
        => begin.Disabled = !HasName;

    private Label Head(string text)
    {
        Label head = kit.Bench.Text(text, 23, kit.Ui.Ember, true);
        head.CustomMinimumSize = new Vector2(0, 38);
        head.VerticalAlignment = VerticalAlignment.Bottom;
        return head;
    }

    private SwatchRow Colors(string text, IReadOnlyList<Swatch> swatches, int chosen, Action<int> wear)
    {
        Label head = Head($"{text}: {swatches[chosen].Name}");
        front.AddChild(head);
        SwatchRow row = new(kit.Bench, swatches, chosen);
        row.Picked += index =>
        {
            head.Text = $"{text}: {swatches[index].Name}";
            wear(index);
        };
        front.AddChild(row);
        return row;
    }
}
