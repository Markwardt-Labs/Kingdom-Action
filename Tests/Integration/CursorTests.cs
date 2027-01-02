namespace Markwardt.MaximumMight;

/// <summary>Tests that the menus can be used with a gamepad, a mouse and the keys, by what the engine is told when one is pressed.</summary>
/// <param name="testScene">The scene the tests run in.</param>
internal sealed class CursorTests(Node testScene) : TestClass(testScene)
{
    private Playhouse house = null!;

    private Viewport View => TestScene.GetViewport();

    /// <summary>Opens the house with the usual keys.</summary>
    [Setup]
    public void Setup()
    {
        house = new Playhouse();
        house.Keys.Install();
        house.Keys.Overrides = "";
    }

    /// <summary>One push of the stick goes one step, whatever number of events it comes in, and the next push another.</summary>
    [Test]
    public void StepsOncePerPush()
    {
        int chosen = 0;
        Chooser chooser = new(house.Kit.Bench, ["One", "Two", "Three", "Four"], 0, index => chosen = index);
        TestScene.AddChild(chooser);
        chooser.GrabFocus();
        Push(0.6f, 0.8f, 1, 0.9f, 0.3f, 0);
        chosen.ShouldBe(1);
        Push(0.7f, 1, 0);
        chosen.ShouldBe(2);
        Push(-0.7f, -1, 0);
        chosen.ShouldBe(1);
        chooser.Free();
        SwatchRow row = new(house.Kit.Bench, house.Kit.Palette.Hairs, 0);
        TestScene.AddChild(row);
        row.GrabFocus();
        Push(0.6f, 0.8f, 1, 0.9f, 0.3f, 0);
        row.Chosen.ShouldBe(1);
        row.Free();

        void Push(params float[] places)
            => Array.ForEach(places, place => View.PushInput(new InputEventJoypadMotion { Axis = JoyAxis.LeftX, AxisValue = place }));
    }

    /// <summary>What the keys have left looks no longer chosen, even if the mouse still rests on it.</summary>
    [Test]
    public void LightsUpOneThingOnly()
    {
        VBoxContainer menu = new() { Theme = house.Kit.Ui.Theme };
        TestScene.AddChild(menu);
        Button[] parts = [house.Kit.Bench.Line("One", () => { }), house.Kit.Bench.Plate("Two", () => { }), house.Kit.Bench.Line("Three", () => { })];
        Array.ForEach(parts, part => menu.AddChild(part));

        foreach (Button part in parts)
        {
            part.GrabFocus();
            part.GetThemeColor("font_hover_color").ShouldBe(part.GetThemeColor("font_focus_color"));
        }

        parts[0].GetThemeColor("font_hover_color").ShouldBe(parts[0].GetThemeColor("font_color"));
        parts[1].GetThemeColor("font_hover_color").ShouldBe(parts[1].GetThemeColor("font_color"));
        parts[1].GetThemeStylebox("hover").ShouldBe(parts[1].GetThemeStylebox("normal"));

        // What a click gives the cursor to shows it as well.
        parts[1].GrabFocus(true);
        parts[1].HasFocus(true).ShouldBeTrue();
        menu.Free();
    }

    /// <summary>From every name in the hall the cursor goes to the movements and back, and nobody else is called up on the way.</summary>
    [Test]
    public async Task ReachesTheMovements()
    {
        HallScreen hall = new(house.Kit, new HallStage(house.Kit), new HeroLook(), CastId.Soldier);
        TestScene.AddChild(hall);

        for (int index = 0; index < house.Kit.Figures.Present.Count; index += 4)
        {
            hall.Choose(index);
            (await house.Until(TestScene, () => hall.Stage.Shown?.Member == hall.Member, 30)).ShouldBeTrue();
            CastMember member = hall.Member;
            Control name = View.GuiGetFocusOwner();
            Act("ui_right");
            View.GuiGetFocusOwner().ShouldBeOfType<Button>(member.Name);
            hall.Member.ShouldBe(member);
            Act("ui_left");
            View.GuiGetFocusOwner().ShouldBe(name);
            hall.Member.ShouldBe(member);
        }

        hall.Free();
    }

    /// <summary>Whoever is called up in the hall can be seen in the list, also when the words about them leave less room for it.</summary>
    [Test]
    public async Task ShowsWhoIsCalledUp()
    {
        HallScreen hall = new(house.Kit, new HallStage(house.Kit), new HeroLook(), CastId.Soldier);
        SubViewport view = new() { Size = new Vector2I(1600, 900) };
        view.AddChild(hall);
        TestScene.AddChild(view);
        List<string> hidden = [];

        for (int index = 0; index < house.Kit.Figures.Present.Count; index++)
        {
            hall.Choose(index);
            await house.Until(TestScene, () => false, 0.1f);
            Control name = view.GuiGetFocusOwner();
            Rect2 line = name.GetGlobalRect();
            Rect2 list = name.GetParent().GetParent<ScrollContainer>().GetGlobalRect();

            if (line.Position.Y < list.Position.Y - 1 || line.End.Y > list.End.Y + 1)
            {
                hidden.Add(hall.Member.Name);
            }
        }

        view.Free();
        hidden.ShouldBeEmpty();
    }

