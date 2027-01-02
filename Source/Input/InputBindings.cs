namespace Markwardt.MaximumMight;

/// <summary>The names of the game's input actions and the keys and buttons they are on.</summary>
internal interface IInputBindings
{
    /// <summary>The player has changed over from keys to a gamepad or back.</summary>
    event Action? Switched;

    /// <summary>Go to the left.</summary>
    StringName MoveLeft { get; }

    /// <summary>Go to the right.</summary>
    StringName MoveRight { get; }

    /// <summary>Go away from the camera.</summary>
    StringName MoveForward { get; }

    /// <summary>Go toward the camera.</summary>
    StringName MoveBack { get; }

    /// <summary>Turn the camera to the left.</summary>
    StringName LookLeft { get; }

    /// <summary>Turn the camera to the right.</summary>
    StringName LookRight { get; }

    /// <summary>Tilt the camera up.</summary>
    StringName LookUp { get; }

    /// <summary>Tilt the camera down.</summary>
    StringName LookDown { get; }

    /// <summary>The light attack.</summary>
    StringName Light { get; }

    /// <summary>The heavy attack.</summary>
    StringName Heavy { get; }

    /// <summary>Hold the sword up as a guard.</summary>
    StringName Block { get; }

    /// <summary>Jump.</summary>
    StringName Jump { get; }

    /// <summary>Dodge.</summary>
    StringName Dodge { get; }

    /// <summary>Sprint while held. A gamepad has it on the button that dodges: a tap rolls, and going on holding it sprints.</summary>
    StringName Sprint { get; }

    /// <summary>Do what there is to do here: open, take, rest.</summary>
    StringName Act { get; }

    /// <summary>Lock on to an enemy, or let go of it.</summary>
    StringName Lock { get; }

    /// <summary>Change over between jogging and walking, on a keyboard. A stick does it by how far it is pushed.</summary>
    StringName Walk { get; }

    /// <summary>Open the pause menu.</summary>
    StringName Pause { get; }

    /// <summary>Go on in a talk, or hold to leave a scene.</summary>
    StringName Next { get; }

    /// <summary>Turn to the page before, in a menu that has several.</summary>
    StringName PageBack { get; }

    /// <summary>Turn to the next page.</summary>
    StringName PageOn { get; }

    /// <summary>What the player can put on other keys and buttons, in the order it is listed.</summary>
    IReadOnlyList<Rebindable> Rebindables { get; }

    /// <summary>What the player has put on other keys and buttons, as text that can be kept. Empty when everything is as it came. What cannot be read of it is left out.</summary>
    string Overrides { get; set; }

    /// <summary>Whether the player last used a gamepad, so that hints name its buttons.</summary>
    bool IsPad { get; }

    /// <summary>Makes the actions known to the engine, and lets the keys the hero is walked with move the cursor of menus as the arrows do. Doing so twice changes nothing.</summary>
    void Install();

    /// <summary>Names what an action is on.</summary>
    /// <param name="action">The action.</param>
    /// <param name="isPad">Whether the gamepad's buttons are asked for rather than keys and mouse buttons.</param>
    /// <returns>The keys or buttons, or "none".</returns>
    string Label(StringName action, bool isPad);

    /// <summary>Names the first key or button an action is on, on whatever the player uses now.</summary>
    /// <param name="action">The action.</param>
    /// <returns>A short name, as it is printed on a key.</returns>
    string Cap(StringName action);

    /// <summary>Whether an input can be given to an action. Those that the menus and the game itself need cannot.</summary>
    /// <param name="input">The key or button.</param>
    /// <returns>Whether it can.</returns>
    bool CanBind(InputEvent input);

    /// <summary>Puts an action on a key or button, in place of all it was on of the same kind. Whatever else was on it loses it, and takes over what the action had when nothing is left to it.</summary>
    /// <param name="action">One of <see cref="Rebindables"/>.</param>
    /// <param name="input">A key or mouse button, or a gamepad button or trigger.</param>
    void Rebind(StringName action, InputEvent input);

    /// <summary>Takes note of what the player uses.</summary>
    /// <param name="input">Something the player did.</param>
    void Notice(InputEvent input);

    /// <summary>Lets the gamepad vibrate for a moment, if that is what the player uses.</summary>
    /// <param name="strength">How hard, where one is a lot.</param>
    void Rumble(float strength);
}

