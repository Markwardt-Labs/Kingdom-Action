namespace Markwardt.MaximumMight;

/// <summary>Tests the bodies as they are in the game.</summary>
/// <param name="testScene">The scene the tests run in.</param>
internal sealed class FigureTests(Node testScene) : TestClass(testScene)
{
    private readonly string[] wanted = ["Idle", "Ready", "Walk", "Run", "Talk", "Greet", "Charm", "Strike", "Cheer"];
    private Playhouse house = null!;

    /// <summary>Opens the house.</summary>
    [SetupAll]
    public void Setup()
        => house = new Playhouse();

    /// <summary>Everybody has a body that stands on the ground and can stand, walk and run.</summary>
    [Test]
    public void GivesEverybodyABody()
    {
        house.Kit.Figures.Present.Count.ShouldBe(house.Kit.Cast.All.Count);

        foreach (CastMember member in house.Kit.Cast.All)
        {
            Figure figure = Make(member.Id);
            figure.Height.ShouldBeInRange(member.Id == CastId.Tiger ? 0.8f : 1.5f, 2.5f, member.Name);
            new[] { "Idle", "Walk", "Run" }.ShouldAllBe(clip => figure.Motion.Knows(clip));
            figure.Motion.PaceOf("Run").ShouldBeGreaterThan(figure.Motion.PaceOf("Walk"), member.Name);
            figure.Free();
        }
    }

    /// <summary>Every companion can do everything the hall of heroes offers, each in a way of their own.</summary>
    [Test]
    public void GivesEveryCompanionTheirOwnMovements()
    {
        foreach (CastMember member in house.Kit.Cast.All.Where(member => member.Group == CastGroup.Companions && member.Id != CastId.Tiger))
        {
            Figure figure = Make(member.Id);
            wanted.Except(figure.Own).ShouldBeEmpty(member.Name);
            figure.Free();
        }
    }

    /// <summary>Every blow lands before its movement is over.</summary>
    [Test]
    public void LandsBlowsWithinTheirMovements()
    {
        BlowBook blows = new();
        FoeBook foes = new();
        Check(CastId.Soldier, blows.Swing);
        Check(CastId.Champion, [.. blows.Lights, blows.Heavy, blows.Finisher, blows.Air]);

        foreach (CastId who in new[] { CastId.Rusher, CastId.Bearer, CastId.Thrower, CastId.Headsman })
        {
            Check(who, foes[who].First, foes[who].Second);
        }
    }

    /// <summary>The feet of whoever walks stay near the ground, and the head stays above the hips.</summary>
    [Test]
    public void KeepsBodiesUpright()
    {
        foreach (CastMember member in house.Kit.Cast.All.Where(member => member.Id != CastId.Tiger))
        {
            Figure figure = Make(member.Id);

            foreach (string clip in new[] { "Idle", "Walk", "Run" })
            {
                for (float share = 0; share < 1; share += 0.2f)
                {
                    float time = share * figure.Motion.LengthOf(clip);
                    float left = figure.Motion.JointAt(clip, time, "LeftFoot").Origin.Y;
                    float right = figure.Motion.JointAt(clip, time, "RightFoot").Origin.Y;
                    MathF.Min(left, right).ShouldBeInRange(-0.05f, clip == "Run" ? 0.55f : 0.25f, $"{member.Name}, {clip}");
                    figure.Motion.JointAt(clip, time, "Head").Origin.Y.ShouldBeGreaterThan(figure.Motion.JointAt(clip, time, "Hips").Origin.Y, $"{member.Name}, {clip}");
                }
            }

            figure.Free();
        }
    }

    /// <summary>What is soft on Aurelia bounces when she is moved, and comes to rest again.</summary>
    [Test]
    public void BouncesWhatIsSoft()
    {
        Figure figure = Make(CastId.Aurelia);
        string[] soft = ["Jiggle_BustLeft", "Jiggle_BustRight", "Jiggle_SeatLeft", "Jiggle_SeatRight"];
        soft.ShouldAllBe(name => figure.Skeleton.FindBone(name) >= 0);
        int bust = figure.Skeleton.FindBone(soft[0]);
        Vector3 rest = figure.Skeleton.GetBoneRest(bust).Origin;
        figure.Refresh(1f / 60);

        figure.Position += Vector3.Up * 0.1f;
        figure.Refresh(1f / 60);
        figure.Skeleton.GetBonePosePosition(bust).DistanceTo(rest).ShouldBeGreaterThan(0.005f);

        for (int frame = 0; frame < 240; frame++)
        {
            figure.Refresh(1f / 60);
        }

        figure.Skeleton.GetBonePosePosition(bust).DistanceTo(rest).ShouldBeLessThan(0.001f);
        figure.Free();
    }

    private Figure Make(CastId who)
    {
        Figure figure = house.Kit.Figures.Make(who);
        TestScene.AddChild(figure);
        return figure;
    }

    private void Check(CastId who, params Blow[] blows)
    {
        Figure figure = Make(who);

        foreach (Blow blow in blows)
        {
            figure.Motion.Knows(blow.Clip).ShouldBeTrue($"{who}, {blow.Clip}");
            blow.Impacts.ShouldAllBe(time => time < figure.Motion.LengthOf(blow.Clip));
        }

        figure.Free();
    }
}
