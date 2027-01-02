namespace Markwardt.MaximumMight;

/// <summary>The hall of heroes: everybody in the game can be called up, turned, looked at closely and asked to show every movement they know.</summary>
internal sealed partial class HallScreen : Control
{
    /// <summary>Builds the screen.</summary>
    /// <param name="kit">Everything the screens share.</param>
    /// <param name="stage">The place they stand in.</param>
    /// <param name="look">The colors the hero is shown in.</param>
    /// <param name="first">Who stands there at first.</param>
    public HallScreen(GameKit kit, HallStage stage, HeroLook look, CastId first)
    {
        bench = kit.Bench;
        keys = kit.Keys;
        figures = kit.Figures;
        this.look = look;
        this.first = first;
        Stage = stage;
        cast = figures.Present;
        SetAnchorsAndOffsetsPreset(LayoutPreset.FullRect);
        Theme = bench.Ui.Theme;
        AddChild(stage);

        Shade left = new(false);
        AddChild(left);
        left.SetAnchorsAndOffsetsPreset(LayoutPreset.LeftWide);
        left.OffsetRight = 520;
        Shade right = new(true);
        AddChild(right);
        right.SetAnchorsAndOffsetsPreset(LayoutPreset.RightWide);
        right.OffsetLeft = -460;

        names = new VBoxContainer { Position = new Vector2(44, 28) };
        AddChild(names);
        names.AddChild(bench.Heading("Hall of Heroes", 46));
        people = new ScrollContainer { CustomMinimumSize = new Vector2(370, 560), HorizontalScrollMode = ScrollContainer.ScrollMode.Disabled, FollowFocus = true };
        names.AddChild(people);

        // Longer words about whoever was called up leave less room, and would hide their name again.
        people.GetVScrollBar().Changed += Reveal;
        VBoxContainer list = new() { SizeFlagsHorizontal = SizeFlags.ExpandFill };
        list.AddThemeConstantOverride("separation", 0);
        people.AddChild(list);
        CastGroup? group = null;

        for (int index = 0; index < cast.Count; index++)
        {
            if (cast[index].Group != group)
            {
                group = cast[index].Group;
                Label head = bench.Text(new ClipBook().Title(group.Value.ToString()), 19, bench.Ui.Ash, true);
                head.CustomMinimumSize = new Vector2(0, 32);
                head.VerticalAlignment = VerticalAlignment.Bottom;
                list.AddChild(head);
            }

            int chosen = index;
            MenuLine line = bench.Line(cast[index].Name, () => Choose(chosen), 25, false);
            line.FocusEntered += () => Choose(chosen);
            list.AddChild(line);
            lines.Add(line);
        }

        about = new VBoxContainer { GrowVertical = GrowDirection.Begin };
        AddChild(about);
        about.SetAnchorsAndOffsetsPreset(LayoutPreset.BottomLeft);
        about.OffsetLeft = 48;
        about.OffsetTop = -56;
        about.OffsetBottom = -56;
        name = bench.Heading("", 44);
        title = bench.Text("", 22, bench.Ui.Ember, true);
        words = bench.Passage("", 470, 20);
        about.AddChild(name);
        about.AddChild(title);
        about.AddChild(words);

        VBoxContainer moves = new();
        AddChild(moves);
        moves.SetAnchorsAndOffsetsPreset(LayoutPreset.TopRight);
        moves.OffsetLeft = -364;
        moves.OffsetRight = -44;
        moves.OffsetTop = 34;
        moves.AddThemeConstantOverride("separation", 6);
        moves.AddChild(bench.Heading("Movements", 32));
        acts = new ScrollContainer { CustomMinimumSize = new Vector2(320, 560), HorizontalScrollMode = ScrollContainer.ScrollMode.Disabled, FollowFocus = true };
        moves.AddChild(acts);
        actList = new VBoxContainer { SizeFlagsHorizontal = SizeFlags.ExpandFill };
        actList.AddThemeConstantOverride("separation", 3);
        acts.AddChild(actList);
        moves.AddChild(new Control { CustomMinimumSize = new Vector2(0, 6) });
        switches = [Switch("Slow motion", isOn => stage.Pace = isOn ? 0.3f : 1), Switch("Turn by itself", isOn => stage.IsTurning = isOn)];
        switches.ForEach(button => moves.AddChild(button));
        hint = new KeyHints(bench.Ui, keys);
        AddChild(hint);
        hint.SetAnchorsAndOffsetsPreset(LayoutPreset.BottomWide);
        hint.OffsetTop = -54;
        hint.OffsetBottom = -14;
        hint.OffsetLeft = 560;
        hint.OffsetRight = -40;
        hint.Show([(["Drag"], ["RS"], "turn"), (["Wheel"], ["LT", "RT"], "nearer"), ([keys.PageBack, keys.PageOn], [keys.PageBack, keys.PageOn], "next"), (["Esc"], ["B"], "back")]);
        stage.Shift = 0.02f;
    }

