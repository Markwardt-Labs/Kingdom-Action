namespace Markwardt.MaximumMight;

/// <summary>Tests the keys and buttons.</summary>
/// <param name="testScene">The scene the tests run in.</param>
internal sealed class InputBindingsTests(Node testScene) : TestClass(testScene)
{
    private InputBindings keys = new();

    /// <summary>Begins with the keys the game comes with.</summary>
    [Setup]
    public void Setup()
    {
        keys = new InputBindings();
        keys.Install();
        keys.Overrides = "";
    }

    /// <summary>Leaves the keys as they were found.</summary>
    [Cleanup]
    public void Cleanup()
        => keys.Overrides = "";

    /// <summary>Everything a player can do can be done with a keyboard and with a gamepad, and says on what.</summary>
    [Test]
    public void HasKeysAndButtonsForEverything()
    {
        foreach (Rebindable what in keys.Rebindables)
        {
            InputMap.HasAction(what.Action).ShouldBeTrue();
            keys.Label(what.Action, false).ShouldNotBe("none", what.Action.ToString());
        }

        foreach (StringName action in new[] { keys.Light, keys.Heavy, keys.Block, keys.Jump, keys.Dodge, keys.Act, keys.Lock, keys.Pause, keys.Next })
        {
            keys.Label(action, true).ShouldNotBe("none", action.ToString());
        }
    }

    /// <summary>A key that is given to something new is taken from what had it, which gets the old key in return.</summary>
    [Test]
    public void SwapsKeys()
    {
        string jump = keys.Label(keys.Jump, false);
        string act = keys.Label(keys.Act, false);
        InputEvent was = InputMap.ActionGetEvents(keys.Act).First(input => input is InputEventKey);
        keys.Rebind(keys.Jump, was);
        keys.Label(keys.Jump, false).ShouldBe(act);
        keys.Label(keys.Act, false).ShouldBe(jump);
    }

    /// <summary>Keys have one for sprinting and one for dodging. On a gamepad both are on one button, also after it has been changed.</summary>
    [Test]
    public void SprintsWithTheButtonThatDodges()
    {
        keys.Label(keys.Sprint, false).ShouldBe("Shift");
        keys.Label(keys.Dodge, false).ShouldBe("Alt");
        keys.Label(keys.Walk, false).ShouldBe("C");
        keys.Label(keys.Sprint, true).ShouldBe(keys.Label(keys.Dodge, true));
        InputEventJoypadButton shoulder = new() { ButtonIndex = JoyButton.RightShoulder };
        keys.Rebind(keys.Dodge, shoulder);
        keys.Label(keys.Sprint, true).ShouldBe("RB");
        InputMap.ActionHasEvent(keys.Sprint, shoulder).ShouldBeTrue();
        keys.Label(keys.Sprint, false).ShouldBe("Shift");
    }

    /// <summary>What the player has changed survives being written down.</summary>
    [Test]
    public void KeepsChanges()
    {
        keys.Rebind(keys.Heavy, new InputEventKey { PhysicalKeycode = Key.G });
        string written = keys.Overrides;
        string label = keys.Label(keys.Heavy, false);
        keys.Overrides = "";
        keys.Label(keys.Heavy, false).ShouldNotBe(label);
        keys.Overrides = written;
        keys.Label(keys.Heavy, false).ShouldBe(label);
        keys.Overrides = "rubbish;;=";
        keys.Label(keys.Heavy, false).ShouldNotBe(label);
    }

    /// <summary>Hints follow whatever the player used last.</summary>
    [Test]
    public void NoticesTheGamepad()
    {
        int switches = 0;
        keys.Switched += () => switches++;
        keys.Notice(new InputEventJoypadButton { ButtonIndex = JoyButton.A, Pressed = true });
        keys.IsPad.ShouldBeTrue();
        keys.Notice(new InputEventJoypadButton { ButtonIndex = JoyButton.B, Pressed = true });
        keys.Notice(new InputEventKey { PhysicalKeycode = Key.W, Pressed = true });
        keys.IsPad.ShouldBeFalse();
        switches.ShouldBe(2);
    }
}