/// <inheritdoc cref="IInputBindings" />
internal sealed class InputBindings : IInputBindings
{
    private readonly Dictionary<(string Action, bool IsPad), List<InputEvent>> changed = [];
    private readonly List<(StringName Action, InputEvent Key)> steering = [];
    private readonly float deadZone = 0.22f;
    private readonly int everyPad = -1;
    private readonly int beyondLatin = 0x250;
    private int lastPad;
    private readonly Dictionary<MouseButton, string> clicks = new()
    {
        [MouseButton.Left] = "Left mouse",
        [MouseButton.Right] = "Right mouse",
        [MouseButton.Middle] = "Middle mouse",
        [MouseButton.WheelUp] = "Wheel up",
        [MouseButton.WheelDown] = "Wheel down",
        [MouseButton.Xbutton1] = "Mouse 4",
        [MouseButton.Xbutton2] = "Mouse 5"
    };
    private readonly Dictionary<JoyButton, string> buttons = new()
    {
        [JoyButton.A] = "A",
        [JoyButton.B] = "B",
        [JoyButton.X] = "X",
        [JoyButton.Y] = "Y",
        [JoyButton.Back] = "View",
        [JoyButton.Start] = "Menu",
        [JoyButton.LeftStick] = "L3",
        [JoyButton.RightStick] = "R3",
        [JoyButton.LeftShoulder] = "LB",
        [JoyButton.RightShoulder] = "RB",
        [JoyButton.DpadUp] = "D-pad up",
        [JoyButton.DpadDown] = "D-pad down",
        [JoyButton.DpadLeft] = "D-pad left",
        [JoyButton.DpadRight] = "D-pad right"
    };

    /// <inheritdoc />
    public event Action? Switched;

    /// <inheritdoc />
    public StringName MoveLeft { get; } = "move_left";

    /// <inheritdoc />
    public StringName MoveRight { get; } = "move_right";

    /// <inheritdoc />
    public StringName MoveForward { get; } = "move_forward";

    /// <inheritdoc />
    public StringName MoveBack { get; } = "move_back";

    /// <inheritdoc />
    public StringName LookLeft { get; } = "look_left";

    /// <inheritdoc />
    public StringName LookRight { get; } = "look_right";

    /// <inheritdoc />
    public StringName LookUp { get; } = "look_up";

    /// <inheritdoc />
    public StringName LookDown { get; } = "look_down";

    /// <inheritdoc />
    public StringName Light { get; } = "attack_light";

    /// <inheritdoc />
    public StringName Heavy { get; } = "attack_heavy";

    /// <inheritdoc />
    public StringName Block { get; } = "block";

    /// <inheritdoc />
    public StringName Jump { get; } = "jump";

    /// <inheritdoc />
    public StringName Dodge { get; } = "dodge";

    /// <inheritdoc />
    public StringName Sprint { get; } = "sprint";

    /// <inheritdoc />
    public StringName Act { get; } = "act";

    /// <inheritdoc />
    public StringName Lock { get; } = "lock_on";

    /// <inheritdoc />
    public StringName Walk { get; } = "walk";

    /// <inheritdoc />
    public StringName Pause { get; } = "pause";

    /// <inheritdoc />
    public StringName Next { get; } = "next";

    /// <inheritdoc />
    public StringName PageBack { get; } = "page_back";

    /// <inheritdoc />
    public StringName PageOn { get; } = "page_on";

    /// <inheritdoc />
    public bool IsPad { get; private set; }

    /// <inheritdoc />
    public IReadOnlyList<Rebindable> Rebindables => field ??=
    [
        new(MoveForward, "Move forward", false),
        new(MoveBack, "Move back", false),
        new(MoveLeft, "Move left", false),
        new(MoveRight, "Move right", false),
        new(Walk, "Walk or jog", false),
        new(Sprint, "Hold to sprint", false),
        new(Jump, "Jump"),
        new(Dodge, "Dodge"),
        new(Light, "Light attack"),
        new(Heavy, "Heavy attack"),
        new(Block, "Block"),
        new(Act, "Act: open, take, rest"),
        new(Lock, "Lock on")
    ];

