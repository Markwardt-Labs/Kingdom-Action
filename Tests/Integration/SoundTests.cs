namespace Markwardt.MaximumMight;

/// <summary>Tests what comes out of the real sound stage, by listening to what it mixes.</summary>
/// <param name="testScene">The scene the tests run in.</param>
internal sealed class SoundTests(Node testScene) : TestClass(testScene)
{
    private readonly MemorySettings settings = new();
    private readonly AudioEffectCapture ear = new() { BufferLength = 3 };
    private SoundStage stage = null!;
    private Camera3D camera = null!;

    private AudioStreamPlayer[] Flat => [.. stage.GetChildren().OfType<AudioStreamPlayer>()];

    private AudioStreamPlayer3D[] Placed => [.. stage.GetChildren().OfType<AudioStreamPlayer3D>()];

    /// <summary>Sets up the stage at full volume, and somebody who listens.</summary>
    [Setup]
    public void Setup()
    {
        settings.Restore();
        settings.Master = 1;
        settings.Music = 1;
        settings.Effects = 1;
        stage = new SoundStage(settings);
        TestScene.AddChild(stage);
        camera = new Camera3D();
        TestScene.AddChild(camera);
        camera.MakeCurrent();
        AudioServer.AddBusEffect(0, ear);
    }

    /// <summary>Takes everything away again.</summary>
    [Cleanup]
    public void Cleanup()
    {
        TestScene.GetTree().Paused = false;
        AudioServer.RemoveBusEffect(0, AudioServer.GetBusEffectCount(0) - 1);
        stage.Free();
        camera.Free();
    }

    /// <summary>However much happens at once, it is never louder than a speaker can play.</summary>
    [Test]
    public async Task NeverClips()
    {
        stage.Play(Tune.Champion);

        foreach (Noise noise in new[] { Noise.DoorBreak, Noise.Quake, Noise.Crumble, Noise.RelicBurst, Noise.LandHeavy, Noise.RockFall, Noise.ManRoar, Noise.HitHeavy })
        {
            stage.Play(noise);
            stage.Play(noise, Vector3.Forward);
            stage.Play(noise, Vector3.Forward);
        }

        (await Loudest(1)).ShouldBeInRange(0.5f, 1);
    }

    /// <summary>A level at zero leaves nothing at all of what it belongs to, and the other levels have no say in that.</summary>
    [Test]
    public async Task IsSilentAtZero()
    {
        stage.Play(Tune.Champion);
        stage.Play(Noise.WarHorn);
        settings.Master = 0;
        (await Level()).ShouldBe(0);
        settings.Master = 1;
        settings.Music = 0;
        settings.Effects = 0;
        (await Level()).ShouldBe(0);
        settings.Music = 1;
        (await Level()).ShouldBeGreaterThan(0.05f);
        settings.Master = 0.05f;
        (await Level()).ShouldBeInRange(0.00001f, 0.01f);

        async Task<float> Level()
        {
            stage.ApplyLevels();
            await Loudest(0.2);
            return await Loudest(0.4);
        }
    }

    /// <summary>What nobody can hear costs nothing, and goes on when somebody comes near.</summary>
    [Test]
    public async Task RestsOutOfReach()
    {
        AudioStreamPlayer3D near = stage.Loop(Noise.TorchLoop, 11);
        AudioStreamPlayer3D far = stage.Loop(Noise.TorchLoop, 11);
        far.Position = new Vector3(50, 0, 0);
        TestScene.AddChild(near);
        TestScene.AddChild(far);
        await Loudest(0.2);
        near.StreamPaused.ShouldBeFalse();
        far.StreamPaused.ShouldBeTrue();
        camera.Position = far.Position;
        await Loudest(0.2);
        near.StreamPaused.ShouldBeTrue();
        far.Playing.ShouldBeTrue();
        near.Free();
        far.Free();
    }

