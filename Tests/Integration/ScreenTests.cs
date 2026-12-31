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
            (Open(new PausePanel(house.Kit, house.At(StoryPoint.Doors), true, () => { }, () => { }, _ => { }, () => { })), "Icon"),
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
        TestScene.RemoveChild(game);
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

    private T Open<T>(T node)
        where T : Node
    {
        TestScene.AddChild(node);
        return node;
    }
}