    /// <inheritdoc />
    public string Overrides
    {
        get => string.Join(';', changed.OrderBy(entry => entry.Key.Action, StringComparer.Ordinal).ThenBy(entry => entry.Key.IsPad).Select(entry => $"{entry.Key.Action}/{(entry.Key.IsPad ? 'p' : 'b')}={string.Join('+', entry.Value.Select(Code))}"));
        set
        {
            changed.Clear();

            foreach (string entry in value.Split(';', StringSplitOptions.RemoveEmptyEntries))
            {
                string[] parts = entry.Split('=');
                string[] place = parts[0].Split('/');

                if (parts.Length == 2 && place is [string action, "b" or "p"] && Rebindables.Any(rebindable => rebindable.Action == action && (rebindable.HasPad || place[1] == "b")))
                {
                    bool isPad = place[1] == "p";
                    InputEvent[] inputs = [.. parts[1].Split('+', StringSplitOptions.RemoveEmptyEntries).Select(Read).OfType<InputEvent>().Where(input => IsPadInput(input) == isPad && CanBind(input))];

                    // What cannot be read keeps its usual key, rather than none at all.
                    if (inputs.Length > 0 || parts[1].Length == 0)
                    {
                        changed[(action, isPad)] = [.. inputs];
                    }
                }
            }

            foreach (Rebindable rebindable in Rebindables)
            {
                Put(rebindable.Action);
            }
        }
    }

    /// <inheritdoc />
    public void Install()
    {
        foreach ((StringName action, InputEvent[] events) in Usual())
        {
            if (!InputMap.HasAction(action))
            {
                InputMap.AddAction(action, deadZone);
                Array.ForEach(events, input => InputMap.ActionAddEvent(action, input));
            }
        }

        foreach (Rebindable rebindable in Rebindables)
        {
            Put(rebindable.Action);
        }

        // The engine moves the cursor of its menus with a gamepad, but binds no button to choose or to go back.
        Lend("ui_accept", Pad(JoyButton.A));
        Lend("ui_cancel", Pad(JoyButton.B));
        Steer();
    }

    /// <inheritdoc />
    public string Label(StringName action, bool isPad)
    {
        string[] names = [.. Held(action, isPad).Select(NameOf).Distinct()];
        return names.Length > 0 ? string.Join(", ", names) : "none";
    }

    /// <inheritdoc />
    public string Cap(StringName action)
        => Held(action, IsPad) is [InputEvent first, ..] ? NameOf(first) : IsPad && StickOf(action) is { } stick ? stick.Axis is JoyAxis.LeftX or JoyAxis.LeftY ? "LS" : "RS" : "none";

    /// <inheritdoc />
    public bool CanBind(InputEvent input)
        => input switch
        {
            InputEventKey key => key.PhysicalKeycode is not (Godot.Key.None or Godot.Key.Escape or Godot.Key.Enter or Godot.Key.KpEnter),
            InputEventMouseButton click => click.ButtonIndex != MouseButton.None,
            InputEventJoypadButton button => button.ButtonIndex is not (JoyButton.Start or JoyButton.Guide or JoyButton.Invalid),
            InputEventJoypadMotion motion => motion.Axis is JoyAxis.TriggerLeft or JoyAxis.TriggerRight,
            _ => false
        };

    /// <inheritdoc />
    public void Rebind(StringName action, InputEvent input)
    {
        if (!CanBind(input) || Read(Code(input)) is not { } given)
        {
            return;
        }

        bool isPad = IsPadInput(given);
        List<InputEvent> had = Held(action, isPad);

        foreach (Rebindable other in Rebindables.Where(rebindable => rebindable.Action != action && (rebindable.HasPad || !isPad)))
        {
            List<InputEvent> theirs = Held(other.Action, isPad);

            if (theirs.RemoveAll(held => Code(held) == Code(given)) > 0)
            {
                changed[(other.Action.ToString(), isPad)] = theirs.Count > 0 ? theirs : [.. had.Where(held => Code(held) != Code(given))];
                Put(other.Action);
            }
        }

        changed[(action.ToString(), isPad)] = [given];
        Put(action);
    }

    /// <inheritdoc />
    public void Notice(InputEvent input)
    {
        bool isPad = input switch
        {
            InputEventJoypadButton => true,
            InputEventJoypadMotion { AxisValue: > 0.5f or < -0.5f } => true,
            InputEventKey or InputEventMouseButton => false,
            _ => IsPad
        };

        lastPad = isPad && input is InputEventJoypadButton or InputEventJoypadMotion ? input.Device : lastPad;

        if (isPad != IsPad)
        {
            IsPad = isPad;
            Switched?.Invoke();
        }
    }

