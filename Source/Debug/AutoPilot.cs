#if DEBUG
namespace Markwardt.MaximumMight;

/// <summary>Uses the game by itself and takes pictures of it, to look at everything without anybody playing.</summary>
/// <param name="screens">The screens of the game.</param>
/// <param name="options">What the command line asks for.</param>
/// <param name="script">What to do.</param>
internal sealed partial class AutoPilot(Screens screens, LaunchOptions options, string script) : Node
{
    private int shots;

    /// <inheritdoc />
    public override void _Ready()
    {
        ProcessMode = ProcessModeEnum.Always;
        DirAccess.MakeDirRecursiveAbsolute(options.Out);
        RenderingServer.ViewportSetMeasureRenderTime(GetViewport().GetViewportRid(), true);
        _ = Run();
    }

    private async Task Run()
    {
        try
        {
            await (script switch
            {
                "title" => Title(),
                "hall" => Hall(),
                "film" => Film(),
                "study" => Study(),
                "creator" => Creator(),
                "fight" => Fight(),
                "measure" => Measure(),
                "story" => Story(),
                "play" => Play(),
                "look" => Look(),
                "ways" => Ways(),
                _ => throw new ArgumentException($"There is no script {script}.")
            });
        }
        catch (Exception problem)
        {
            GD.PushError(problem.ToString());
        }

        GetTree().Quit();
    }

    private async Task Title()
    {
        screens.ShowTitle();
        TitleScreen title = await For<TitleScreen>();
        await Wait(options.Seconds ?? 3);
        Shoot("title");

        if (options.Only is not null)
        {
            return;
        }

        title.Choose("Settings");
        SettingsPanel settings = (SettingsPanel)title.Panel!;

        foreach (SettingsTab tab in Enum.GetValues<SettingsTab>())
        {
            settings.Open(tab);
            await Wait(0.3f);
            Shoot($"settings_{tab}");
        }

        Press("ui_cancel");
        await Wait(0.3f);
        title.Choose("Credits");
        await Wait(0.3f);
        Shoot("credits");
        Press("ui_cancel");
        await Wait(0.3f);

        if (screens.Kit.Campaigns.Latest is not null)
        {
            title.Choose("Load Campaign");
            await Wait(0.3f);
            Shoot("slots");
        }
    }

    private async Task Creator()
    {
        screens.ShowCreator(3);
        CreatorScreen creator = await For<CreatorScreen>();
        await Wait(1.5f);
        Shoot("creator_empty");
        creator.Write("Alden");
        creator.Choose(new HeroLook(6, 7, 6));
        await Wait(0.8f);
        Shoot("creator_dark");
        creator.Choose(new HeroLook(0, 4, 3));
        await Wait(0.8f);
        Shoot("creator_red");

        if (options.Seconds is not { } seconds)
        {
            return;
        }

        creator.Begin();

        for (float passed = 0; passed < seconds; passed += options.Every ?? 1.5f)
        {
            await Wait(options.Every ?? 1.5f);
            Shoot($"begun_{passed + (options.Every ?? 1.5f):00.0}");
        }
    }

    private async Task Hall()
    {
        screens.ShowHall();
        HallScreen hall = await For<HallScreen>();
        await Wait(1);

        for (int index = 0; index < screens.Kit.Figures.Present.Count; index++)
        {
            CastMember member = screens.Kit.Figures.Present[index];

            if (options.Only is { } only && !only.Split(',').Contains(member.File))
            {
                continue;
            }

            hall.Choose(index);

            while (hall.Stage.Shown?.Member != member)
            {
                await Frame();
            }

            await Wait(1.2f);
            Shoot($"hall_{member.File}");
            hall.Perform("Idle");
            hall.Stage.Approach(1);
            await Wait(1);
            Shoot($"hall_{member.File}_face");
            hall.Stage.Approach(-1);
            hall.Stage.Turn(2.6f);
            await Wait(1);
            Shoot($"hall_{member.File}_back");
            hall.Stage.Turn(-2.6f);

            foreach (string clip in hall.Movements.Where(_ => options.Seconds is not null).ToArray())
            {
                hall.Perform(clip);
                await Wait(options.Seconds!.Value);
                Shoot($"hall_{member.File}_{clip}");
            }
        }
    }

