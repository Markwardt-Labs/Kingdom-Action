namespace Markwardt.MaximumMight;

/// <summary>Tests how the hero moves and fights.</summary>
/// <param name="testScene">The scene the tests run in.</param>
internal sealed class CombatTests(Node testScene) : TestClass(testScene)
{
    private Playhouse house = null!;
    private Arena arena = null!;

    /// <summary>Opens the house and hurries time.</summary>
    [SetupAll]
    public void SetupAll()
    {
        house = new Playhouse();
        Engine.TimeScale = 2;
    }

    /// <summary>Takes the world of a test away.</summary>
    [Cleanup]
    public void Cleanup()
        => arena.Close();

    /// <summary>Lets time pass as usual again.</summary>
    [CleanupAll]
    public void CleanupAll()
        => Engine.TimeScale = 1;

    /// <summary>Three light blows of the champion fell a minion, and no fewer.</summary>
    [Test]
    public async Task FellsAMinionWithThreeLightBlows()
    {
        arena = new Arena(TestScene, house, true);
        Foe foe = arena.Face(CastId.Rusher);
        int blows = 0;
        arena.World.Hit += (who, result) => blows += who == foe && result is HitResult.Landed or HitResult.Killed ? 1 : 0;
        arena.Pilot.Held = new Intent { Light = true };
        (await arena.Until(() => !foe.IsAlive)).ShouldBeTrue();
        blows.ShouldBe(3);
    }

    /// <summary>A shield stops light blows from the front and falls to a heavy one, and whoever reels takes twice as much.</summary>
    [Test]
    public void BreaksShieldsWithHeavyBlows()
    {
        arena = new Arena(TestScene, house, true);
        Foe foe = arena.Face(CastId.Bearer);
        foe.Wake(arena.World.Hero, false);
        Vector3 way = arena.World.Hero.Ahead;
        foe.Suffer(new Hit(arena.World.Hero, 40, way, 1)).ShouldBe(HitResult.Blocked);
        foe.Health.ShouldBe(foe.MaxHealth);
        foe.Suffer(new Hit(arena.World.Hero, 60, way, 1, true)).ShouldBe(HitResult.Landed);
        foe.State.ShouldBe(FoeState.Stagger);
        foe.Health.ShouldBe(foe.MaxHealth - 21, 0.01f);
        foe.Suffer(new Hit(arena.World.Hero, 60, way, 1, true)).ShouldBe(HitResult.Killed);
    }

    /// <summary>A guard takes most of a blow from the front and nothing of one from behind.</summary>
    [Test]
    public async Task GuardsTheFront()
    {
        arena = new Arena(TestScene, house, false);
        Hero hero = arena.World.Hero;
        Foe foe = arena.Face(CastId.Rusher, 6);
        await arena.Pass(0.3f);
        arena.Pilot.Held = new Intent { IsBlock = true };
        (await arena.Until(() => hero.IsGuarding)).ShouldBeTrue();
        await arena.Pass(0.2f);
        hero.Suffer(new Hit(foe, 20, -hero.Ahead, 1)).ShouldBe(HitResult.Blocked);
        hero.Health.ShouldBe(97, 0.01f);
        hero.Suffer(new Hit(foe, 20, hero.Ahead, 1)).ShouldBe(HitResult.Landed);
        hero.Health.ShouldBe(77, 0.01f);
    }

    /// <summary>The soldier keeps to the ground. The champion clears more than a man's height.</summary>
    [Test]
    public async Task JumpsOnlyAsTheChampion()
    {
        arena = new Arena(TestScene, house, false);
        (await Leap()).ShouldBeLessThan(0.1f);
        arena.World.Hero.Rise();
        (await Leap()).ShouldBeGreaterThan(1.9f);
    }

    /// <summary>The soldier walks and jogs as fast as the champion does, but only the champion can sprint and dodge.</summary>
    [Test]
    public async Task GoesAsFastBeforeTheChangeAsAfterIt()
    {
        arena = new Arena(TestScene, house, false);
        Hero hero = arena.World.Hero;
        float walk = await Speed(new Intent { IsWalk = true });
        float jog = await Speed(new Intent());
        jog.ShouldBe(hero.JogSpeed, 0.1f);
        walk.ShouldBeInRange(1.5f, 2.5f);
        (await Speed(new Intent { IsSprint = true })).ShouldBe(jog, 0.1f);
        (await Speed(new Intent { IsSprint = true, IsWalk = true })).ShouldBe(walk, 0.1f);
        arena.Pilot.Tap(new Intent { Dodge = true });
        await arena.Pass(0.2f);
        hero.State.ShouldBe(HeroState.Free);

        hero.Rise();
        (await Speed(new Intent { IsWalk = true })).ShouldBe(walk, 0.1f);
        (await Speed(new Intent())).ShouldBe(jog, 0.1f);
        float sprint = await Speed(new Intent { IsSprint = true });
        sprint.ShouldBeGreaterThan(jog + 1);
        (await Speed(new Intent { IsSprint = true, IsWalk = true })).ShouldBe(sprint, 0.1f);
    }

    /// <summary>One press of the key changes over to walking, the next one back to jogging, and a menu in between changes nothing.</summary>
    [Test]
    public void ChangesOverToWalking()
    {
        arena = new Arena(TestScene, house, false);
        PlayerPilot player = new(house.Keys, house.Settings);
        InputEventKey key = new() { PhysicalKeycode = Key.C, Pressed = true };
        player.Read(arena.World).IsWalk.ShouldBeFalse();
        player.Notice(key);
        player.Read(arena.World).IsWalk.ShouldBeTrue();
        player.Clear();
        player.Read(arena.World).IsWalk.ShouldBeTrue();
        player.Notice(key);
        player.Read(arena.World).IsWalk.ShouldBeFalse();
    }

