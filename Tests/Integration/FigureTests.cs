namespace Markwardt.MaximumMight;

/// <summary>Tests the bodies as they are in the game.</summary>
/// <param name="testScene">The scene the tests run in.</param>
internal sealed class FigureTests(Node testScene) : TestClass(testScene)
{
    private readonly string[] wanted = ["Idle", "Ready", "Walk", "Run", "Talk", "Greet", "Charm", "Strike", "Cheer"];
    private readonly Dictionary<CastId, string[]> scenes = new()
    {
        [CastId.Fenn] = ["Challenge", "Evade", "EvadeBack", "LeapCut", "SpinCut", "SlideCut", "Riposte", "Flurry", "Lock", "LockBreak", "Flung", "RiseWorn", "Shoutout", "LastBlow", "Fall"],
        [CastId.Headsman] = ["Plummet", "Crash", "Slam", "Whirl", "LeapSlam", "Kick", "Lock", "LockBroken", "KneeHit", "HelmHit", "Laugh", "Execute", "Pound"],
        [CastId.Rusher] = ["Scale", "Mount", "JumpDown", "Plunge", "PlungeLand", "Pounce", "Swept"],
        [CastId.Thrower] = ["Scale", "Mount", "JumpDown", "Plunge", "PlungeLand", "Swept"],
        [CastId.Hob] = ["Hooked", "Sit", "SitTalk"],
        [CastId.Wat] = ["Kindle", "KegStand"],
        [CastId.Jory] = ["Strain", "HeaveBreak"],
        [CastId.Tam] = ["Strain", "HeaveBreak", "LegHurt"],
        [CastId.Soldier] = ["Lifted", "Sit", "SitTalk"],
        [CastId.Champion] = ["DoorSmash", "PeerDown", "Brace", "LeapOut", "Freefall", "DiveDown", "HeroLand", "PatDown", "CarryStone", "CarryWalk", "SetStone", "Lifted", "Rest"]
    };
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

    /// <summary>Everybody has the movements of the scenes they play in, and those that go round close without a jerk.</summary>
    [Test]
    public void GivesEverybodyTheirScenes()
    {
        ClipBook book = new();

        foreach ((CastId who, string[] clips) in scenes)
        {
            Figure figure = Make(who);
            clips.Except(figure.Own).ShouldBeEmpty($"{who}");

            foreach (string clip in clips.Where(book.IsLoop))
            {
                foreach (string bone in new[] { "Hips", "Head", "LeftHand", "RightHand", "LeftFoot", "RightFoot" })
                {
                    Vector3 end = figure.Motion.JointAt(clip, figure.Motion.LengthOf(clip) - 0.001f, bone).Origin;
                    end.DistanceTo(figure.Motion.JointAt(clip, 0, bone).Origin).ShouldBeLessThan(0.03f, $"{who}, {clip}, {bone}");
                }
            }

            figure.Free();
        }
    }

    /// <summary>The dead lie on the ground, from the head to the feet.</summary>
    [Test]
    public void LaysTheDeadOnTheGround()
    {
        foreach ((CastId who, string clip) in new[] { (CastId.Fenn, "LastBlow"), (CastId.Fenn, "Fall"), (CastId.Hob, "Hooked"), (CastId.Hob, "Fall") })
        {
            Figure figure = Make(who);

            foreach (string bone in new[] { "Head", "Hips", "LeftHand", "RightHand", "LeftLowerLeg", "RightLowerLeg", "LeftFoot", "RightFoot" })
            {
                figure.Motion.JointAt(clip, figure.Motion.LengthOf(clip), bone).Origin.Y.ShouldBeInRange(-0.02f, 0.4f, $"{who}, {clip}, {bone}");
            }

            figure.Free();
        }
    }