    // Every movement of everybody, as a few pictures each.
    private async Task Film()
    {
        screens.ShowHall();
        HallScreen hall = await For<HallScreen>();
        int count = 6;

        for (int index = 0; index < screens.Kit.Figures.Present.Count; index++)
        {
            CastMember member = screens.Kit.Figures.Present[index];

            if (options.Only is { } only && !only.Split(',').Contains(member.File))
            {
                continue;
            }

            hall.Choose(index);

            while (hall.Stage.Shown?.Member != member)
            {
                await Frame();
            }

            await Wait(1);
            Animator motion = hall.Stage.Shown.Motion;

            foreach (string clip in hall.Movements.Where(clip => options.Clips.Count == 0 || options.Clips.Contains(clip)).ToArray())
            {
                hall.Perform(clip);
                hall.Stage.Pace = 0.6f;
                float length = motion.LengthOf(clip);
                double passed = 0;

                for (int picture = 0; picture < count; picture++)
                {
                    float at = length * (picture + 0.5f) / count;

                    while (motion.Act == clip ? motion.ActTime < at : passed < at)
                    {
                        await Frame();
                        passed += GetProcessDeltaTime() * hall.Stage.Pace;
                    }

                    Shoot($"{member.File}_{clip}_{picture}");
                }
            }
        }
    }

    // Everybody without the menus, standing still in the middle of a movement, from all sides and close up.
    private async Task Study()
    {
        ClipBook clips = new();
        screens.ShowHall();
        HallScreen hall = await For<HallScreen>();
        hall.GetChildren().OfType<Control>().ToList().ForEach(part => part.Hide());
        Camera3D lens = new() { Fov = 28, Near = 0.05f, Far = 120 };
        hall.Stage.AddChild(lens);
        lens.MakeCurrent();

        foreach (string file in (options.Only ?? string.Join(',', screens.Kit.Figures.Present.Select(member => member.File))).Split(','))
        {
            int index = screens.Kit.Figures.Present.ToList().FindIndex(member => member.File == file);
            hall.Choose(index);

            while (hall.Stage.Shown?.Member.File != file)
            {
                await Frame();
            }

            Figure figure = hall.Stage.Shown;
            await Wait(1);

            foreach (string clip in options.Clips.Count == 0 ? ["Idle"] : options.Clips)
            {
                float length = figure.Motion.LengthOf(clip);
                figure.Arm(!clips.IsBare(clip));

                for (float at = options.Every ?? (length * 0.5f); at < length; at += options.Every ?? length)
                {
                    hall.Stage.Pace = 1;
                    figure.Motion.Perform(clip, 0.05f, holds: true, until: at);
                    await Wait(at + 0.4f);
                    hall.Stage.Pace = 0;

                    foreach ((string view, Vector3 way, Vector3 center, float wide) in Views(figure).Where(view => options.Views.Count == 0 || options.Views.Contains(view.Name)))
                    {
                        lens.Position = hall.Stage.ToLocal(center + (figure.GlobalBasis.Orthonormalized() * way.Normalized() * wide * 0.5f / MathF.Tan(Mathf.DegToRad(lens.Fov) * 0.5f)));
                        lens.LookAt(center);
                        await Frame();
                        await Frame();
                        Shoot($"{file}_{clip}_{at.ToString("0.0", CultureInfo.InvariantCulture)}_{view}", true);
                    }
                }
            }
        }
    }

