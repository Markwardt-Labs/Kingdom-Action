namespace Markwardt.MaximumMight;

/// <summary>Everything the player can set.</summary>
internal sealed partial class SettingsPanel : SheetPanel
{
    /// <summary>Builds the panel.</summary>
    /// <param name="kit">Everything the screens share.</param>
    /// <param name="left">What to do when the player goes back.</param>
    public SettingsPanel(GameKit kit, Action left)
        : base(kit, "Settings", left, 860)
    {
        HBoxContainer head = new() { Alignment = BoxContainer.AlignmentMode.Center };
        head.AddThemeConstantOverride("separation", 8);
        Body.AddChild(head);

        foreach (SettingsTab tab in Enum.GetValues<SettingsTab>())
        {
            Button plate = kit.Bench.Plate(tab.ToString(), () => Open(tab), 200, 52);
            plate.ToggleMode = true;

            // The cursor only frames a page's plate, so that it is not taken for the page that is open.
            plate.AddThemeStyleboxOverride("focus", kit.Ui.Theme.GetStylebox("focus", "LineEdit"));
            head.AddChild(plate);
            tabs.Add(tab, plate);
        }

        scroll = new ScrollContainer { CustomMinimumSize = new Vector2(850, 456), HorizontalScrollMode = ScrollContainer.ScrollMode.Disabled, FollowFocus = true };
        Body.AddChild(scroll);
        MarginContainer inset = new() { SizeFlagsHorizontal = SizeFlags.ExpandFill };
        inset.AddThemeConstantOverride("margin_left", 24);
        inset.AddThemeConstantOverride("margin_right", 30);
        inset.AddThemeConstantOverride("margin_top", 8);
        inset.AddThemeConstantOverride("margin_bottom", 8);
        scroll.AddChild(inset);
        page = new VBoxContainer();
        page.AddThemeConstantOverride("separation", 10);
        inset.AddChild(page);
        HBoxContainer foot = new() { Alignment = BoxContainer.AlignmentMode.Center };
        foot.AddThemeConstantOverride("separation", 20);
        Body.AddChild(foot);
        foot.AddChild(kit.Bench.Plate("Reset to defaults", Restore, 280));
        foot.AddChild(kit.Bench.Plate("Back", left));
        Open(SettingsTab.Game);
    }

    private readonly Dictionary<SettingsTab, Button> tabs = [];
    private readonly List<(Button Button, Rebindable What, bool IsPad)> cells = [];
    private readonly ScrollContainer scroll;
    private readonly VBoxContainer page;
    private (StringName Action, bool IsPad)? capture;

    /// <summary>The page that is open.</summary>
    public SettingsTab Tab { get; private set; }

    /// <inheritdoc />
    protected override bool CanLeave => capture is null;

    /// <summary>Opens a page.</summary>
    /// <param name="tab">Which.</param>
    public void Open(SettingsTab tab)
    {
        Tab = tab;
        capture = null;
        cells.Clear();

        foreach ((SettingsTab each, Button plate) in tabs)
        {
            plate.SetPressedNoSignal(each == tab);
        }

        Kit.Bench.Clear(page);

        switch (tab)
        {
            case SettingsTab.Game:
                Game();
                break;

            case SettingsTab.Picture:
                Picture();
                break;

            case SettingsTab.Sound:
                Sound();
                break;

            default:
                Controls();
                break;
        }

        scroll.ScrollVertical = 0;
    }

    /// <inheritdoc />
    public override void _Ready()
        => tabs[Tab].GrabFocus();

    /// <inheritdoc />
    public override void _ExitTree()
        => Kit.Settings.Save();

    /// <inheritdoc />
    public override void _Input(InputEvent @event)
    {
        if (capture is not { } wanted || @event is InputEventMouseMotion)
        {
            return;
        }

        // Whoever clicks on something else has changed their mind.
        if (@event is InputEventMouseButton { Pressed: true, ButtonIndex: MouseButton.Left } && (wanted.IsPad || !IsWaiting(GetViewport().GuiGetHoveredControl(), wanted)))
        {
            capture = null;
            Fill();
            return;
        }

        // Nothing else gets to see what is pressed while a key is waited for.
        GetViewport().SetInputAsHandled();

        if (@event is InputEventKey { Pressed: true, PhysicalKeycode: Key.Escape } or InputEventJoypadButton { Pressed: true, ButtonIndex: JoyButton.Start })
        {
            capture = null;
            Fill();
            return;
        }

        bool fits = @event switch
        {
            InputEventKey key => !wanted.IsPad && key.Pressed && !key.Echo,
            InputEventMouseButton click => !wanted.IsPad && click.Pressed,
            InputEventJoypadButton button => wanted.IsPad && button.Pressed,
            InputEventJoypadMotion motion => wanted.IsPad && motion.AxisValue > 0.6f,
            _ => false
        };

        if (fits && Kit.Keys.CanBind(@event))
        {
            capture = null;
            Kit.Keys.Rebind(wanted.Action, @event);
            Kit.Settings.Bindings = Kit.Keys.Overrides;
            Kit.Sounds.Play(Noise.UiAccept);
            Fill();
        }
    }