    /// <summary>What is too far away to be heard never cuts off what is near.</summary>
    [Test]
    public void KeepsWhatIsHeard()
    {
        stage.Play(Noise.WarHorn, Vector3.Forward);
        Noise[] noises = [.. Enum.GetValues<Noise>().Where(noise => noise < Noise.QuakeLoop)];

        for (int index = 0; index < 60; index++)
        {
            stage.Play(noises[index % noises.Length], new Vector3(0, 0, 200));
        }

        Placed.ShouldContain(player => player.Playing && player.Position == Vector3.Forward);
    }

    /// <summary>When many fall at once, only the nearest are heard.</summary>
    [Test]
    public void ThinsACrowd()
    {
        for (int index = 14; index > 0; index--)
        {
            stage.Play(Noise.FoeDeath, new Vector3(0, 0, index));
        }

        Placed.Where(player => player.Playing).Select(player => player.Position.Z).Order().ShouldBe([1, 2, 3, 4]);
    }

    /// <summary>A piece that fades out is not cut off when another change follows at once.</summary>
    [Test]
    public async Task FadesThroughQuickChanges()
    {
        stage.Play(Tune.Camp);
        AudioStream first = Flat.Single(player => player.Playing).Stream;
        stage._Process(2);
        stage.Play(Tune.Title);
        stage._Process(0.1);
        stage.Play(Tune.Champion);
        Flat.Where(player => player.Playing).Select(player => player.Stream).ShouldContain(first);
        stage._Process(2);
        await Loudest(0.1);
        Flat.Where(player => player.Playing).Select(player => player.Stream).ShouldHaveSingleItem().ShouldNotBe(first);
    }

    /// <summary>The wind blends into the cave, and is not begun anew when he turns around at the door.</summary>
    [Test]
    public void BlendsTheAir()
    {
        stage.Surround(Noise.WindLoop);
        AudioStreamPlayer wind = Flat.Single(player => player.Playing);
        stage._Process(1);
        float full = wind.VolumeDb;
        stage.Surround(Noise.CaveLoop);
        wind.Playing.ShouldBeTrue();
        stage._Process(0.5);
        wind.VolumeDb.ShouldBeInRange(full - 6, full - 1);
        stage.Surround(Noise.WindLoop);
        stage._Process(1);
        wind.Playing.ShouldBeTrue();
        wind.VolumeDb.ShouldBe(full, 0.01f);
    }

    /// <summary>The sounds of the world wait while the game stands still, and end with the world. The music does neither.</summary>
    [Test]
    public async Task EndsWithTheWorld()
    {
        stage.Play(Tune.Camp);
        stage.Play(Noise.WarHorn, Vector3.Forward);
        stage.Play(Noise.Quake);
        stage.Sting(Tune.Death);
        stage.IsStill = true;
        await Loudest(0.2);
        Placed.ShouldNotContain(player => player.Playing);
        Flat.Count(player => player.Playing).ShouldBe(2);
        stage.IsStill = false;
        Placed.Count(player => player.Playing).ShouldBe(1);
        Flat.Count(player => player.Playing).ShouldBe(3);
        stage.Leave();
        Placed.ShouldNotContain(player => player.Playing);
        Flat.Count(player => player.Playing).ShouldBe(1);
    }

    /// <summary>The change waits with the pictures while the game stands still. The battle it runs into plays on, as all music does.</summary>
    [Test]
    public void PlaysOnAfterTheChange()
    {
        stage.Play(Tune.Transformation);
        AudioStreamPlayer band = Flat.Single(player => player.Playing);
        stage.IsStill = true;
        band.Playing.ShouldBeFalse();
        stage.IsStill = false;
        stage._Process(37);
        stage.IsStill = true;
        band.Playing.ShouldBeTrue();
    }

    private async Task<float> Loudest(double seconds)
    {
        float loudest = 0;
        ulong end = Time.GetTicksMsec() + (ulong)(seconds * 1000);
        ear.ClearBuffer();

        while (Time.GetTicksMsec() < end)
        {
            await TestScene.ToSignal(TestScene.GetTree(), SceneTree.SignalName.ProcessFrame);
            loudest = ear.GetBuffer(ear.GetFramesAvailable()).Aggregate(loudest, (most, frame) => MathF.Max(most, MathF.Max(MathF.Abs(frame.X), MathF.Abs(frame.Y))));
        }

        return loudest;
    }
}
