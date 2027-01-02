namespace Markwardt.MaximumMight;

/// <summary>Tests the way down with the squad: nobody is left behind, and nobody gets out of the way of the story.</summary>
/// <param name="testScene">The scene the tests run in.</param>
internal sealed class SquadTests(Node testScene) : TestClass(testScene)
{
    private readonly ScriptedPilot pilot = new();
    private Playhouse house = null!;
    private Veil veil = null!;
    private Session session = null!;

    private Hero Hero => session.World.Hero;

    /// <summary>Opens the house and hurries time.</summary>
    [SetupAll]
    public void SetupAll()
    {
        house = new Playhouse();
        veil = new Veil();
        TestScene.AddChild(veil);
        Engine.TimeScale = 3;
    }

    /// <summary>Leaves everything as it was found.</summary>
    [CleanupAll]
    public void CleanupAll()
    {
        Engine.TimeScale = 1;
        veil.QueueFree();
    }

    /// <summary>Takes the world away.</summary>
    [Cleanup]
    public void Cleanup()
    {
        session.Close();
        TestScene.RemoveChild(session);
        session.QueueFree();
        pilot.Held = new Intent();
    }

    /// <summary>Whoever leaves the scene just as the doors begin to close is not shut out.</summary>
    [Test]
    public async Task ShutsNobodyOut()
    {
        Begin(StoryPoint.Doors);
        await Pass(0.5f);
        session.Stage.Leave();
        (await house.Until(TestScene, () => !session.Stage.IsScene, 10)).ShouldBeTrue();
        Hero.Put(new Vector3(0.6f, 0, 1.6f), Compass.North);
        (await house.Until(TestScene, Push, 20)).ShouldBeTrue();
        house.Sounds.Heard.Clear();
        (await house.Until(TestScene, () => house.Sounds.Heard.Count(noise => noise == Noise.DoorStone) == 2, 60)).ShouldBeTrue();
        session.Stage.Leave();
        (await house.Until(TestScene, () => !session.Stage.IsScene, 10)).ShouldBeTrue();
        pilot.Held = new Intent { Move = Vector3.Back, IsSprint = true };
        await Pass(4);
        Hero.GlobalPosition.Z.ShouldBeLessThan(-0.6f);
    }

    /// <summary>Nobody goes back to where the swarm comes from, or he would find the great doors whole and nobody there.</summary>
    [Test]
    public async Task LetsNobodyBackToTheDoors()
    {
        Begin(StoryPoint.FirstBlood);
        (await house.Until(TestScene, () => house.Sounds.Heard.Contains(Noise.DoorSlam), 20)).ShouldBeTrue();
        pilot.Held = new Intent { Move = Vector3.Back };
        await Pass(4);
        Hero.GlobalPosition.Z.ShouldBeLessThan(-81);
    }

    /// <summary>Until the squad has finished talking and the scene on the balcony begins, he does not run on without it.</summary>
    [Test]
    public async Task WaitsOnTheBalcony()
    {
        Begin(StoryPoint.FirstBlood);
        (await house.Until(TestScene, () => house.Sounds.Heard.Contains(Noise.DoorSlam), 20)).ShouldBeTrue();
        Hero.Put(new Vector3(8, -18, -108), Compass.East);
        await Pass(0.3f);
        session.Stage.IsTalking.ShouldBeTrue();
        Hero.Put(new Vector3(12.7f, -18, -104), Compass.South);
        pilot.Held = new Intent { Move = Vector3.Back };
        (await house.Until(TestScene, () => session.Stage.IsScene, 40)).ShouldBeTrue();
        Hero.GlobalPosition.Y.ShouldBeGreaterThan(-18.5f);
    }

    /// <summary>The squad wins the first fight so fast that how to attack is explained for longer than it lasts, until he has tried it.</summary>
    [Test]
    public async Task ExplainsHowToAttack()
    {
        Begin(StoryPoint.FirstBlood, "first blood");
        (await house.Until(TestScene, () => house.Sounds.Heard.Contains(Noise.DoorSlam), 20)).ShouldBeTrue();
        Hero.Put(new Vector3(8, -18, -108), Compass.East);
        (await house.Until(TestScene, () => session.World.Foes.Count == 2 && !session.Stage.IsScene, 60)).ShouldBeTrue();
        (await house.Until(TestScene, () => session.World.Foes.All(foe => !foe.IsAlive), 30)).ShouldBeTrue();
        await Pass(1);
        session.Overlay.Hints.Explained.ShouldBe("Attack");
        pilot.Tap(new Intent { Light = true });
        await Pass(0.5f);
        session.Overlay.Hints.Explained.ShouldBeNull();
    }

    /// <summary>On the bridge one of them is left to the hero until he has learned to block, and the squad helps him when he does not.</summary>
    [Test]
    public async Task LeavesHimOneToBlock()
    {
        Begin(StoryPoint.HoldingTheLine, "the line");
        await Pass(1);
        Hero.Put(new Vector3(0, -30, -149.5f), Compass.North);
        (await house.Until(TestScene, () => session.World.Foes.Any(foe => foe.IsSpared) && !session.Stage.IsScene, 60)).ShouldBeTrue();
        pilot.Held = new Intent { IsBlock = true };
        (await house.Until(TestScene, () => session.Stage.Blocks >= 1, 7)).ShouldBeTrue();
        (await house.Until(TestScene, () => session.World.Foes.All(foe => !foe.IsAlive), 30)).ShouldBeTrue();
    }

    /// <summary>Whoever goes on from the bridge has the squad on his side of the gate that has just been shut.</summary>
    [Test]
    public async Task LeavesNobodyBehindTheGate()
    {
        Begin(StoryPoint.HoldingTheLine);
        await Pass(8);
        session.World.Comrades.Count.ShouldBe(4);
        session.World.Comrades.ShouldAllBe(comrade => comrade.GlobalPosition.Z < -113.6f);
    }

    /// <summary>Whoever goes on from the cistern does not get back onto what is left of the bridge either.</summary>
    [Test]
    public async Task KeepsEverybodyOffTheBrokenBridge()
    {
        Begin(StoryPoint.Alone);
        await Pass(0.5f);
        Hero.Put(new Vector3(0, -30, -185), Compass.South);
        pilot.Held = new Intent { Move = Vector3.Back };
        await Pass(4);
        Hero.GlobalPosition.Z.ShouldBeLessThan(-180.6f);
    }

    /// <summary>Those who follow him take the way he has walked, and not the one he has fallen.</summary>
    [Test]
    public async Task FollowsNobodyThroughTheAir()
    {
        Begin(StoryPoint.Alone);
        await Pass(0.5f);
        Hero.Put(Hero.GlobalPosition + new Vector3(0, 6, 0), Compass.North);
        await Pass(0.3f);
        Hero.IsOnFloor().ShouldBeFalse();
        session.World.Path.Behind(0).Place.Y.ShouldBeLessThan(-33);
    }

    private void Begin(StoryPoint point, params string[] seen)
    {
        house.Sounds.Heard.Clear();
        session = new(house.Kit, pilot, house.At(point), [.. seen], veil);
        TestScene.AddChild(session);
    }

    private bool Push()
    {
        pilot.Tap(new Intent { Act = true });
        return session.Stage.IsScene;
    }

    private async Task Pass(float seconds)
    {
        double end = session.World.Clock.Now + seconds;
        (await house.Until(TestScene, () => session.World.Clock.Now >= end, seconds * 20)).ShouldBeTrue();
    }
}
