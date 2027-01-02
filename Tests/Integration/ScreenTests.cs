namespace Markwardt.MaximumMight;

/// <summary>Tests the menus.</summary>
/// <param name="testScene">The scene the tests run in.</param>
internal sealed class ScreenTests(Node testScene) : TestClass(testScene)
{
    private Playhouse house = null!;

    /// <summary>Opens the house with no campaign in it.</summary>
    [Setup]
    public void Setup()
        => house = new Playhouse();

    /// <summary>The main menu, the loading screen, the credits, the pause menu and the death screen each show their own version of the logo.</summary>
    [Test]
    public void ShowsTheLogo()
    {
        (Control Screen, string Logo)[] screens =
        [
            (Open(new TitleScreen(house.Kit)), "Full"),
            (Open(new LoadingScreen(house.Kit.Bench, () => 0, "Waiting")), "TitleSword"),
            (Open(new CreditsPanel(house.Kit, () => { })), "Title"),
            (Open(new PausePanel(house.Kit, house.At(StoryPoint.Doors), true, () => { }, () => { }, _ => { }, _ => { }, () => { })), "Icon"),
            (Open(new DeathPanel(house.Kit, () => { }, () => { })), "Icon")
        ];

        foreach ((Control screen, string logo) in screens)
        {
            screen.FindChildren("*", nameof(TextureRect), true, false).Cast<TextureRect>().Select(picture => picture.Texture).ShouldContain(house.Kit.Ui.Logo(logo));
            screen.Free();
        }
    }

    /// <summary>A new player can begin a campaign and visit the hall, and is offered nothing that is not there.</summary>
    [Test]
    public void OffersANewCampaign()
    {
        TitleScreen title = Open(new TitleScreen(house.Kit));
        int? slot = null;
        bool isVisited = false;
        title.Created += picked => slot = picked;
        title.Visited += () => isVisited = true;
        title.Choose("New Campaign");
        title.Choose("Hall of Heroes");
        slot.ShouldBe(0);
        isVisited.ShouldBeTrue();
        Should.Throw<InvalidOperationException>(() => title.Choose("Continue"));
        title.Choose("Settings");
        title.Panel.ShouldBeOfType<SettingsPanel>();
        title.Free();
    }

    /// <summary>The campaign that was played last is gone on with, and a new one takes a place that is free.</summary>
    [Test]
    public void ContinuesTheLatestCampaign()
    {
        house.Campaigns.Write(0, house.At(StoryPoint.Doors) with { Saved = DateTimeOffset.UnixEpoch.AddDays(1) });
        house.Campaigns.Write(1, house.At(StoryPoint.Shaft) with { Saved = DateTimeOffset.UnixEpoch.AddDays(2) });
        TitleScreen title = Open(new TitleScreen(house.Kit));
        int? went = null;
        int? created = null;
        title.Continued += slot => went = slot;
        title.Created += slot => created = slot;
        title.Choose("Continue");
        title.Choose("New Campaign");
        went.ShouldBe(1);
        created.ShouldBe(2);
        title.Free();
    }

    /// <summary>A campaign that was saved while the clock of the computer was wrong does not stay the latest for good.</summary>
    [Test]
    public void DoesNotTrustTheClock()
    {
        house.Campaigns.Write(0, house.At(StoryPoint.Doors) with { Saved = DateTimeOffset.Now.AddYears(9) });
        house.Campaigns.Latest.ShouldBe(0);
        house.Campaigns.Write(1, house.At(StoryPoint.Shaft) with { Saved = DateTimeOffset.Now });
        house.Campaigns.Latest.ShouldBe(1);
        house.Campaigns.Write(0, house.Campaigns.Read(0)! with { Saved = DateTimeOffset.UnixEpoch });
        house.Campaigns.Latest.ShouldBe(0);
    }

    /// <summary>When every place is taken, the player is asked which campaign is given up.</summary>
    [Test]
    public void AsksBeforeACampaignIsGivenUp()
    {
        for (int slot = 0; slot < house.Campaigns.Count; slot++)
        {
            house.Campaigns.Write(slot, house.At(StoryPoint.Doors));
        }

        TitleScreen title = Open(new TitleScreen(house.Kit));
        int? created = null;
        title.Created += slot => created = slot;
        title.Choose("New Campaign");
        created.ShouldBeNull();
        title.Panel.ShouldBeOfType<SlotsPanel>();
        title.Free();
    }