    /// <inheritdoc />
    public override void _UnhandledInput(InputEvent @event)
    {
        int step = @event.IsActionPressed(Kit.Keys.PageOn) ? 1 : @event.IsActionPressed(Kit.Keys.PageBack) ? -1 : 0;

        if (step != 0)
        {
            SettingsTab next = (SettingsTab)Mathf.PosMod((int)Tab + step, tabs.Count);
            Open(next);
            tabs[next].GrabFocus();
            GetViewport().SetInputAsHandled();
            return;
        }

        base._UnhandledInput(@event);
    }

    private void Game()
    {
        ISettingsStore settings = Kit.Settings;
        Slider("Mouse camera speed", 0.2f, 3, settings.MouseSpeed, Percent, value => settings.MouseSpeed = value);
        Slider("Stick camera speed", 0.2f, 3, settings.StickSpeed, Percent, value => settings.StickSpeed = value);
        Toggle("Invert camera up and down", settings.IsLookInverted, value => settings.IsLookInverted = value);
        Slider("Camera shake", 0, 1, settings.CameraShake, Percent, value => settings.CameraShake = value);
        Slider("Gamepad vibration", 0, 1, settings.Vibration, Percent, value =>
        {
            settings.Vibration = value;
            Kit.Keys.Rumble(value);
        });
        Pick("Text speed", ["Slow", "Normal", "Fast", "Instant"], (int)settings.TextPace, index => settings.TextPace = (TextPace)index);
        Slider("Text size while playing", 1, 1.5f, settings.TextSize, Percent, value => settings.TextSize = value);
        Toggle("Show hints", settings.HasHints, value => settings.HasHints = value);
        Toggle("Developer mode (story skipping)", settings.IsDeveloper, value => settings.IsDeveloper = value);
    }

    private void Picture()
    {
        ISettingsStore settings = Kit.Settings;
        string[] details = ["Low", "Medium", "High"];
        int[] scales = [50, 60, 75, 85, 100, 125, 150];
        Pick("Window", ["Windowed", "Fullscreen"], (int)settings.ScreenMode, index =>
        {
            settings.ScreenMode = (ScreenMode)index;
            Kit.Graphics.ApplyWindow();
        });
        Toggle("Vertical sync", settings.IsVsync, value =>
        {
            settings.IsVsync = value;
            Kit.Graphics.ApplyWindow();
        });
        Pick("Render scale", [.. scales.Select(scale => $"{scale} %")], Math.Max(0, Array.IndexOf(scales, settings.RenderScale)), index => Paint(() => settings.RenderScale = scales[index]));
        Pick("Shadows", details, (int)settings.Shadows, index => Paint(() => settings.Shadows = (Detail)index));
        Pick("Effects", details, (int)settings.Effect, index => Paint(() => settings.Effect = (Detail)index));
        Slider("Field of view", 45, 80, settings.FieldOfView, value => $"{value:0}", value => settings.FieldOfView = value, 1);
        Slider("Brightness", 0.7f, 1.5f, settings.Brightness, Percent, value => Paint(() => settings.Brightness = value));
    }

    private void Sound()
    {
        ISettingsStore settings = Kit.Settings;
        Slider("Master volume", 0, 1, settings.Master, Percent, value => Hear(() => settings.Master = value));
        Slider("Music", 0, 1, settings.Music, Percent, value => Hear(() => settings.Music = value));
        Slider("Sound effects", 0, 1, settings.Effects, Percent, value => Hear(() => settings.Effects = value));
    }

    private void Controls()
    {
        HBoxContainer heads = Row("");
        heads.AddChild(Small("Keyboard and mouse"));
        heads.AddChild(Small("Gamepad"));

        foreach (Rebindable rebindable in Kit.Keys.Rebindables)
        {
            HBoxContainer row = Row(rebindable.What);
            Cell(row, rebindable, false);

            if (rebindable.HasPad)
            {
                Cell(row, rebindable, true);
            }
            else
            {
                row.AddChild(Small(rebindable.Action == Kit.Keys.Sprint ? "Hold dodge" : "Left stick"));
            }
        }

        Fill();
    }