    /// <summary>The champion rolls with his sword in hand, and it goes neither through the floor nor through himself.</summary>
    [Test]
    public void RollsPastTheSword()
    {
        Figure figure = Make(CastId.Champion);

        for (float time = 0.14f; time < 1.2f; time += 0.02f)
        {
            Transform3D hold = figure.Motion.JointAt("Roll", time, "WeaponR");
            Vector3 tip = hold * new Vector3(0, figure.WeaponLength, 0);
            tip.Y.ShouldBeGreaterThan(0, $"{time:0.00}");

            foreach ((string from, string to, float room) in new[] { ("Neck", "Head", 0.2f), ("RightUpperLeg", "RightLowerLeg", 0.11f), ("RightLowerLeg", "RightFoot", 0.11f) })
            {
                Vector3[] near = Geometry3D.GetClosestPointsBetweenSegments(hold * new Vector3(0, 0.12f, 0), tip, figure.Motion.JointAt("Roll", time, from).Origin, figure.Motion.JointAt("Roll", time, to).Origin);
                near[0].DistanceTo(near[1]).ShouldBeGreaterThan(room, $"{time:0.00}, {to}");
            }
        }

        figure.Free();
    }

    /// <summary>What is soft on the women bounces when they are moved, and comes to rest again.</summary>
    [Test]
    public void BouncesWhatIsSoft()
    {
        string[] soft = ["Jiggle_BustLeft", "Jiggle_BustRight", "Jiggle_SeatLeft", "Jiggle_SeatRight"];

        foreach (CastId who in new[] { CastId.Aurelia, CastId.Kessa, CastId.Sigrun, CastId.Selvira, CastId.Hespera, CastId.Tamsin })
        {
            Figure figure = Make(who);
            soft.ShouldAllBe(name => figure.Skeleton.FindBone(name) >= 0, $"{who}");
            int bust = figure.Skeleton.FindBone(soft[0]);
            Vector3 rest = figure.Skeleton.GetBoneRest(bust).Origin;
            figure.Refresh(1f / 60);

            figure.Position += Vector3.Up * 0.1f;
            figure.Refresh(1f / 60);
            figure.Skeleton.GetBonePosePosition(bust).DistanceTo(rest).ShouldBeGreaterThan(0.005f, $"{who}");

            for (int frame = 0; frame < 240; frame++)
            {
                figure.Refresh(1f / 60);
            }

            figure.Skeleton.GetBonePosePosition(bust).DistanceTo(rest).ShouldBeLessThan(0.001f, $"{who}");
            figure.Free();
        }
    }

    /// <summary>Hair that hangs down a back lies there at rest, and nothing that stands for the trunk pushes it off.</summary>
    [Test]
    public void LetsHairLieOnTheBack()
    {
        foreach (CastId who in new[] { CastId.Aurelia, CastId.Kessa, CastId.Sigrun, CastId.Selvira, CastId.Tamsin })
        {
            Figure figure = Make(who);
            Skeleton3D skeleton = figure.Skeleton;
            SpringBoneSimulator3D swing = skeleton.GetNode<SpringBoneSimulator3D>("Swing");
            SpringBoneCollisionCapsule3D[] trunk = [.. swing.GetChildren().OfType<SpringBoneCollisionCapsule3D>().Where(guard => guard.BoneName is "Hips" or "Chest")];
            int behind = 0;

            for (int chain = 0; chain < swing.SettingCount; chain++)
            {
                int bone = skeleton.FindBone(swing.GetEndBoneName(chain));
                int root = skeleton.FindBone(swing.GetRootBoneName(chain));

                if (!swing.GetRootBoneName(chain).StartsWith("Hair_", StringComparison.Ordinal) || skeleton.GetBoneGlobalRest(bone).Origin.Z > -0.05f)
                {
                    continue;
                }

                behind++;
                string[] spared = [.. Enumerable.Range(0, swing.GetExcludeCollisionCount(chain)).Select(index => swing.GetExcludeCollisionPath(chain, index).ToString())];

                for (; bone != root; bone = skeleton.GetBoneParent(bone))
                {
                    Vector3 joint = skeleton.GetBoneGlobalRest(bone).Origin;

                    foreach (SpringBoneCollisionCapsule3D guard in trunk.Where(guard => !spared.Contains(guard.Name.ToString())))
                    {
                        Transform3D place = skeleton.GetBoneGlobalRest(skeleton.FindBone(guard.BoneName)) * new Transform3D(new Basis(guard.RotationOffset), guard.PositionOffset);
                        Vector3 half = Vector3.Up * ((guard.Height * 0.5f) - guard.Radius);
                        joint.DistanceTo(Geometry3D.GetClosestPointToSegment(joint, place * -half, place * half)).ShouldBeGreaterThan(guard.Radius + swing.GetRadius(chain), $"{who}, {skeleton.GetBoneName(bone)}, {guard.Name}");
                    }
                }
            }

            behind.ShouldBeGreaterThan(0, $"{who}");
            figure.Free();
        }
    }