    private readonly Workbench bench;
    private readonly IInputBindings keys;
    private readonly IFigureStore figures;
    private readonly CastId first;
    private readonly HeroLook look;
    private readonly IReadOnlyList<CastMember> cast;
    private readonly ClipBook clips = new();
    private readonly NoiseCues cues = new();
    private readonly List<MenuLine> lines = [];
    private readonly List<(string Clip, Button Button)> buttons = [];
    private readonly List<Button> switches;
    private readonly VBoxContainer names;
    private readonly ScrollContainer people;
    private readonly ScrollContainer acts;
    private readonly VBoxContainer actList;
    private readonly VBoxContainer about;
    private readonly Label name;
    private readonly Label title;
    private readonly Label words;
    private readonly KeyHints hint;
    private int chosen = -1;
    private bool isAwaited;
    private float actBefore;
    private string? playing;

    /// <summary>The player wants to go back.</summary>
    public event Action? Left;

    /// <summary>The place everybody stands in.</summary>
    public HallStage Stage { get; }

    /// <summary>Who stands there.</summary>
    public CastMember Member => cast[chosen];

    /// <summary>The names of the movements that can be asked for.</summary>
    public IEnumerable<string> Movements => buttons.Select(button => button.Clip);

    /// <summary>Calls somebody up.</summary>
    /// <param name="index">Their place in the list.</param>
    public void Choose(int index)
    {
        int next = Mathf.PosMod(index, cast.Count);

        if (next == chosen)
        {
            return;
        }

        chosen = next;
        CastMember member = cast[chosen];
        isAwaited = true;
        name.Text = member.Name;
        title.Text = member.Title;
        words.Text = member.Greeting.Length > 0 ? $"{member.About}\n\"{member.Greeting}\"" : member.About;

        // Those next to them in the list are likely to be called up next.
        CastId[] near = [member.Id, cast[Mathf.PosMod(chosen + 1, cast.Count)].Id, cast[Mathf.PosMod(chosen - 1, cast.Count)].Id];
        figures.Order(member.Id == CastId.Sigrun ? [.. near, CastId.Tiger] : near);

        if (IsInsideTree() && !lines[chosen].HasFocus())
        {
            lines[chosen].GrabFocus();
        }

        Arrive();
    }

    /// <summary>Asks for a movement.</summary>
    /// <param name="clip">The movement.</param>
    public void Perform(string clip)
    {
        if (Stage.Shown is not { } figure)
        {
            return;
        }

        playing = clip;
        actBefore = 0;

        if (clips.IsLoop(clip))
        {
            figure.Motion.Rest(0.25f);
            figure.Motion.Repeat(clip, 0.25f);
        }
        else
        {
            // What begins and ends in a fighting stance goes back to it.
            figure.Motion.Repeat(clip is "Strike" or "Swing" or "Light1" or "Light2" or "Light3" or "Heavy1" or "Heavy2" && figure.Motion.Knows("Ready") ? "Ready" : "Idle", 0.25f);
            figure.Motion.Perform(clip, 0.15f, 1, 0, -1, clip.StartsWith("Die", StringComparison.Ordinal) || clip.EndsWith("Down", StringComparison.Ordinal) || clip is "Fall" or "Plant" or "Struck" or "LastBlow" or "Hooked" or "HeaveBreak");
        }

        // For some things he has put his sword away.
        figure.Arm(!clips.IsBare(clip));

        figure.Face.Mood = clip switch
        {
            "Greet" or "Cheer" => Mood.Happy,
            "Charm" => Mood.Sly,
            "Strike" or "Ready" or "Block" or "Swing" or "Light1" or "Light2" or "Light3" or "Heavy1" or "Heavy2" => Mood.Grim,
            "Hit" or "HitHead" or "Knocked" => Mood.Hurt,
            "Die" or "Sleep" => Mood.Asleep,
            "Roar" => Mood.Roaring,
            _ => Mood.Calm
        };
        figure.Face.IsTalking = clip is "Talk" or "SitTalk";
        Mark();
    }

    /// <inheritdoc />
    public override void _Ready()
    {
        if (chosen < 0)
        {
            Choose(Math.Max(0, cast.ToList().FindIndex(member => member.Id == first)));
        }

        lines[chosen].GrabFocus();
    }

    /// <inheritdoc />
    public override void _Process(double delta)
    {
        float step = (float)delta;

        // The list ends where the words about whoever is chosen begin.
        people.CustomMinimumSize = people.CustomMinimumSize with { Y = about.Position.Y - names.Position.Y - people.Position.Y - 14 };
        float turn = Input.GetAxis(keys.LookLeft, keys.LookRight);
        float tilt = Input.GetAxis(keys.LookUp, keys.LookDown);
        float near = Input.GetConnectedJoypads().Select(pad => Input.GetJoyAxis(pad, JoyAxis.TriggerRight) - Input.GetJoyAxis(pad, JoyAxis.TriggerLeft)).DefaultIfEmpty().MaxBy(MathF.Abs);
        Stage.Turn(turn * step * 3);
        Stage.Raise(tilt * step * -0.9f);

        if (MathF.Abs(near) > 0.15f)
        {
            Stage.Approach(near * step * 1.2f);
        }

        Arrive();
        Listen();
    }