    /// <inheritdoc />
    public void Rumble(float strength)
    {
        if (IsPad && strength > 0.05f)
        {
            // The light motor tells of everything, the heavy one only of what is hard.
            Input.StartJoyVibration(lastPad, Math.Clamp(strength * 0.7f, 0, 1), Math.Clamp((strength - 0.2f) * 0.9f, 0, 1), 0.1f + (MathF.Min(strength, 1.6f) * 0.2f));
        }
    }

    // The keys and buttons every action starts out on.
    private IEnumerable<(StringName Action, InputEvent[] Events)> Usual()
    {
        yield return (MoveLeft, [Key(Godot.Key.A), Axis(JoyAxis.LeftX, -1)]);
        yield return (MoveRight, [Key(Godot.Key.D), Axis(JoyAxis.LeftX, 1)]);
        yield return (MoveForward, [Key(Godot.Key.W), Axis(JoyAxis.LeftY, -1)]);
        yield return (MoveBack, [Key(Godot.Key.S), Axis(JoyAxis.LeftY, 1)]);
        yield return (LookLeft, [Axis(JoyAxis.RightX, -1)]);
        yield return (LookRight, [Axis(JoyAxis.RightX, 1)]);
        yield return (LookUp, [Axis(JoyAxis.RightY, -1)]);
        yield return (LookDown, [Axis(JoyAxis.RightY, 1)]);
        yield return (Light, [Mouse(MouseButton.Left), Pad(JoyButton.X)]);
        yield return (Heavy, [Key(Godot.Key.F), Mouse(MouseButton.Xbutton1), Pad(JoyButton.Y)]);
        yield return (Block, [Mouse(MouseButton.Right), Pad(JoyButton.LeftShoulder)]);
        yield return (Jump, [Key(Godot.Key.Space), Pad(JoyButton.A)]);
        yield return (Dodge, [Key(Godot.Key.Alt), Pad(JoyButton.B)]);
        yield return (Sprint, [Key(Godot.Key.Shift)]);
        yield return (Act, [Key(Godot.Key.E), Axis(JoyAxis.TriggerRight, 1)]);
        yield return (Lock, [Key(Godot.Key.Tab), Mouse(MouseButton.Middle), Pad(JoyButton.RightStick)]);
        yield return (Walk, [Key(Godot.Key.C)]);
        yield return (Pause, [Key(Godot.Key.Escape), Pad(JoyButton.Start)]);
        yield return (Next, [Key(Godot.Key.Space), Key(Godot.Key.Enter), Key(Godot.Key.E), Mouse(MouseButton.Left), Pad(JoyButton.A), Pad(JoyButton.X)]);
        yield return (PageBack, [Key(Godot.Key.Q), Pad(JoyButton.LeftShoulder)]);
        yield return (PageOn, [Key(Godot.Key.E), Pad(JoyButton.RightShoulder)]);
    }

    // What an action is on, of one of the two kinds: what the player put there, or else what it started out on. Sticks are left out. On a gamepad, sprinting goes wherever dodging does.
    private List<InputEvent> Held(StringName action, bool isPad)
        => isPad && action == Sprint ? Held(Dodge, true) : changed.TryGetValue((action.ToString(), isPad), out List<InputEvent>? mine)
            ? [.. mine]
            : [.. Usual().Where(usual => usual.Action == action).SelectMany(usual => usual.Events).Where(input => IsPadInput(input) == isPad && !IsStick(input))];

    private InputEventJoypadMotion? StickOf(StringName action)
        => Usual().Where(usual => usual.Action == action).SelectMany(usual => usual.Events).Where(IsStick).OfType<InputEventJoypadMotion>().FirstOrDefault();

    private bool IsStick(InputEvent input)
        => input is InputEventJoypadMotion motion && motion.Axis is not (JoyAxis.TriggerLeft or JoyAxis.TriggerRight);