    /// <summary>Hair that falls in front is kept out of the bust: each side has a ball that moves as it bounces.</summary>
    [Test]
    public void KeepsHairOutOfTheBust()
    {
        foreach (CastId who in new[] { CastId.Aurelia, CastId.Kessa, CastId.Sigrun, CastId.Selvira, CastId.Tamsin })
        {
            Figure figure = Make(who);
            SpringBoneCollisionSphere3D[] balls = [.. figure.Skeleton.GetNode("Swing").GetChildren().OfType<SpringBoneCollisionSphere3D>().Where(ball => ball.BoneName.StartsWith("Jiggle_Bust", StringComparison.Ordinal))];
            string.Join(", ", balls.Select(ball => ball.BoneName).Order(StringComparer.Ordinal)).ShouldBe("Jiggle_BustLeft, Jiggle_BustRight", $"{who}");
            balls.ShouldAllBe(ball => ball.Radius > 0.04f, $"{who}");
            figure.Free();
        }
    }

    /// <summary>Panels that hang behind are kept out of the seat: each side has a ball that moves as it bounces.</summary>
    [Test]
    public void KeepsPanelsOutOfTheSeat()
    {
        foreach (CastId who in new[] { CastId.Aurelia, CastId.Kessa, CastId.Sigrun, CastId.Selvira, CastId.Hespera, CastId.Tamsin })
        {
            Figure figure = Make(who);
            SpringBoneCollisionSphere3D[] balls = [.. figure.Skeleton.GetNode("Swing").GetChildren().OfType<SpringBoneCollisionSphere3D>().Where(ball => ball.BoneName.StartsWith("Jiggle_Seat", StringComparison.Ordinal))];
            string.Join(", ", balls.Select(ball => ball.BoneName).Order(StringComparer.Ordinal)).ShouldBe("Jiggle_SeatLeft, Jiggle_SeatRight", $"{who}");
            balls.ShouldAllBe(ball => ball.Radius > 0.06f, $"{who}");
            figure.Free();
        }
    }

    /// <summary>The chest of the champion is evened out where his arms are spread or raised, and stays as it was sculpted while he stands.</summary>
    [Test]
    public void DrawsOutTheChampionsChest()
    {
        Figure figure = Make(CastId.Champion);
        MeshInstance3D shoulders = figure.FindChildren("Shoulders", nameof(MeshInstance3D), true, false).OfType<MeshInstance3D>().Single();
        new[] { "Left", "Right" }.ShouldAllBe(side => figure.Skeleton.FindBone($"Half_{side}UpperArm") >= 0);

        foreach ((string clip, float time, float spread, float raised) in new[] { ("Idle", 0, 0, 0), ("Lifted", 2, 1, 0), ("LeapOut", 0.4f, 0, 1) })
        {
            figure.Motion.Perform(clip, 0.01f, from: time, until: time, holds: true);
            figure.Advance(1);

            foreach (string side in new[] { "Left", "Right" })
            {
                shoulders.GetBlendShapeValue(shoulders.FindBlendShapeByName($"{side}Spread")).ShouldBe(spread, 0.35f, $"{clip}, {side}");
                shoulders.GetBlendShapeValue(shoulders.FindBlendShapeByName($"{side}Raised")).ShouldBe(raised, 0.35f, $"{clip}, {side}");
            }
        }

        figure.Free();
    }