    /// <summary>A question covers what it is about, so that the cursor cannot leave it. When the campaign that was played last is deleted, the menu has to be made anew.</summary>
    [Test]
    public void DeletesACampaign()
    {
        house.Campaigns.Write(0, house.At(StoryPoint.Doors));
        TitleScreen title = Open(new TitleScreen(house.Kit));
        bool isOutdated = false;
        title.Outdated += () => isOutdated = true;
        title.Choose("Load Campaign");
        SlotsPanel slots = title.Panel.ShouldBeOfType<SlotsPanel>();
        Button delete = Plate(slots, "Delete");
        delete.EmitSignal(BaseButton.SignalName.Pressed);
        AskPanel ask = slots.GetChildren().OfType<AskPanel>().ShouldHaveSingleItem();
        delete.IsVisibleInTree().ShouldBeFalse();
        Plate(ask, "Delete").EmitSignal(BaseButton.SignalName.Pressed);
        house.Campaigns.Latest.ShouldBeNull();
        Button back = Plate(slots, "Back");
        back.IsVisibleInTree().ShouldBeTrue();
        isOutdated.ShouldBeFalse();
        back.EmitSignal(BaseButton.SignalName.Pressed);
        isOutdated.ShouldBeTrue();
        title.Free();

        Button Plate(Node panel, string text)
            => panel.FindChildren("*", nameof(Button), true, false).OfType<Button>().First(plate => plate.Text == text);
    }

    /// <summary>A campaign that cannot be read keeps its place until the player gives it up.</summary>
    [Test]
    public void KeepsWhatItCannotRead()
    {
        house.Campaigns.Spoiled.Add(0);
        TitleScreen title = Open(new TitleScreen(house.Kit));
        int? created = null;
        title.Created += slot => created = slot;
        title.Choose("New Campaign");
        created.ShouldBe(1);
        title.Choose("Load Campaign");
        SlotsPanel slots = title.Panel.ShouldBeOfType<SlotsPanel>();
        Button[] plates = [.. slots.FindChildren("*", nameof(Button), true, false).OfType<Button>()];
        plates.Single(plate => plate.Text == "Cannot be read").Disabled.ShouldBeTrue();
        plates.ShouldContain(plate => plate.Text == "Delete");
        title.Free();
    }

    /// <summary>A hero needs a name, and gets the colors that were chosen.</summary>
    [Test]
    public void MakesAHero()
    {
        Veil veil = Open(new Veil());
        GameScreen camp = Open(new GameScreen(house.Kit, veil, null, house.At(StoryPoint.Fall), isWaiting: true));
        Vigil vigil = new(house.Kit, camp.Session.World);
        camp.AddChild(vigil);
        CreatorScreen creator = Open(new CreatorScreen(house.Kit, vigil));
        Campaign? made = null;
        creator.Made += campaign => made = campaign;
        creator.Write("   ");
        creator.Begin();
        made.ShouldBeNull();
        creator.Write(" Maren of Hale ");
        creator.Choose(new HeroLook(4, 6, 2));
        vigil.Body.ShouldBe(CastId.Soldier);
        creator.Look.ShouldBe(new HeroLook(4, 6, 2));
        creator.Begin();
        made.ShouldNotBeNull();
        made.Name.ShouldBe("Maren of Hale");
        made.Look.ShouldBe(new HeroLook(4, 6, 2));
        made.Point.ShouldBe(StoryPoint.Fall);
        creator.Free();
        TestScene.RemoveChild(camp);
        camp.QueueFree();
        veil.QueueFree();
    }

    /// <summary>Behind the main menu sits the soldier, or stands the champion if the campaign that was played last has gone past his change. Older campaigns do not matter.</summary>
    [Test]
    public async Task ShowsTheHeroOfTheLastCampaign()
    {
        (await Behind()).ShouldBe(CastId.Soldier);
        house.Campaigns.Write(0, house.At(StoryPoint.Relic) with { Saved = DateTimeOffset.UnixEpoch.AddDays(1) });
        (await Behind()).ShouldBe(CastId.Soldier);
        house.Campaigns.Write(1, house.At(StoryPoint.Reborn) with { Saved = DateTimeOffset.UnixEpoch.AddDays(2) });
        (await Behind()).ShouldBe(CastId.Champion);
        house.Campaigns.Write(2, house.At(StoryPoint.Doors) with { Saved = DateTimeOffset.UnixEpoch.AddDays(3) });
        (await Behind()).ShouldBe(CastId.Soldier);
    }