    // The way from the middle of the picture to the camera, as seen by the body, the middle, and how much of the world is in it.
    private IEnumerable<(string Name, Vector3 Way, Vector3 Center, float Wide)> Views(Figure figure)
    {
        Vector3 middle = figure.GlobalPosition + (Vector3.Up * figure.Height * 0.5f);
        Vector3 head = figure.HeadPlace;
        Vector3 chest = figure.Joint("UpperChest").Origin;
        Vector3 knees = (figure.Joint("LeftLowerLeg").Origin + figure.Joint("RightLowerLeg").Origin) * 0.5f;
        return
        [
            ("front", new Vector3(0, 0.06f, 1), middle, figure.Height * 1.2f),
            ("quarter", new Vector3(0.62f, 0.06f, 1), middle, figure.Height * 1.2f),
            ("other", new Vector3(-0.45f, 0.06f, 1), middle, figure.Height * 1.2f),
            ("left", new Vector3(1, 0.06f, 0.1f), middle, figure.Height * 1.2f),
            ("right", new Vector3(-1, 0.06f, 0.1f), middle, figure.Height * 1.2f),
            ("back", new Vector3(0.3f, 0.1f, -1), middle, figure.Height * 1.2f),
            ("face", new Vector3(0, 0, 1), head, figure.Height * 0.25f),
            ("cheek", new Vector3(0.7f, 0.05f, 1), head, figure.Height * 0.25f),
            ("profile", new Vector3(1, 0, 0.05f), head, figure.Height * 0.25f),
            ("crown", new Vector3(-0.6f, 0.7f, -0.7f), head, figure.Height * 0.28f),
            ("chest", new Vector3(-0.35f, 0.1f, 1), chest, 0.95f),
            ("shoulders", new Vector3(0.6f, 0.4f, -1), chest, 0.95f),
            ("boots", new Vector3(0.5f, 0.15f, 1), knees, 0.95f),
            ("heels", new Vector3(-0.6f, 0.2f, -1), knees, 0.95f),
            ("sword", new Vector3(-1, 0.1f, 0.6f), figure.Joint("RightHand").Origin, 0.6f),
            ("hand", new Vector3(0.6f, 0.1f, 1), figure.Joint("LeftHand").Origin, 0.6f)
        ];
    }

    // A fight in the chamber of the Heartquake, without the story around it.
    private async Task Fight()
    {
        GameKit kit = screens.Kit;
        bool isChampion = options.Only != "soldier";
        CastId[] all = [CastId.Champion, CastId.Soldier, CastId.Rusher, CastId.Bearer, CastId.Thrower];
        kit.Figures.Order(all);

        while (kit.Figures.Progress() < 1)
        {
            await Frame();
        }

        Bot bot = new();
        World world = new(kit, bot, new HeroLook(), isChampion, isChampion ? VaultState.After : VaultState.Before, kit.Levels[Difficulty.Knight], [VaultArea.RelicChamber]);
        screens.AddChild(world);
        screens.Veil.Open(0.1f);
        world.Hero.Put(new Vector3(34, -36, -277), 0);
        world.Camera.Settle(MathF.PI);
        world.Path.Begin(world.Hero.GlobalPosition, world.Hero.Ahead);
        FoeBook book = new();
        CastId[] kinds = isChampion ? [CastId.Rusher, CastId.Rusher, CastId.Bearer, CastId.Thrower, CastId.Rusher] : [CastId.Rusher, CastId.Rusher];

        for (int index = 0; index < kinds.Length; index++)
        {
            world.Bring(book[kinds[index]], new Vector3(28 + (index * 3), -36, -272 - (index % 2 * 2)), MathF.PI).Wake(world.Hero);
        }

        for (int index = 0; index < (int)((options.Seconds ?? 12) / 0.4f); index++)
        {
            await Wait(0.4f);
            Shoot($"fight_{world.Hero.State}_{(int)world.Hero.Health}_{world.Foes.Count(foe => foe.IsAlive)}");
        }
    }

