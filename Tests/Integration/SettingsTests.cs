namespace Markwardt.MaximumMight;

/// <summary>Tests that everything in the settings can be set.</summary>
/// <param name="testScene">The scene the tests run in.</param>
internal sealed class SettingsTests(Node testScene) : TestClass(testScene)
{
    private readonly PropertyInfo[] kinds = [.. typeof(ISettingsStore).GetProperties()];
    private Playhouse house = null!;
    private SettingsPanel panel = null!;

    /// <summary>Opens the settings.</summary>
    [Setup]
    public void Setup()
    {
        house = new Playhouse();
        panel = new SettingsPanel(house.Kit, () => { });
        TestScene.AddChild(panel);
    }

    /// <summary>Closes them.</summary>
    [Cleanup]
    public void Cleanup()
        => panel.Free();

    /// <summary>Every slider and every choice changes one thing and nothing else, to both ends of its range, and a reset puts all of it back.</summary>
    [Test]
    public void ChangesOneThingEach()
    {
        object?[] usual = Values();
        HashSet<string> changed = [];

        foreach (SettingsTab tab in new[] { SettingsTab.Game, SettingsTab.Picture, SettingsTab.Sound })
        {
            panel.Open(tab);

            foreach (HSlider slider in Controls<HSlider>())
            {
                object?[] before = Values();
                double near = slider.Value == slider.MinValue ? slider.MaxValue : slider.MinValue;
                slider.Value = near;
                string what = Single(before);
                Read(what).ShouldBe((float)near, 0.001f);
                slider.Value = slider.MinValue + slider.MaxValue - near;
                Read(what).ShouldBe((float)slider.Value, 0.001f);
                before[Array.FindIndex(kinds, kind => kind.Name == what)] = null;
                changed.Add(what).ShouldBeTrue();
            }

            foreach (Chooser chooser in Controls<Chooser>())
            {
                object?[] before = Values();
                chooser.GrabFocus();
                chooser._GuiInput(new InputEventAction { Action = "ui_right", Pressed = true });
                changed.Add(Single(before)).ShouldBeTrue();
                chooser._GuiInput(new InputEventAction { Action = "ui_left", Pressed = true });
                Values().ShouldBe(before);
                chooser._GuiInput(new InputEventAction { Action = "ui_left", Pressed = true });
                Single(before);
            }
        }

        changed.Order().ShouldBe(kinds.Select(kind => kind.Name).Where(name => name != nameof(ISettingsStore.Bindings)).Order());
        panel.FindChildren("*", nameof(Button), true, false).OfType<Button>().Single(plate => plate.Text == "Reset to defaults").EmitSignal(BaseButton.SignalName.Pressed);
        Values().ShouldBe(usual);
    }

    /// <summary>The camera does what is set from the next frame on, and the shake can be switched off altogether.</summary>
    [Test]
    public async Task LeadsTheCamera()
    {
        Arena arena = new(TestScene, house, true);
        ChaseCamera camera = arena.World.Camera;
        PlayerPilot pilot = new(house.Keys, house.Settings);

        foreach (float field in new[] { 45f, 80 })
        {
            house.Settings.FieldOfView = field;
            await arena.Pass(0.1f);
            camera.Fov.ShouldBe(field, 0.01f);
        }

        house.Settings.MouseSpeed = 0.2f;
        Vector2 slow = Look();
        house.Settings.MouseSpeed = 3;
        Vector2 quick = Look();
        (quick.X / slow.X).ShouldBe(15, 0.1f);
        house.Settings.IsLookInverted = true;
        Vector2 flipped = Look();
        flipped.X.ShouldBe(quick.X, 0.001f);
        flipped.Y.ShouldBe(-quick.Y, 0.001f);
        house.Settings.CameraShake = 0;
        Jolt().ShouldBe(0);
        house.Settings.CameraShake = 1;
        Jolt().ShouldBeGreaterThan(0.005f);

        // Only whoever holds a gamepad feels it, and only as hard as they want to.
        int pad = 3;
        house.Keys.Notice(new InputEventKey { Keycode = Key.W });
        Jolt();
        Input.GetJoyVibrationStrength(pad).ShouldBe(Vector2.Zero);
        house.Keys.Notice(new InputEventJoypadButton { ButtonIndex = JoyButton.A, Device = pad });
        house.Settings.Vibration = 0;
        Jolt();
        Input.GetJoyVibrationStrength(pad).ShouldBe(Vector2.Zero);
        house.Settings.Vibration = 1;
        Jolt();
        Input.GetJoyVibrationStrength(pad).X.ShouldBeGreaterThan(0.3f);
        Input.StopJoyVibration(pad);
        house.Keys.Notice(new InputEventKey { Keycode = Key.W });
        arena.Close();

        Vector2 Look()
        {
            camera.Settle(0);
            float yaw = camera.Yaw;
            camera.Advance(0.001f);
            float pitch = camera.Rotation.X;
            pilot.Notice(new InputEventMouseMotion { ScreenRelative = new Vector2(20, 10) });
            pilot.Look(arena.World, 0.016f);
            camera.Advance(0.001f);
            return new Vector2(camera.Yaw - yaw, camera.Rotation.X - pitch);
        }

        float Jolt()
        {
            camera.Settle(0);
            camera.Advance(0.001f);
            Vector3 still = camera.Basis.X;
            camera.Shake(1.5f);
            float jolt = 0;

            for (int frame = 0; frame < 10; frame++)
            {
                camera.Advance(0.01f);
                jolt = MathF.Max(jolt, camera.Basis.X.DistanceTo(still));
            }

            camera.Advance(10);
            return jolt < 0.000001f ? 0 : jolt;
        }
    }

    private object?[] Values()
        => [.. kinds.Select(kind => kind.GetValue(house.Settings))];

    private float Read(string what)
        => (float)kinds.Single(kind => kind.Name == what).GetValue(house.Settings)!;

    private string Single(object?[] before)
    {
        object?[] now = Values();
        return kinds.Where((_, index) => !Equals(before[index], now[index])).ShouldHaveSingleItem().Name;
    }

    private IEnumerable<T> Controls<T>()
        where T : Control
        => [.. panel.FindChildren("*", "Control", true, false).OfType<T>().Where(each => !each.IsQueuedForDeletion())];
}