    /// <summary>From the main menu over the making of the hero into the first scene it is one and the same world, never behind the black sheet, and the hero the player has made sits in it.</summary>
    [Test]
    public async Task BeginsWhereTheMenuIs()
    {
        house.Campaigns.Write(0, house.At(StoryPoint.Camp));
        Screens screens = Open(new Screens(house.Kit));
        screens.ShowTitle();
        (await house.Until(TestScene, () => screens.Current is TitleScreen, 60)).ShouldBeTrue();
        await house.Until(TestScene, () => !screens.Veil.IsClosing && screens.Veil.Openness >= 1, 20);
        Vigil vigil = screens.FindChildren("*", nameof(Node3D), true, false).OfType<Vigil>().Single();
        World world = vigil.GetParent<GameScreen>().Session.World;
        vigil.Body.ShouldBe(CastId.Champion);
        ((TitleScreen)screens.Current!).Choose("New Campaign");
        CreatorScreen creator = screens.Current.ShouldBeOfType<CreatorScreen>();
        vigil.Body.ShouldBe(CastId.Soldier);
        creator.Write("Maren");
        creator.Begin();
        GameScreen game = screens.Current.ShouldBeOfType<GameScreen>();
        float least = 1;
        (await house.Until(TestScene, () =>
        {
            least = MathF.Min(least, screens.Veil.Openness);
            return game.Session.Stage.IsScene;
        }, 20)).ShouldBeTrue();
        least.ShouldBe(1);
        game.Session.World.ShouldBe(world);
        game.Session.Stage.HeroName.ShouldBe("Maren");
        game.Session.Overlay.Visible.ShouldBeTrue();
        house.Campaigns.Read(1)!.Name.ShouldBe("Maren");
        house.Campaigns.Read(1)!.Point.ShouldBe(StoryPoint.Fall);
        TestScene.RemoveChild(screens);
        screens.QueueFree();
        Input.MouseMode = Input.MouseModeEnum.Visible;
    }

    /// <summary>The colors the player has chosen stay with the hero when he becomes the champion, also in the world that was there before he was made.</summary>
    [Test]
    public void KeepsTheColorsThroughTheChange()
    {
        HeroLook look = new(4, 6, 2);
        Veil veil = Open(new Veil());
        GameScreen game = Open(new GameScreen(house.Kit, veil, null, house.At(StoryPoint.Fall), isWaiting: true));
        game.Start(0, house.At(StoryPoint.Fall) with { Look = look });
        game.Session.World.Hero.Rise();
        Figure wanted = Open(house.Kit.Figures.Make(CastId.Champion, look));
        Colors(game.Session.World.Hero.Figure).ShouldBe(Colors(wanted));
        Figure usual = Open(house.Kit.Figures.Make(CastId.Champion, new HeroLook()));
        Colors(usual).ShouldNotBe(Colors(wanted));
        wanted.Free();
        usual.Free();
        TestScene.RemoveChild(game);
        game.QueueFree();
        veil.QueueFree();
        Input.MouseMode = Input.MouseModeEnum.Visible;
    }

    /// <summary>Choosing a new campaign leaves the picture as it is, and nothing the player does there moves it.</summary>
    [Test]
    public async Task NeverMovesThePicture()
    {
        Screens screens = Open(new Screens(house.Kit));
        screens.ShowTitle();
        (await house.Until(TestScene, () => screens.Current is TitleScreen, 60)).ShouldBeTrue();
        World world = screens.FindChildren("*", nameof(Node3D), true, false).OfType<Vigil>().Single().GetParent<GameScreen>().Session.World;
        await house.Until(TestScene, () => false, 0.5f);
        Vector3 before = world.Camera.GlobalPosition;
        ((TitleScreen)screens.Current!).Choose("New Campaign");
        CreatorScreen creator = screens.Current.ShouldBeOfType<CreatorScreen>();
        Input.ActionPress(house.Kit.Keys.LookLeft);
        creator._GuiInput(new InputEventMouseMotion { ScreenRelative = new Vector2(400, 0), ButtonMask = MouseButtonMask.Left });
        creator._GuiInput(new InputEventMouseButton { Pressed = true, ButtonIndex = MouseButton.WheelUp });
        await house.Until(TestScene, () => false, 1);
        Input.ActionRelease(house.Kit.Keys.LookLeft);
        world.Camera.GlobalPosition.ShouldBe(before);
        TestScene.RemoveChild(screens);
        screens.QueueFree();
    }