    // Tells the engine what a rebindable action is on now. The sticks stay on what they steer.
    private void Put(StringName action)
    {
        if (!InputMap.HasAction(action))
        {
            return;
        }

        InputMap.ActionEraseEvents(action);
        IEnumerable<InputEvent> sticks = Usual().Where(usual => usual.Action == action).SelectMany(usual => usual.Events).Where(IsStick);

        foreach (InputEvent input in Held(action, false).Concat(Held(action, true)).Concat(sticks))
        {
            InputMap.ActionAddEvent(action, input);
        }

        if (action == Dodge)
        {
            Put(Sprint);
        }

        Steer();
    }

    // Gives the directions of the engine's menus the keys that movement is on now, and takes back those they had from here before.
    private void Steer()
    {
        foreach ((StringName action, InputEvent key) in steering)
        {
            InputMap.ActionEraseEvent(action, key);
        }

        steering.Clear();
        StringName[] pages = [PageBack, PageOn];

        foreach ((StringName walk, StringName step) in new (StringName, StringName)[] { (MoveLeft, "ui_left"), (MoveRight, "ui_right"), (MoveForward, "ui_up"), (MoveBack, "ui_down") })
        {
            // A key that turns the pages of a menu keeps doing that.
            foreach (InputEvent key in Held(walk, false).Where(input => input is InputEventKey && !pages.Any(page => InputMap.HasAction(page) && InputMap.ActionHasEvent(page, input))))
            {
                if (!InputMap.ActionHasEvent(step, key))
                {
                    InputMap.ActionAddEvent(step, key);
                    steering.Add((step, key));
                }
            }
        }
    }

    private string NameOf(InputEvent input)
        => input switch
        {
            InputEventKey key => KeyName(key.PhysicalKeycode),
            InputEventMouseButton click => clicks.TryGetValue(click.ButtonIndex, out string? name) ? name : $"Mouse {(int)click.ButtonIndex}",
            InputEventJoypadButton button => buttons.TryGetValue(button.ButtonIndex, out string? name) ? name : $"Button {(int)button.ButtonIndex}",
            InputEventJoypadMotion motion => motion.Axis == JoyAxis.TriggerLeft ? "LT" : "RT",
            _ => "none"
        };

    // Keys are bound by where they are and named by what is printed on them in the player's layout. The engine has words for signs, which are on no key.
    private string KeyName(Key physical)
    {
        bool isBlind = DisplayServer.GetName() == "headless";
        Key label = isBlind ? physical : DisplayServer.KeyboardGetLabelFromPhysical(physical);

        // Keys with letters that are not Latin have Latin ones beside them, which the font is sure to know.
        Key printed = isBlind || (int)label < beyondLatin || label >= Godot.Key.Special ? label : DisplayServer.KeyboardGetKeycodeFromPhysical(physical);
        return printed is > Godot.Key.Space and < Godot.Key.Special ? char.ConvertFromUtf32((int)printed) : OS.GetKeycodeString(printed);
    }

    private bool IsPadInput(InputEvent input)
        => input is InputEventJoypadButton or InputEventJoypadMotion;

    // The text a key or button is kept as.
    private string Code(InputEvent input)
        => input switch
        {
            InputEventKey key => $"k{(long)key.PhysicalKeycode}",
            InputEventMouseButton click => $"m{(long)click.ButtonIndex}",
            InputEventJoypadButton button => $"p{(long)button.ButtonIndex}",
            InputEventJoypadMotion motion => $"a{(long)motion.Axis}",
            _ => ""
        };

    private InputEvent? Read(string code)
        => code.Length > 1 && long.TryParse(code.AsSpan(1), NumberStyles.None, CultureInfo.InvariantCulture, out long number)
            ? code[0] switch
            {
                'k' => Key((Key)number),
                'm' => Mouse((MouseButton)number),
                'p' => Pad((JoyButton)number),
                'a' => Axis((JoyAxis)number, 1),
                _ => null
            }
            : null;

    private void Lend(StringName action, InputEvent input)
    {
        if (!InputMap.ActionHasEvent(action, input))
        {
            InputMap.ActionAddEvent(action, input);
        }
    }

    private InputEventKey Key(Key key)
        => new() { PhysicalKeycode = key };

    private InputEventMouseButton Mouse(MouseButton button)
        => new() { ButtonIndex = button };

    private InputEventJoypadButton Pad(JoyButton button)
        => new() { ButtonIndex = button, Device = everyPad };

    private InputEventJoypadMotion Axis(JoyAxis axis, float value)
        => new() { Axis = axis, AxisValue = value, Device = everyPad };
}