    // Pictures of the temple as the hero sees it, without the story. Only says from which state.
    private async Task Look()
    {
        GameKit kit = screens.Kit;
        VaultState state = Enum.TryParse(options.Only, true, out VaultState wanted) ? wanted : VaultState.Before;
        bool isAfter = state == VaultState.After;
        kit.Figures.Order([CastId.Champion, CastId.Soldier]);

        while (kit.Figures.Progress() < 1)
        {
            await Frame();
        }

        World world = new(kit, new Bot(), new HeroLook(), isAfter, state, kit.Levels[Difficulty.Knight], Enum.GetValues<VaultArea>());
        Dressing dressing = new(world);
        screens.AddChild(world);
        dressing.Put(state);
        screens.Veil.Open(0.1f);
        (string Name, Vector3 Hero, float Yaw, VaultArea? Seen)[] places =
        [
            ("forecourt", new Vector3(2, 0, 14), Compass.North, null),
            ("valley", new Vector3(3, 0, 18), Compass.South + 0.5f, null),
            ("steps", new Vector3(0, -1.6f, 30), Compass.South - 0.5f, null),
            ("camp", new Vector3(-14, -8, 58), Compass.South - 0.9f, null),
            ("doorway", new Vector3(0, 0, -7), Compass.South, null),
            ("gatehall", new Vector3(1, 0, -4), Compass.North, null),
            ("carvings", new Vector3(1, -6, -38), Compass.North, null),
            ("carvings_wall", new Vector3(3, -6, -55), Compass.North + 0.8f, null),
            ("shaft", new Vector3(-6, -6, -84.5f), Compass.North, null),
            ("balcony", new Vector3(6, -18, -104), Compass.North + 0.7f, null),
            ("floor", new Vector3(-4, -30, -88), Compass.North, null),
            ("causeway", new Vector3(0, -30, -118), Compass.North, null),
            ("statue", new Vector3(0, -30, -146), Compass.North + 0.5f, null),
            ("cistern", new Vector3(-6, -34, -228), Compass.North - 0.6f, null),
            ("corridor", new Vector3(15, -34, -235), Compass.East, null),
            ("ossuary", new Vector3(30, -34, -231), Compass.North - 0.5f, null),
            ("entrance", new Vector3(34, -36, -272), Compass.North, null),
            ("chamber", new Vector3(24, -36, -284), Compass.North - 0.8f, null),
            ("tunnel", new Vector3(47, -35.7f, -320.4f), Compass.East, null),
            ("workshop", new Vector3(66, -35, -321), Compass.East, null),
            ("shaft_foot", new Vector3(74, -35, -309), Compass.South, null),
            ("shaft_top", new Vector3(72.6f, -11, -298.6f), Compass.North, null),
            ("sledge", new Vector3(66.6f, -11, -266), Compass.South, null),
            ("chasm", new Vector3(66, -2, -231), Compass.South, null),
            ("guard", new Vector3(66, 0.2f, -203), Compass.South, null),
            ("trestle", new Vector3(68, 6, -155), Compass.South, null),
            ("quarry", new Vector3(65, 6, -114.6f), Compass.South, null),
            ("pillars", new Vector3(45, 15.5f, -84), Compass.West, null),
            ("run", new Vector3(0, 17, -47.6f), Compass.South, null),
            ("window", new Vector3(0, 29, -10), Compass.South, null)
        ];
        dressing.Doors.Swing(1, 0.01f);

        foreach ((Vector3 place, float yaw) in options.Places)
        {
            Vector3 way = new(MathF.Sin(yaw), 0, MathF.Cos(yaw));
            world.Hero.Put(place - (way * 3), yaw);
            world.Refresh();
            world.Camera.Film(new Shot(place, place + way + new Vector3(0, -0.2f, 0)) { Sway = 0, Fov = 65 });
            world.Hero.Figure.Visible = false;
            await Wait(0.7f);
            Shoot($"{place.X}_{place.Y}_{place.Z}_{Mathf.RadToDeg(yaw):0}");
        }

        if (options.Places.Count > 0)
        {
            return;
        }

        foreach ((string name, Vector3 place, float yaw, VaultArea? seen) in places)
        {
            world.Hero.Put(place, yaw);
            world.Seen = seen;
            world.Camera.Settle(yaw);
            world.Refresh();
            await Wait(0.7f);
            Shoot($"{name}");
        }
    }

    // Works out where one can walk in the temple, in each of its states, and writes it down for the game.
    private async Task Ways()
    {
        VaultShell shell = new(screens.Kit.Scenery, screens.Kit.Graphics, Enum.GetValues<VaultArea>());
        screens.AddChild(shell);
        WayMap ways = new();
        DirAccess.MakeDirRecursiveAbsolute(Godot.ProjectSettings.GlobalizePath(ways.PathOf("")).GetBaseDir());

        foreach ((string name, IReadOnlyList<VaultArea> ruins) in ways.States)
        {
            foreach (VaultArea area in Enum.GetValues<VaultArea>())
            {
                shell.Enter(area, ruins.Contains(area) ? VaultState.After : VaultState.Before);
            }

            await Frame();
            NavigationMesh mesh = new()
            {
                GeometryParsedGeometryType = NavigationMesh.ParsedGeometryType.StaticColliders,
                GeometryCollisionMask = 1,
                CellSize = ways.Grain,
                CellHeight = ways.Step,
                AgentRadius = 0.45f,
                AgentHeight = 1.9f,
                AgentMaxClimb = 0.3f,
                AgentMaxSlope = 48,
                RegionMinSize = 12
            };
            NavigationMeshSourceGeometryData3D source = new();
            NavigationServer3D.ParseSourceGeometryData(mesh, source, shell);
            NavigationServer3D.BakeFromSourceGeometryData(mesh, source);
            Error result = ResourceSaver.Save(mesh, ways.PathOf(name), ResourceSaver.SaverFlags.Compress);
            GD.Print($"{name}: {mesh.GetPolygonCount()} faces, {result}");
        }

        ways.Free();
    }