    /// <summary>In the maker of the hero, down leads from the name over the colors and the difficulty to the way on, and whoever comes back to the name can write.</summary>
    [Test]
    public async Task LeadsThroughTheCreator()
    {
        Veil veil = new();
        TestScene.AddChild(veil);
        GameScreen camp = new(house.Kit, veil, null, house.At(StoryPoint.Fall), isWaiting: true);
        TestScene.AddChild(camp);
        Vigil vigil = new(house.Kit, camp.Session.World);
        camp.AddChild(vigil);
        CreatorScreen creator = new(house.Kit, vigil);
        TestScene.AddChild(creator);
        await house.Until(TestScene, () => false, 0.1f);
        Write(Key.B);
        creator.HasName.ShouldBeTrue();
        Press(Key.Down);
        View.GuiGetFocusOwner().ShouldBeOfType<SwatchRow>();
        Press(Key.Up);
        LineEdit name = View.GuiGetFocusOwner().ShouldBeOfType<LineEdit>();
        await house.Until(TestScene, () => false, 0.1f);
        Write(Key.O);
        name.Text.Length.ShouldBe(2);

        for (int step = 0; step < 5; step++)
        {
            Press(Key.Down);
        }

        View.GuiGetFocusOwner().ShouldBeOfType<Button>().Text.ShouldBe("Begin");
        Press(Key.Up);
        View.GuiGetFocusOwner().ShouldBeOfType<Button>().Text.ShouldBe("Knight");
        creator.Free();
        TestScene.RemoveChild(camp);
        camp.QueueFree();
        veil.QueueFree();

        void Press(Key key)
            => View.PushInput(new InputEventKey { PhysicalKeycode = key, Keycode = key, Pressed = true });

        void Write(Key key)
            => View.PushInput(new InputEventKey { PhysicalKeycode = key, Keycode = key, Unicode = (long)key, Pressed = true });
    }

    /// <summary>While the button of a gamepad is held the cursor goes on by itself.</summary>
    [Test]
    public async Task GoesOnWhileHeld()
    {
        VBoxContainer list = new();
        TestScene.AddChild(list);
        Button[] lines = [.. Enumerable.Range(0, 12).Select(index => new Button { Text = $"{index}" })];
        Array.ForEach(lines, line => list.AddChild(line));
        CursorRepeat repeat = new(house.Keys);
        TestScene.AddChild(repeat);
        lines[0].GrabFocus();
        house.Keys.Notice(new InputEventJoypadButton { ButtonIndex = JoyButton.DpadDown, Pressed = true });
        Input.ActionPress("ui_down");
        await house.Until(TestScene, () => false, 0.2f);
        lines[0].HasFocus().ShouldBeTrue();
        (await house.Until(TestScene, () => lines[4].HasFocus(), 3)).ShouldBeTrue();
        Input.ActionRelease("ui_down");
        await house.Until(TestScene, () => false, 0.3f);
        Control there = View.GuiGetFocusOwner();
        await house.Until(TestScene, () => false, 0.8f);
        View.GuiGetFocusOwner().ShouldBe(there);
        repeat.Free();
        list.Free();
    }

    /// <summary>Whoever clicks on something else while a button is waited for keeps what they had, and can go on.</summary>
    [Test]
    public void StopsWaitingForAButton()
    {
        SettingsPanel panel = new(house.Kit, () => { });
        TestScene.AddChild(panel);
        panel.Open(SettingsTab.Controls);
        string before = house.Keys.Label(house.Keys.Jump, true);
        Button plate = panel.FindChildren("*", nameof(Button), true, false).OfType<Button>().Last(button => button.Text == before);
        plate.EmitSignal(BaseButton.SignalName.Pressed);
        plate.Text.ShouldBe("Press a button");
        panel._Input(new InputEventMouseButton { ButtonIndex = MouseButton.Left, Pressed = true });
        plate.Text.ShouldBe(before);
        panel.Free();
    }

    /// <summary>The mouse takes the cursor along to a slider as well, so that never two things look chosen.</summary>
    [Test]
    public void TakesTheCursorToASlider()
    {
        SettingsPanel panel = new(house.Kit, () => { });
        TestScene.AddChild(panel);
        HSlider slider = panel.FindChildren("*", nameof(HSlider), true, false).OfType<HSlider>().First();
        slider.HasFocus().ShouldBeFalse();
        slider.EmitSignal(Control.SignalName.MouseEntered);
        slider.HasFocus().ShouldBeTrue();
        panel.Free();
    }