    private void Paint(Action change)
    {
        change();
        Kit.Graphics.Apply(GetViewport());
    }

    private void Hear(Action change)
    {
        change();
        Kit.Sounds.ApplyLevels();
    }

    private void Restore()
    {
        new UsualSettings().Lay(Kit.Settings);
        Kit.Keys.Overrides = "";
        Kit.Settings.Bindings = "";
        Kit.Sounds.ApplyLevels();
        Kit.Graphics.ApplyWindow();
        Kit.Graphics.Apply(GetViewport());
        Open(Tab);
    }

    private string Percent(float value)
        => $"{MathF.Round(value * 100):0} %";

    private HBoxContainer Row(string text)
    {
        HBoxContainer row = new() { CustomMinimumSize = new Vector2(0, 46) };
        row.AddThemeConstantOverride("separation", 12);
        Label label = Kit.Bench.Text(text, 23);
        label.SizeFlagsHorizontal = SizeFlags.ExpandFill;
        label.VerticalAlignment = VerticalAlignment.Center;
        label.SizeFlagsVertical = SizeFlags.ExpandFill;
        row.AddChild(label);
        page.AddChild(row);
        return row;
    }

    private Label Small(string text)
    {
        Label label = Kit.Bench.Text(text, 20, Kit.Ui.Gold);
        label.CustomMinimumSize = new Vector2(220, 0);
        label.HorizontalAlignment = HorizontalAlignment.Center;
        label.VerticalAlignment = VerticalAlignment.Center;
        label.SizeFlagsVertical = SizeFlags.ExpandFill;
        return label;
    }

    private void Slider(string text, float low, float high, float now, Func<float, string> name, Action<float> set, float step = 0.05f)
    {
        HBoxContainer row = Row(text);
        HSlider slider = new() { MinValue = low, MaxValue = high, Step = step, Value = now, CustomMinimumSize = new Vector2(300, 30), SizeFlagsVertical = SizeFlags.ShrinkCenter };
        Label value = Kit.Bench.Text(name(now), 22, Kit.Ui.Gold);
        value.CustomMinimumSize = new Vector2(80, 0);
        value.HorizontalAlignment = HorizontalAlignment.Right;
        value.VerticalAlignment = VerticalAlignment.Center;
        value.SizeFlagsVertical = SizeFlags.ExpandFill;
        slider.ValueChanged += to =>
        {
            set((float)to);
            value.Text = name((float)to);
            Kit.Sounds.Play(Noise.UiMove);
        };
        slider.FocusEntered += () => Kit.Sounds.Play(Noise.UiMove);
        slider.MouseEntered += () => slider.GrabFocus();
        Mark(row, slider);
        row.AddChild(slider);
        row.AddChild(value);
    }

    private void Toggle(string text, bool now, Action<bool> set)
        => Pick(text, ["No", "Yes"], now ? 1 : 0, index => set(index == 1));

    // One of a few words, changed with the arrows at its sides or with left and right.
    private void Pick(string text, string[] choices, int now, Action<int> set)
    {
        HBoxContainer row = Row(text);
        Chooser chooser = new(Kit.Bench, choices, now, set) { CustomMinimumSize = new Vector2(392, 44) };
        Mark(row, chooser);
        row.AddChild(chooser);
    }

    // A slider alone hardly shows that the cursor is on it.
    private void Mark(HBoxContainer row, Control part)
    {
        Label name = row.GetChild<Label>(0);
        part.FocusEntered += () => name.AddThemeColorOverride("font_color", Kit.Ui.Ember);
        part.FocusExited += () => name.AddThemeColorOverride("font_color", Kit.Ui.Bone);
    }

    private void Cell(Container row, Rebindable what, bool isPad)
    {
        Button button = Kit.Bench.Plate("", () => { }, 220, 44);
        button.AddThemeFontSizeOverride("font_size", 19);
        button.ClipText = true;
        button.Pressed += () =>
        {
            Fill();
            capture = (what.Action, isPad);
            button.Text = isPad ? "Press a button" : "Press a key";
        };
        row.AddChild(button);
        cells.Add((button, what, isPad));
    }

    private bool IsWaiting(Control? plate, (StringName Action, bool IsPad) wanted)
        => cells.Any(cell => cell.Button == plate && cell.What.Action == wanted.Action && cell.IsPad == wanted.IsPad);

    // Writes on every plate what its action is on now.
    private void Fill()
    {
        foreach ((Button button, Rebindable what, bool isPad) in cells)
        {
            button.Text = Kit.Keys.Label(what.Action, isPad);
        }
    }
}