    /// <summary>Head and eyes turn to what somebody looks at without a jerk, no neck is twisted, and both come back again.</summary>
    [Test]
    public void TurnsTheHeadToWhatItLooksAt()
    {
        foreach (CastId who in new[] { CastId.Soldier, CastId.Fenn, CastId.Wat, CastId.Hob, CastId.Jory, CastId.Tam, CastId.Champion })
        {
            Figure figure = Make(who);
            figure.Motion.Repeat("Idle", 0);
            figure.Advance(1f / 60);
            Vector3 eyes = figure.HeadPlace;

            foreach ((float degrees, float least, float most) in new[] { (50f, 20f, 65f), (-50, -65, -20), (80, 30, 75), (175, -50, 50) })
            {
                float turn = Mathf.DegToRad(degrees);
                figure.Watched = eyes + (new Vector3(MathF.Sin(turn), 0, MathF.Cos(turn)) * 3);
                float before = Aside(figure);

                for (int frame = 0; frame < 180; frame++)
                {
                    figure.Advance(1f / 60);
                    float now = Aside(figure);
                    MathF.Abs(now - before).ShouldBeLessThan(11, $"{who}, {degrees}, {frame}");
                    before = now;
                }

                before.ShouldBeInRange(least, most, $"{who}, {degrees}");
            }

            figure.Free();
        }
    }

    /// <summary>A shout opens and shuts the mouth, while a roar without words keeps it open.</summary>
    [Test]
    public void ShoutsInWords()
    {
        Figure figure = Make(CastId.Soldier);
        MeshInstance3D face = figure.FindChildren("Face", nameof(MeshInstance3D), true, false).OfType<MeshInstance3D>().Single();
        int open = face.FindBlendShapeByName("Open");
        figure.Face.Mood = Mood.Roaring;

        foreach ((bool isTalking, float least) in new[] { (false, 0.9f), (true, 0) })
        {
            figure.Face.IsTalking = isTalking;
            figure.Advance(1);
            List<float> seen = [];

            for (int frame = 0; frame < 120; frame++)
            {
                figure.Advance(1f / 60);
                seen.Add(face.GetBlendShapeValue(open));
            }

            seen.Min().ShouldBeInRange(least, isTalking ? 0.5f : 1);
            seen.Max().ShouldBeGreaterThan(0.85f);
        }

        figure.Free();
    }

    /// <summary>Whoever shouts while he runs looks like it, whatever he feels, and as before when he has finished. Nobody shouts out of the pain of a wound.</summary>
    [Test]
    public void ShoutsWhateverHeFeels()
    {
        Figure figure = Make(CastId.Fenn);
        MeshInstance3D face = figure.FindChildren("Face", nameof(MeshInstance3D), true, false).OfType<MeshInstance3D>().Single();
        int open = face.FindBlendShapeByName("Open");

        foreach ((Mood mood, bool isShouting, float least, float most) in new[] { (Mood.Calm, true, 0.85f, 1f), (Mood.Calm, false, 0, 0.2f), (Mood.Grim, true, 0.85f, 1), (Mood.Asleep, true, 0, 0.2f) })
        {
            figure.Face.Mood = mood;
            figure.Face.IsShouting = isShouting;
            figure.Advance(1);
            figure.Advance(1);
            face.GetBlendShapeValue(open).ShouldBeInRange(least, most, $"{mood}, {isShouting}");
            figure.Face.Mood.ShouldBe(mood);
        }

        figure.Free();
    }

    // How far the head is turned to the left, in degrees.
    private float Aside(Figure figure)
    {
        int head = figure.Skeleton.FindBone("Head");
        Vector3 way = figure.Skeleton.GetBoneGlobalPose(head).Basis * figure.Skeleton.GetBoneGlobalRest(head).Basis.Inverse() * Vector3.Back;
        return Mathf.RadToDeg(MathF.Atan2(way.X, way.Z));
    }

    private Figure Make(CastId who)
    {
        Figure figure = house.Kit.Figures.Make(who);
        TestScene.AddChild(figure);
        return figure;
    }

    /// <summary>Models that nobody needs any more are let go of, and can be had again.</summary>
    [Test]
    public void LetsGoOfModels()
    {
        FigureStore figures = new(new CastBook(), new Palette());
        figures.Make(CastId.Soldier).Free();
        figures.Make(CastId.Tiger).Free();
        figures.Keep(CastId.Soldier);
        figures.IsReady(CastId.Soldier).ShouldBeTrue();
        figures.IsReady(CastId.Tiger).ShouldBeFalse();
        figures.Order(CastId.Tiger);
        Figure again = figures.Make(CastId.Tiger);
        again.Motion.Knows("Sit").ShouldBeTrue();
        again.Free();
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