    /// <summary>A campaign whose file has gone since the menu was made only makes the menu anew.</summary>
    [Test]
    public async Task ForgetsACampaignThatIsGone()
    {
        house.Campaigns.Write(0, house.At(StoryPoint.Doors));
        Screens screens = Open(new Screens(house.Kit));
        screens.ShowTitle();
        (await house.Until(TestScene, () => screens.Current is TitleScreen, 60)).ShouldBeTrue();
        TitleScreen title = (TitleScreen)screens.Current!;
        house.Campaigns.Delete(0);
        title.Choose("Continue");
        (await house.Until(TestScene, () => screens.Current is TitleScreen anew && anew != title, 60)).ShouldBeTrue();
        Should.Throw<InvalidOperationException>(() => ((TitleScreen)screens.Current!).Choose("Continue"));
        TestScene.RemoveChild(screens);
        screens.QueueFree();
    }

    /// <summary>Once the game ends, nothing draws the black sheet away again.</summary>
    [Test]
    public async Task StaysClosedAtTheEnd()
    {
        Veil veil = Open(new Veil());
        bool isClosed = false;
        veil.Close(() => isClosed = true, 0.1f);
        veil.IsLast = true;
        veil.Open();
        (await house.Until(TestScene, () => isClosed, 2)).ShouldBeTrue();
        veil.Openness.ShouldBe(0);
        veil.Free();
    }

    /// <summary>The loading screen can be seen until the sheet behind it is drawn away, and not a moment longer.</summary>
    [Test]
    public async Task KeepsThePictureUntilTheVeilOpens()
    {
        Veil veil = Open(new Veil());
        Control picture = Open(new Control());
        veil.Cover(picture);
        await house.Until(TestScene, () => false, 0.3f);
        picture.Modulate.A.ShouldBe(1);
        veil.Openness.ShouldBe(0);
        veil.Open(0.1f);
        (await house.Until(TestScene, () => veil.Openness >= 1, 3)).ShouldBeTrue();
        GodotObject.IsInstanceValid(picture).ShouldBeFalse();
        veil.Free();
    }

    private string[] Colors(Figure figure)
        => [.. figure.FindChildren("*", nameof(MeshInstance3D), true, false).Cast<MeshInstance3D>()
            .SelectMany(mesh => Enumerable.Range(0, mesh.GetSurfaceOverrideMaterialCount()).Select(mesh.GetSurfaceOverrideMaterial))
            .OfType<ShaderMaterial>()
            .Select(material => $"{material.GetShaderParameter("tint")} {material.GetShaderParameter("iris_tint")}")];

    private async Task<CastId> Behind()
    {
        Screens screens = Open(new Screens(house.Kit));
        screens.ShowTitle();
        (await house.Until(TestScene, () => screens.Current is TitleScreen, 60)).ShouldBeTrue();
        CastId body = screens.FindChildren("*", nameof(Node3D), true, false).OfType<Vigil>().Single().Body;
        TestScene.RemoveChild(screens);
        screens.QueueFree();
        return body;
    }

    /// <summary>The hall shows everybody, one after the other, and each does whatever they can do.</summary>
    [Test]
    public async Task ShowsEverybody()
    {
        ErrorWatch watch = new();
        OS.AddLogger(watch);
        HallScreen hall = Open(new HallScreen(house.Kit, new HallStage(house.Kit), new HeroLook(), CastId.Soldier));
        List<CastId> met = [];

        for (int index = 0; index < house.Kit.Figures.Present.Count; index++)
        {
            hall.Choose(index);
            (await house.Until(TestScene, () => hall.Stage.Shown?.Member == hall.Member, 30)).ShouldBeTrue();
            met.Add(hall.Member.Id);
            hall.Movements.ShouldNotBeEmpty();

            foreach (string clip in hall.Movements.ToArray())
            {
                hall.Perform(clip);
                hall.Stage._Process(0.05);
            }
        }

        met.ShouldBe(house.Kit.Cast.All.Select(member => member.Id), true);

        // Past the last one it begins again.
        hall.Choose(house.Kit.Figures.Present.Count);
        hall.Member.Id.ShouldBe(house.Kit.Figures.Present[0].Id);
        hall.Free();
        OS.RemoveLogger(watch);
        watch.Found.ShouldBeEmpty();
    }