    /// <summary>A dodge carries the champion out of reach, and nothing touches him meanwhile.</summary>
    [Test]
    public async Task DodgesOutOfReach()
    {
        arena = new Arena(TestScene, house, true);
        Hero hero = arena.World.Hero;
        await arena.Pass(0.3f);
        Vector3 before = hero.GlobalPosition;
        arena.Pilot.Tap(new Intent { Dodge = true, Move = Vector3.Right });
        (await arena.Until(() => hero.State == HeroState.Dodge)).ShouldBeTrue();
        hero.Suffer(new Hit(null, 20, Vector3.Left, 1)).ShouldBe(HitResult.Missed);
        (await arena.Until(() => hero.State != HeroState.Dodge)).ShouldBeTrue();
        hero.GlobalPosition.DistanceTo(before).ShouldBeGreaterThan(2);
        hero.Health.ShouldBe(100);
    }

    /// <summary>A minion that is woken comes and strikes, and is heard before it does.</summary>
    [Test]
    public async Task IsAttackedByMinions()
    {
        arena = new Arena(TestScene, house, false);
        Foe foe = arena.Face(CastId.Rusher, 5);
        foe.IsTame = false;
        foe.Wake(arena.World.Hero);
        (await arena.Until(() => arena.World.Hero.Health < 100, 15)).ShouldBeTrue();
        arena.World.Hero.Health.ShouldBe(80, 0.01f);
        house.Sounds.Heard.ShouldContain(Noise.FoeAttack);
    }

    /// <summary>A minion that has got behind the wall of the stair finds back to the hero, so that no fight waits for one that cannot come.</summary>
    [Test]
    public async Task FindsBackFromBehindAWall()
    {
        arena = new Arena(TestScene, house, true, VaultArea.Carvings);
        Hero hero = arena.World.Hero;
        hero.Put(new Vector3(0, 0, -20), Compass.North);
        arena.World.Camera.Settle(Compass.South);
        Foe foe = arena.World.Bring(arena.World.Kinds[CastId.Thrower], new Vector3(0, -2.7f, -28.4f), Compass.South);
        foe.Wake(hero, false);
        await arena.Pass(0.5f);
        arena.World.Sees(foe, hero).ShouldBeTrue();
        foe.Put(new Vector3(-7.9f, -5.98f, -34.5f), Compass.South);
        await arena.Pass(0.5f);
        arena.World.Sees(foe, hero).ShouldBeFalse();
        (await arena.Until(() => arena.World.Sees(foe, hero), 20)).ShouldBeTrue();
    }

    /// <summary>Only as many of a crowd strike at once as the difficulty allows, and never two in the same moment.</summary>
    [Test]
    public void LetsOnlyAFewStrikeAtOnce()
    {
        arena = new Arena(TestScene, house, true);
        Foe[] crowd = [arena.Face(CastId.Rusher), arena.Face(CastId.Rusher, 2.5f), arena.Face(CastId.Rusher, 3.5f)];
        AttackRing ring = new(2);
        ring.Ask(crowd[0], 1).ShouldBeTrue();
        ring.Ask(crowd[1], 1.1).ShouldBeFalse();
        ring.Ask(crowd[1], 1.5).ShouldBeTrue();
        ring.Ask(crowd[2], 2).ShouldBeFalse();
        ring.Leave(crowd[0]);
        ring.Ask(crowd[2], 2).ShouldBeTrue();

        // Whoever never gives the turn back loses it.
        ring.Ask(crowd[0], 9).ShouldBeTrue();
    }

    /// <summary>A world that stands still stands still in everything.</summary>
    [Test]
    public async Task StandsStill()
    {
        arena = new Arena(TestScene, house, true);
        await arena.Pass(0.3f);
        arena.World.IsStill = true;
        double now = arena.World.Clock.Now;
        Vector3 place = arena.World.Hero.GlobalPosition;
        arena.Pilot.Held = new Intent { Move = Vector3.Right };

        for (int frame = 0; frame < 10; frame++)
        {
            await TestScene.ToSignal(TestScene.GetTree(), SceneTree.SignalName.ProcessFrame);
        }

        arena.World.Clock.Now.ShouldBe(now);
        arena.World.Hero.GlobalPosition.ShouldBe(place);
    }

    private async Task<float> Speed(Intent how)
    {
        Hero hero = arena.World.Hero;
        hero.Put(new Vector3(0, 0.1f, -8), Compass.North);
        arena.Pilot.Held = how with { Move = Vector3.Forward };
        await arena.Pass(0.6f);
        float speed = hero.Pace;
        arena.Pilot.Held = new Intent();
        await arena.Pass(0.4f);
        return speed;
    }

    private async Task<float> Leap()
    {
        await arena.Pass(0.4f);
        float ground = arena.World.Hero.GlobalPosition.Y;
        float top = 0;
        arena.Pilot.Tap(new Intent { Jump = true, IsJumpHeld = true });
        arena.Pilot.Held = new Intent { IsJumpHeld = true };
        await arena.Until(() =>
        {
            top = MathF.Max(top, arena.World.Hero.GlobalPosition.Y - ground);
            return false;
        }, 1.4f);
        arena.Pilot.Held = new Intent();
        return top;
    }
}