    /// <inheritdoc />
    public override void _UnhandledInput(InputEvent @event)
    {
        int step = @event.IsActionPressed(keys.PageOn) ? 1 : @event.IsActionPressed(keys.PageBack) ? -1 : 0;

        if (step != 0)
        {
            Choose(chosen + step);
            GetViewport().SetInputAsHandled();
        }
        else if (@event.IsActionPressed("ui_cancel"))
        {
            bench.Sounds.Play(Noise.UiBack);
            Left?.Invoke();
            GetViewport().SetInputAsHandled();
        }
    }

    /// <inheritdoc />
    public override void _GuiInput(InputEvent @event)
    {
        switch (@event)
        {
            case InputEventMouseMotion motion when motion.ButtonMask != 0:
                Stage.Turn(motion.ScreenRelative.X * 0.0085f);
                Stage.Raise(motion.ScreenRelative.Y * 0.0015f);
                break;

            case InputEventMouseButton { Pressed: true, ButtonIndex: MouseButton.WheelUp }:
                Stage.Approach(0.12f);
                break;

            case InputEventMouseButton { Pressed: true, ButtonIndex: MouseButton.WheelDown }:
                Stage.Approach(-0.12f);
                break;
        }
    }

    // Whoever was called up steps in as soon as their model has been read.
    private void Arrive()
    {
        if (!isAwaited || !figures.IsReady(cast[chosen].Id) || (cast[chosen].Id == CastId.Sigrun && !figures.IsReady(CastId.Tiger)))
        {
            return;
        }

        isAwaited = false;
        CastMember member = cast[chosen];
        Stage.Show(member.Id, member.IsHero ? look : null, member.Accent);
        Stage.Reset();
        List(member);
        Stage.Shown!.Motion.Repeat("Idle", 0);
        Perform("Idle");
    }

    // The movements made for this body come first, then those that everybody of their kind shares.
    private void List(CastMember member)
    {
        bench.Clear(actList);
        buttons.Clear();
        Figure figure = Stage.Shown!;
        string[] order = ["Idle", "Ready", "Walk", "Run", "Sprint", "Talk", "Greet", "Charm", "Strike", "Cheer"];
        IEnumerable<string> known = figure.Own.Concat(member.Shared).Where(figure.Motion.Knows).Distinct().OrderBy(clip => Array.IndexOf(order, clip) is >= 0 and int place ? place : order.Length);

        foreach (string clip in known.Prepend("Idle").Distinct())
        {
            Button button = bench.Plate(clips.Title(clip), () => Perform(clip), 296, 46);
            button.ToggleMode = true;
            button.AddThemeFontSizeOverride("font_size", 20);
            actList.AddChild(button);
            buttons.Add((clip, button));
        }

        acts.ScrollVertical = 0;
        Mark();
    }

    private void Reveal()
    {
        if (chosen >= 0)
        {
            people.EnsureControlVisible(lines[chosen]);
        }
    }

    private void Mark()
    {
        foreach ((string clip, Button button) in buttons)
        {
            button.SetPressedNoSignal(clip == playing);
        }

        Lead();
    }

    // To the side lie the movements. The engine would go to a wider name instead, and call up somebody else.
    private void Lead()
    {
        Button? now = buttons.Find(button => button.Clip == playing).Button ?? buttons.FirstOrDefault().Button;
        NodePath aside = now?.GetPath() ?? "";

        foreach (MenuLine line in lines)
        {
            line.FocusNeighborRight = aside;
            line.FocusNeighborLeft = line.GetPath();
        }

        NodePath home = lines[chosen].GetPath();
        buttons.ForEach(button => button.Button.FocusNeighborLeft = home);
        switches.ForEach(button => button.FocusNeighborLeft = home);
    }

    // Blows are heard here as well.
    private void Listen()
    {
        if (Stage.Shown is not { } figure || figure.Motion.Act is not { } act)
        {
            actBefore = 0;
            return;
        }

        float now = figure.Motion.ActTime;

        foreach ((float time, Noise noise) in cues.Of(figure.Member.Id, act))
        {
            if (actBefore <= time && now > time)
            {
                bench.Sounds.Play(noise);
            }
        }

        actBefore = now;
    }

    private Button Switch(string text, Action<bool> set)
    {
        Button button = bench.Plate(text, () => { }, 296, 46);
        button.ToggleMode = true;
        button.AddThemeFontSizeOverride("font_size", 20);
        button.Toggled += isOn => set(isOn);
        return button;
    }
}