    // Plays the story from a safe point on. Only says up to which one, Seconds how many of them there are at most.
    private async Task Story()
    {
        StoryPoint last = Enum.TryParse(options.Only, true, out StoryPoint point) ? point : StoryPoint.Camp;
        Walker walker = new();
        screens.Play(null, new Campaign { Name = "Alden", Look = new HeroLook(), Point = options.Point ?? StoryPoint.Fall }, walker);
        GameScreen game = await For<GameScreen>();
        double shotAt = 0;
        double played = 0;
        double left = options.Seconds ?? 1500;

        while (left > 0)
        {
            await Frame();
            Session session = game.Session;
            walker.Watch(session.Stage);
            walker.Point = session.Beat?.Point;
            World world = session.World;
            bool isScene = session.Stage.IsScene;
            Engine.TimeScale = isScene ? options.Pace : options.Pace * 1.5f;
            double step = GetProcessDeltaTime();
            left -= step;
            played += step;
            Hero hero = world.Hero;

            if (played > shotAt)
            {
                shotAt = played + (options.Every ?? (isScene ? 1.6 : 3.4));
                Vector3 at = hero.GlobalPosition;
                Shoot($"{session.Beat?.Point}_{(isScene ? "scene" : hero.State)}_{(int)hero.Health}hp_{world.Foes.Count(foe => foe.IsAlive)}f_{at.X:0.0}_{at.Y:0.0}_{at.Z:0.0}");
                GD.Print($"  {played:0.0} s, {walker.Aim}");
            }

            if (game.Menu is DeathPanel)
            {
                Shoot("dead");
                game.Restart();
                await Wait(2);
            }
            else if (game.Menu is EndPanel)
            {
                await Wait(4);
                Shoot("end");
                return;
            }

            if (session.Beat?.Point > last)
            {
                return;
            }
        }
    }