    /// <summary>The name of a place is told once: one that a scene cuts off is told again only if it has hardly been seen.</summary>
    [Test]
    public void NamesAPlaceOnce()
    {
        NotePanel notes = new(house.Kit);
        notes.Title("The Gatehall");
        notes.Advance(0.5f);
        notes.IsOn = false;
        notes.Advance(0.1f);
        notes.Shown.ShouldBe("The Gatehall");
        notes.IsOn = true;
        notes.Advance(2);
        notes.IsOn = false;
        notes.Advance(0.1f);
        notes.Shown.ShouldBeNull();
        notes.Free();
    }

    /// <summary>The game can be paused and gone on with, and whoever falls begins again at the last safe point.</summary>
    [Test]
    public async Task PausesAndRestarts()
    {
        Veil veil = Open(new Veil());
        GameScreen game = new(house.Kit, veil, 2, house.At(StoryPoint.Gallery), new ScriptedPilot());
        TestScene.AddChild(game);
        veil.Open(0.1f);
        await house.Until(TestScene, () => game.Session.World.Clock.Now > 0.3 && !veil.IsClosing, 20);
        house.Campaigns.Read(2)!.Point.ShouldBe(StoryPoint.Gallery);
        game.Pause();
        game.Menu.ShouldBeOfType<PausePanel>();
        TestScene.GetTree().Paused.ShouldBeTrue();
        game.Resume();
        TestScene.GetTree().Paused.ShouldBeFalse();
        Session first = game.Session;

        while (first.World.Hero.IsAlive)
        {
            first.World.Hero.Act(false);
            await house.Until(TestScene, () => !first.World.Hero.IsUntouchable, 3);
            first.World.Hero.Suffer(new Hit(null, 60, Vector3.Forward, 1));
        }

        (await house.Until(TestScene, () => game.Menu is DeathPanel, 10)).ShouldBeTrue();
        game.Restart();
        (await house.Until(TestScene, () => game.Session != first, 10)).ShouldBeTrue();
        game.Session.World.Hero.Health.ShouldBe(100);
        house.Campaigns.Read(2)!.Falls.ShouldBe(1);
        house.Sounds.Worlds.ShouldBe(1);
        TestScene.RemoveChild(game);
        house.Sounds.Worlds.ShouldBe(2);
        game.QueueFree();
        veil.QueueFree();
    }

    /// <summary>Only in developer mode, which can be switched on while the game is paused, can the player skip to a part of the story, and the campaign stays as it was then.</summary>
    [Test]
    public async Task SkipsToAPartOfTheStory()
    {
        Veil veil = Open(new Veil());
        house.Campaigns.Write(2, house.At(StoryPoint.Gallery));
        GameScreen game = new(house.Kit, veil, 2, house.At(StoryPoint.Gallery), new ScriptedPilot());
        TestScene.AddChild(game);
        veil.Open(0.1f);
        await house.Until(TestScene, () => game.Session.World.Clock.Now > 0.3 && !veil.IsClosing, 20);
        game.Pause();
        PausePanel menu = game.Menu.ShouldBeOfType<PausePanel>();
        Should.Throw<InvalidOperationException>(() => menu.Choose("Skip to Part"));
        menu.Choose("Settings");
        house.Settings.IsDeveloper = true;
        menu.Panel.ShouldBeOfType<SettingsPanel>().FindChildren("*", nameof(Button), true, false).OfType<Button>().First(plate => plate.Text == "Back").EmitSignal(BaseButton.SignalName.Pressed);
        menu.Choose("Skip to Part");
        Session first = game.Session;
        menu.Panel.ShouldBeOfType<SkipPanel>().Choose(StoryPoint.Dawn);
        (await house.Until(TestScene, () => game.Session != first && game.Session.Beat is not null, 20)).ShouldBeTrue();
        game.Session.Beat.ShouldNotBeNull().Point.ShouldBe(StoryPoint.Dawn);
        game.Campaign.Point.ShouldBe(StoryPoint.Dawn);
        TestScene.GetTree().Paused.ShouldBeFalse();
        house.Campaigns.Read(2)!.Point.ShouldBe(StoryPoint.Gallery);
        TestScene.RemoveChild(game);
        game.QueueFree();
        veil.QueueFree();
    }