    /// <summary>A hint goes as soon as the player wants none.</summary>
    [Test]
    public async Task HushesHints()
    {
        house.Settings.HasHints = true;
        Arena arena = new(TestScene, house, false);
        HintPanel hints = new(house.Kit, arena.World);
        TestScene.AddChild(hints);
        hints.Explain("Move", house.Keys.MoveLeft);
        hints.Advance(1);
        hints.IsSeen.ShouldBeTrue();
        house.Settings.HasHints = false;
        hints.Advance(1);
        hints.IsSeen.ShouldBeFalse();
        int heard = house.Sounds.Heard.Count;
        hints.Explain("Jump", house.Keys.Jump);
        hints.Advance(1);
        hints.IsSeen.ShouldBeFalse();
        house.Sounds.Heard.Count.ShouldBe(heard);
        house.Settings.HasHints = true;
        hints.Advance(1);
        hints.IsSeen.ShouldBeTrue();
        hints.Explained.ShouldBe("Jump");
        hints.Free();
        await arena.Pass(0.1f);
        arena.Close();
    }

    /// <summary>What can be done with something is written at the thing, but never over the hero who stands before it.</summary>
    /// <returns>A task that ends with the test.</returns>
    [Test]
    public async Task KeepsOffersOffTheHero()
    {
        Arena arena = new(TestScene, house, true);
        Hero hero = arena.World.Hero;
        arena.World.Camera.Settle(hero.Yaw);
        await arena.Pass(0.5f);
        HintPanel hints = new(house.Kit, arena.World) { Size = TestScene.GetViewport().GetVisibleRect().Size };
        Camera3D lens = arena.World.Camera;
        Vector3 behind = hero.GlobalPosition + (hero.Ahead * 2) + new Vector3(0, 0.9f, 0);
        Vector3 beside = behind + new Vector3(2.5f, 0, 0);
        hints.Offer(behind, "Rest");
        hints.Advance(0.1f);
        Rect2 above = hints.Seat.ShouldNotBeNull();
        Vector2 head = lens.UnprojectPosition(hero.Figure.HeadPlace);
        hints.Offer(beside, "Open");
        hints.Advance(0.1f);
        hints.Advance(2);
        Vector2 free = hints.Seat.ShouldNotBeNull().GetCenter();
        Vector2 wanted = lens.UnprojectPosition(beside);
        hints.Free();
        arena.Close();
        above.End.Y.ShouldBeLessThan(head.Y);
        free.DistanceTo(wanted).ShouldBeLessThan(1);
    }

    /// <summary>A trigger or a key that is held through a scene is no new press when the scene is over, and it is one once it has been let go of.</summary>
    [Test]
    public void AsksForANewPressAfterAScene()
    {
        Arena arena = new(TestScene, house, true);
        PlayerPilot player = new(house.Keys, house.Settings);
        bool isFirst = Press(new InputEventJoypadMotion { Axis = JoyAxis.TriggerRight, AxisValue = 0.9f }).Act;
        player.Clear();
        bool isHeld = Press(new InputEventJoypadMotion { Axis = JoyAxis.TriggerRight, AxisValue = 0.8f }).Act;
        Press(new InputEventJoypadMotion { Axis = JoyAxis.TriggerRight, AxisValue = 0 });
        bool isNew = Press(new InputEventJoypadMotion { Axis = JoyAxis.TriggerRight, AxisValue = 0.9f }).Act;
        Press(new InputEventJoypadMotion { Axis = JoyAxis.TriggerRight, AxisValue = 0 });
        bool isJump = Press(new InputEventKey { PhysicalKeycode = Key.Space, Pressed = true }).Jump;
        player.Clear();
        bool isEcho = Press(new InputEventKey { PhysicalKeycode = Key.Space, Pressed = true, Echo = true }).Jump;
        Press(new InputEventKey { PhysicalKeycode = Key.Space });
        arena.Close();
        isFirst.ShouldBeTrue();
        isHeld.ShouldBeFalse();
        isNew.ShouldBeTrue();
        isJump.ShouldBeTrue();
        isEcho.ShouldBeFalse();

        Intent Press(InputEvent input)
        {
            Input.ParseInputEvent(input);
            Input.FlushBufferedEvents();
            player.Notice(input);
            return player.Read(arena.World);
        }
    }

    /// <summary>One stick for all ways to go is shown once, and a key that has to be pressed twice is shown twice.</summary>
    [Test]
    public void ShowsACombo()
    {
        Arena arena = new(TestScene, house, true);
        HintPanel hints = new(house.Kit, arena.World);
        house.Keys.Notice(new InputEventJoypadButton { ButtonIndex = JoyButton.A, Pressed = true });
        hints.Caps(house.Keys.MoveForward, house.Keys.MoveLeft, house.Keys.MoveBack, house.Keys.MoveRight).ShouldHaveSingleItem();
        hints.Caps(house.Keys.Light, house.Keys.Light, house.Keys.Heavy).ShouldBe([house.Keys.Cap(house.Keys.Light), house.Keys.Cap(house.Keys.Light), house.Keys.Cap(house.Keys.Heavy)]);
        hints.Free();
        arena.Close();
    }

    private void Act(string what)
        => View.PushInput(new InputEventAction { Action = what, Pressed = true });
}