    // Plays with real keys, a mouse and a gamepad, as somebody in front of the screen would: leaves a scene, walks, fights, locks on, pauses.
    private async Task Play()
    {
        IInputBindings keys = screens.Kit.Keys;
        screens.Play(2, new Campaign { Name = "Alden", Look = new HeroLook(), Point = options.Point ?? StoryPoint.Gallery });
        GameScreen game = await For<GameScreen>();

        void Tell(string what)
        {
            World world = game.Session.World;
            Vector3 at = world.Hero.GlobalPosition;
            Shoot(what);
            GD.Print($"  {what}: {game.Session.Beat?.Point}, scene {game.Session.Stage.IsScene}, {world.Hero.State} at {at.X:0.0} {at.Y:0.0} {at.Z:0.0}, {world.Hero.Pace:0.0} m/s, health {world.Hero.Health:0}, foes {world.Foes.Count(foe => foe.IsAlive)}, locked {world.Camera.Target?.Name}, still {world.IsStill}, paused {GetTree().Paused}, menu {game.Menu?.GetType().Name}, pad {keys.IsPad}, mouse {Input.MouseMode}");
        }

        async Task Hold(InputEvent input, float seconds)
        {
            Input.ParseInputEvent(input);
            await Wait(seconds);
            InputEvent up = (InputEvent)input.Duplicate();

            if (up is InputEventKey key)
            {
                key.Pressed = false;
            }
            else if (up is InputEventMouseButton click)
            {
                click.Pressed = false;
            }
            else if (up is InputEventJoypadButton button)
            {
                button.Pressed = false;
            }
            else if (up is InputEventJoypadMotion stick)
            {
                stick.AxisValue = 0;
            }

            Input.ParseInputEvent(up);
            await Wait(0.05f);
        }

        // Presses keys together, tells what comes of it while they are down, and lets go of them.
        async Task Chord(string what, params Key[] held)
        {
            foreach (Key key in held)
            {
                Input.ParseInputEvent(Key(key));
            }

            await Wait(0.4f);
            Tell(what);

            foreach (Key key in held)
            {
                Input.ParseInputEvent(new InputEventKey { PhysicalKeycode = key, Keycode = key });
            }

            await Wait(0.4f);
        }

        InputEventKey Key(Key key)
            => new() { PhysicalKeycode = key, Keycode = key, Pressed = true };

        InputEventJoypadButton Pad(JoyButton button)
            => new() { ButtonIndex = button, Pressed = true };

        InputEventJoypadMotion Stick(JoyAxis axis, float value)
            => new() { Axis = axis, AxisValue = value };

        await Wait(1);
        Tell("begins");

        while (game.Session.Stage.IsScene)
        {
            await Hold(Key(Godot.Key.Space), 2);
            Tell("left_scene");
        }

        await Wait(1);
        Tell("free");
        await Hold(Key(Godot.Key.W), 1.5f);
        Tell("walked");
        await Chord("jogs", Godot.Key.S);
        await Hold(Key(Godot.Key.C), 0.05f);
        await Chord("walks", Godot.Key.W);
        await Chord("sprints", Godot.Key.S, Godot.Key.Shift);
        await Hold(Key(Godot.Key.C), 0.05f);
        await Chord("jogs_again", Godot.Key.W);
        await Chord("dodges", Godot.Key.S, Godot.Key.Alt);
        Input.ParseInputEvent(new InputEventMouseMotion { Relative = new Vector2(500, -60) });
        await Wait(0.4f);
        Tell("looked");
        await Hold(Key(Godot.Key.Escape), 0.05f);
        await Wait(0.4f);
        Tell("paused");
        await Hold(Key(Godot.Key.Down), 0.05f);
        await Hold(Key(Godot.Key.Down), 0.05f);
        await Hold(Key(Godot.Key.Down), 0.05f);
        await Hold(Key(Godot.Key.Enter), 0.05f);
        await Wait(0.4f);
        Tell("paused_settings");
        await Hold(Key(Godot.Key.Escape), 0.05f);
        await Wait(0.3f);
        Tell("paused_again");
        await Hold(Key(Godot.Key.Escape), 0.05f);
        await Wait(0.3f);
        Tell("resumed");
        await Hold(Pad(JoyButton.Start), 0.05f);
        await Wait(0.3f);
        Tell("pad_paused");
        await Hold(Pad(JoyButton.DpadDown), 0.05f);
        await Hold(Pad(JoyButton.A), 0.05f);
        await Wait(0.3f);
        Tell("pad_asked");
        await Hold(Pad(JoyButton.B), 0.05f);
        await Wait(0.3f);
        await Hold(Pad(JoyButton.B), 0.05f);
        await Wait(0.3f);
        Tell("pad_resumed");
        await Hold(Stick(JoyAxis.LeftY, -1), 1.2f);
        Tell("pad_walked");
        await Hold(Stick(JoyAxis.RightX, 1), 0.7f);
        Tell("pad_looked");

        await Hold(Pad(JoyButton.RightStick), 0.05f);
        await Wait(0.8f);
        Tell("pad_locked");
        await Hold(Stick(JoyAxis.LeftX, 1), 0.8f);
        Tell("pad_locked_aside");
        await Hold(Key(Godot.Key.Tab), 0.05f);
        await Wait(0.3f);
        Tell("let_go");

        foreach (JoyButton button in new[] { JoyButton.X, JoyButton.Y, JoyButton.A, JoyButton.B, JoyButton.LeftShoulder })
        {
            await Hold(Pad(button), 0.25f);
            Tell($"pad_{button}");
            await Wait(0.3f);
        }

        await Hold(Key(Godot.Key.Escape), 0.05f);
        await Wait(0.3f);
        ((PausePanel)game.Menu!).Choose("Difficulty");
        await Wait(0.3f);
        Tell("difficulty");
        await Hold(Key(Godot.Key.Escape), 0.05f);
        await Wait(0.3f);
        ((PausePanel)game.Menu!).Choose("Main Menu");
        await Wait(0.3f);
        Tell("leaves");
        await Hold(Key(Godot.Key.Left), 0.05f);
        await Hold(Key(Godot.Key.Enter), 0.05f);
        await Wait(3);
        Shoot($"after_{screens.Current?.GetType().Name}");
        GD.Print($"  now {screens.Current?.GetType().Name}, paused {GetTree().Paused}, mouse {Input.MouseMode}, latest {screens.Kit.Campaigns.Latest}");
    }