    /// <summary>The player is told when the game could not be saved.</summary>
    [Test]
    public async Task TellsWhenNothingIsSaved()
    {
        house.Campaigns.IsFull = true;
        (Veil veil, GameScreen game) = await Play(new ScriptedPilot());
        game.Session.Overlay.Notes.Told.ShouldNotBeNull().ShouldStartWith("Could not save");
        Close(veil, game);
    }

    /// <summary>The difficulty can be changed while the game stands still, and counts from then on.</summary>
    [Test]
    public async Task ChangesTheDifficulty()
    {
        (Veil veil, GameScreen game) = await Play(new ScriptedPilot());
        game.Pause();
        PausePanel menu = game.Menu.ShouldBeOfType<PausePanel>();
        menu.Choose("Difficulty");
        menu.Panel.ShouldBeOfType<DifficultyPanel>().Choose(Difficulty.Squire);
        game.Resume();
        game.Session.World.Rules.ShouldBe(house.Kit.Levels[Difficulty.Squire]);
        game.Keep();
        house.Campaigns.Read(2)!.Difficulty.ShouldBe(Difficulty.Squire);
        Close(veil, game);
    }

    /// <summary>Whoever asks twice for a new try gets one.</summary>
    [Test]
    public async Task RestartsOnce()
    {
        (Veil veil, GameScreen game) = await Play(new ScriptedPilot());
        int built = 0;
        game.ChildEnteredTree += child => built += child is Session ? 1 : 0;
        game.Restart();
        game.Restart();
        (await house.Until(TestScene, () => built > 0 && !veil.IsClosing, 10)).ShouldBeTrue();
        built.ShouldBe(1);
        Close(veil, game);
    }

    /// <summary>Whoever chooses to leave and then to try again leaves, and nothing is begun behind the title screen.</summary>
    [Test]
    public async Task LeavesForGood()
    {
        (Veil veil, GameScreen game) = await Play(new ScriptedPilot());
        ErrorWatch watch = new();
        OS.AddLogger(watch);
        bool isGone = false;
        veil.Close(() =>
        {
            TestScene.RemoveChild(game);
            isGone = true;
        }, 0.3f);
        game.Restart();
        (await house.Until(TestScene, () => isGone, 10)).ShouldBeTrue();
        await house.Until(TestScene, () => false, 0.3f);
        OS.RemoveLogger(watch);
        watch.Found.ShouldBeEmpty();
        game.QueueFree();
        veil.QueueFree();
    }

    /// <summary>The game stands still when the gamepad that is played with is gone, and not when another one is.</summary>
    [Test]
    public async Task PausesWithoutAGamepad()
    {
        (Veil veil, GameScreen game) = await Play(null);
        house.Keys.Notice(new InputEventKey { Keycode = Key.W });
        Input.Singleton.EmitSignal(Input.SignalName.JoyConnectionChanged, 0, false);
        game.Menu.ShouldBeNull();
        house.Keys.Notice(new InputEventJoypadButton { ButtonIndex = JoyButton.A });
        Input.Singleton.EmitSignal(Input.SignalName.JoyConnectionChanged, 0, false);
        game.Menu.ShouldBeOfType<PausePanel>();
        Close(veil, game);
    }

    private async Task<(Veil Veil, GameScreen Game)> Play(IPilot? pilot)
    {
        Veil veil = Open(new Veil());
        GameScreen game = Open(new GameScreen(house.Kit, veil, 2, house.At(StoryPoint.Gallery), pilot));
        veil.Open(0.1f);
        (await house.Until(TestScene, () => game.Session.World.Clock.Now > 0.3 && !veil.IsClosing, 20)).ShouldBeTrue();
        return (veil, game);
    }

    private void Close(Veil veil, GameScreen game)
    {
        TestScene.GetTree().Paused = false;
        TestScene.RemoveChild(game);
        game.QueueFree();
        veil.QueueFree();
    }

    private T Open<T>(T node)
        where T : Node
    {
        TestScene.AddChild(node);
        return node;
    }
}