    // Tells how fast every gait goes, and when what is held moves the fastest in every other movement.
    private async Task Measure()
    {
        GameKit kit = screens.Kit;

        foreach (CastMember member in kit.Figures.Present.Where(member => options.Only is not { } only || only.Split(',').Contains(member.File)))
        {
            Figure figure = kit.Figures.Make(member.Id);
            AddChild(figure);
            await Frame();
            StringBuilder text = new($"{member.File}, {figure.Height:0.00} m, weapon {figure.WeaponLength:0.00} m");

            foreach (string clip in figure.Motion.Clips.Where(clip => figure.Motion.Knows(clip) && (options.Seconds is null || figure.Own.Contains(clip))))
            {
                float length = figure.Motion.LengthOf(clip);
                float[] speeds = [.. Enumerable.Range(0, (int)(length * 30)).Select(frame => Tip(figure, clip, (frame + 1) / 30f).DistanceTo(Tip(figure, clip, frame / 30f)) * 30)];
                float most = speeds.Length > 0 ? speeds.Max() : 0;
                int first = Array.FindIndex(speeds, speed => speed > most * 0.45f);
                text.Append(CultureInfo.InvariantCulture, $"\n  {clip} {length:0.00} s, pace {figure.Motion.PaceOf(clip):0.00}, tip {most:0.0} m/s at {Array.IndexOf(speeds, most) / 30f:0.00}, fast from {first / 30f:0.00}");
            }

            GD.Print(text.ToString());
            figure.QueueFree();
        }
    }

    private Vector3 Tip(Figure figure, string clip, float time)
        => figure.Motion.JointAt(clip, time, figure.Skeleton.FindBone("WeaponR") < 0 ? "Head" : "WeaponR") * new Vector3(0, figure.WeaponLength, 0);

    private async Task<T> For<T>()
        where T : Node
    {
        while (screens.Current is not T || screens.Veil.Openness < 1)
        {
            await Frame();
        }

        return (T)screens.Current;
    }

    private async Task Wait(float seconds)
    {
        for (double left = seconds; left > 0; left -= GetProcessDeltaTime())
        {
            await Frame();
        }
    }

    private async Task Frame()
        => await ToSignal(GetTree(), SceneTree.SignalName.ProcessFrame);

    private void Press(StringName action)
    {
        Input.ParseInputEvent(new InputEventAction { Action = action, Pressed = true });
        Input.ParseInputEvent(new InputEventAction { Action = action, Pressed = false });
    }

    private void Shoot(string name, bool isSquare = false)
    {
        string path = $"{options.Out}/{shots++:000}_{name}.jpg";
        Image picture = GetViewport().GetTexture().GetImage();

        if (isSquare)
        {
            int side = Math.Min(picture.GetWidth(), picture.GetHeight());
            picture = picture.GetRegion(new Rect2I((picture.GetWidth() - side) / 2, (picture.GetHeight() - side) / 2, side, side));
        }

        picture.SaveJpg(path, 0.9f);
        Rid view = GetViewport().GetViewportRid();
        GD.Print($"Shot {path}, {Engine.GetFramesPerSecond()} pictures per second, drawn in {RenderingServer.ViewportGetMeasuredRenderTimeGpu(view):0.0} ms by the card and {RenderingServer.ViewportGetMeasuredRenderTimeCpu(view) + RenderingServer.GetFrameSetupTimeCpu():0.0} ms by the processor, {Performance.GetMonitor(Performance.Monitor.TimeProcess) * 1000:0.0} ms with the wait for the display");
    }
}
#endif
