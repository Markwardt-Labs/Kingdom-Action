namespace Markwardt.MaximumMight;

/// <summary>Tests that bodies move over the ground as if they stood on it.</summary>
/// <param name="testScene">The scene the tests run in.</param>
internal sealed class GaitTests(Node testScene) : TestClass(testScene)
{
    private readonly string[] sides = ["Left", "Right"];
    private Playhouse house = null!;
    private Arena arena = null!;

    /// <summary>Opens the house.</summary>
    [SetupAll]
    public void SetupAll()
        => house = new Playhouse();

    /// <summary>Takes the world of a test away.</summary>
    [Cleanup]
    public void Cleanup()
        => arena.Close();

    /// <summary>The feet of whoever runs stay where they come down.</summary>
    [Test]
    public async Task PlantsTheFeetOfARunner()
    {
        arena = new Arena(TestScene, house, true);
        Hero hero = arena.World.Hero;
        hero.Put(new Vector3(0, 0, -20), Compass.South);
        arena.Pilot.Held = new Intent { Move = Vector3.Back };
        await arena.Pass(0.6f);
        (await Slide(hero, 1.3f)).ShouldBeLessThan(1);
    }

    /// <summary>A raider that circles the hero sets its feet to the side and does not glide.</summary>
    [Test]
    public async Task StepsSidewaysAroundSomebody()
    {
        arena = new Arena(TestScene, house, true);
        Foe foe = arena.Face(CastId.Rusher, 4);
        foe.Wake(arena.World.Hero, false);
        await arena.Pass(1);
        (await Slide(foe, 4)).ShouldBeLessThan(1.1f);
    }

    /// <summary>Minions of one kind who come in together neither stand nor march in step.</summary>
    [Test]
    public async Task MarchesOutOfStep()
    {
        arena = new Arena(TestScene, house, true);
        Foe[] foes = [.. Enumerable.Range(0, 5).Select(index => arena.World.Bring(arena.World.Kinds[CastId.Rusher], new Vector3((index - 2) * 1.5f, 0, -20), Compass.South))];
        await arena.Pass(1);
        (await Spread("Chest")).ShouldBeGreaterThan(0.008f);

        foreach (Foe foe in foes)
        {
            foe.Send(foe.GlobalPosition + new Vector3(0, 0, 7), 1.6f);
        }

        await arena.Pass(1);
        (await Spread("LeftFoot")).ShouldBeGreaterThan(0.15f);

        // How far apart the same bone is in all of them, at most.
        async Task<float> Spread(string bone)
        {
            float most = 0;
            double end = arena.World.Clock.Now + 1.5;
            await arena.Until(() =>
            {
                Vector3[] places = [.. foes.Select(foe => foe.Figure.Joint(bone).Origin - foe.GlobalPosition)];
                most = MathF.Max(most, places.Max(place => place.DistanceTo(places[0])));
                return arena.World.Clock.Now >= end;
            }, 20);
            return most;
        }
    }

    /// <summary>The feet of whoever is stopped by a wall do not jump from a run into a walk.</summary>
    [Test]
    public async Task ComesToRestAtAWall()
    {
        arena = new Arena(TestScene, house, true);
        Hero hero = arena.World.Hero;
        arena.Build(hero.GlobalPosition + new Vector3(0, 3, -4.5f), new Vector3(6, 3, 1));
        arena.Pilot.Held = new Intent { Move = Vector3.Forward };
        Dictionary<string, Vector3> before = [];
        double last = arena.World.Clock.Now;
        double end = last + 1.5;
        float most = 0;
        bool isStopped = false;
        await arena.Until(() =>
        {
            float passed = (float)(arena.World.Clock.Now - last);
            last = arena.World.Clock.Now;
            isStopped |= last > end - 0.5 && hero.Pace < 0.1f;

            foreach (string side in sides)
            {
                Vector3 place = hero.Figure.Joint($"{side}Foot").Origin - hero.GlobalPosition;
                most = passed is > 0.002f and < 0.018f && before.TryGetValue(side, out Vector3 old) ? MathF.Max(most, place.DistanceTo(old)) : most;
                before[side] = place;
            }

            return last >= end;
        }, 10);
        isStopped.ShouldBeTrue();
        most.ShouldBeLessThan(0.35f);
    }

    /// <summary>On stairs each foot goes as high as the ground below it, so that neither floats nor sinks in.</summary>
    [Test]
    public async Task SetsTheFeetOnStairs()
    {
        arena = new Arena(TestScene, house, true, VaultArea.Carvings);
        Hero hero = arena.World.Hero;
        hero.Put(new Vector3(0, 0, -21), Compass.North);
        arena.Pilot.Held = new Intent { Move = Vector3.Forward, IsWalk = true };
        List<float> gaps = [];
        (await arena.Until(() =>
        {
            if (hero.GlobalPosition.Y is < -0.7f and > -4)
            {
                gaps.Add(sides.Min(side => Sole(hero, side) is (Vector3 place, float height) && arena.World.Ray(place + Vector3.Up, place - Vector3.Up) is { } ground ? height - ground.Place.Y : 1));
            }

            return hero.GlobalPosition.Y < -4;
        }, 10)).ShouldBeTrue();
        gaps.Average(MathF.Abs).ShouldBeLessThan(0.04f);
    }

    /// <summary>A blow that is struck on stairs leaves both feet on the steps.</summary>
    [Test]
    public async Task KeepsTheFeetOnStairsInABlow()
    {
        arena = new Arena(TestScene, house, true, VaultArea.Carvings);
        Hero hero = arena.World.Hero;
        hero.Put(new Vector3(0, -2, -25), Compass.North);
        await arena.Pass(0.6f);
        arena.Pilot.Tap(new Intent { Light = true });
        float deepest = 0;
        double end = arena.World.Clock.Now + 0.8;
        await arena.Until(() =>
        {
            deepest = sides.Select(side => Sole(hero, side)).Aggregate(deepest, (least, sole) => arena.World.Ray(sole.Place + Vector3.Up, sole.Place - Vector3.Up) is { } ground ? MathF.Min(least, sole.Height - ground.Place.Y) : least);
            return arena.World.Clock.Now >= end;
        }, 10);
        deepest.ShouldBeGreaterThan(-0.18f);
    }

    /// <summary>The feet of whoever walks, strikes or comes to rest stay where they have come down.</summary>
    [Test]
    public async Task KeepsTheFeetWhereTheyStand()
    {
        arena = new Arena(TestScene, house, true);
        Hero hero = arena.World.Hero;
        hero.Put(new Vector3(0, 0, -20), Compass.South);
        arena.Pilot.Held = new Intent { Move = Vector3.Back, IsWalk = true };
        await arena.Pass(0.6f);
        (await Slip(hero, 1)).ShouldBeLessThan(0.25f);
        arena.Pilot.Held = new Intent();
        await arena.Pass(0.8f);
        arena.Pilot.Tap(new Intent { Light = true, Move = Vector3.Back });
        (await Slip(hero, 0.5f)).ShouldBeLessThan(1.2f);
    }

    /// <summary>A comrade that turns on the spot steps around, and does not turn like a statue on a plate.</summary>
    [Test]
    public async Task StepsAroundWhenTurning()
    {
        arena = new Arena(TestScene, house, true);
        Comrade comrade = arena.World.Bring(CastId.Fenn, new Vector3(2, 0, -10), Compass.South);
        comrade.IsActing = true;
        await arena.Pass(0.4f);
        float yaw = comrade.Yaw;
        comrade.Gaze = comrade.GlobalPosition + new Vector3(-3, 0, -3);
        (await Slip(comrade, 1.4f)).ShouldBeLessThan(0.5f);
        MathF.Abs(Mathf.Wrap(comrade.Yaw - yaw, -MathF.PI, MathF.PI)).ShouldBeGreaterThan(1.5f);
    }

    /// <summary>Whoever turns around out of a lunge turns where he stands, and his body does not swing around the place the lunge began from.</summary>
    [Test]
    public async Task TurnsOutOfALungeWhereHeStands()
    {
        arena = new Arena(TestScene, house, true);
        Figure figure = house.Kit.Figures.Make(CastId.Champion);
        arena.World.AddChild(figure);
        Animator motion = figure.Motion;
        motion.Repeat("Idle", 0);
        motion.Perform("Light3", 0, 1, 0, 0, true);
        Turn(0, 40);
        Vector3 lunging = figure.Joint("Hips").Origin;
        ((lunging - figure.GlobalPosition) with { Y = 0 }).Length().ShouldBeGreaterThan(0.3f);
        motion.Perform("Roll", 0.5f);
        Turn(MathF.PI, 1);
        ((figure.Joint("Hips").Origin - lunging) with { Y = 0 }).Length().ShouldBeLessThan(0.25f);
        await Task.CompletedTask;

        void Turn(float yaw, int steps)
        {
            for (int index = 0; index < steps; index++)
            {
                figure.Rotation = new Vector3(0, yaw, 0);
                motion.Place = new Transform3D(new Basis(Vector3.Up, yaw), figure.GlobalPosition);
                figure.Advance(1 / 60f);
            }
        }
    }

    /// <summary>Whoever climbs over an edge keeps a hand on it until he is above it.</summary>
    [Test]
    public async Task KeepsAHandOnTheEdge()
    {
        arena = new Arena(TestScene, house, true);
        Hero hero = arena.World.Hero;
        arena.Build(hero.GlobalPosition + new Vector3(0, 3, -3), new Vector3(4, 3, 2.5f));
        await arena.Pass(0.3f);
        arena.Pilot.Held = new Intent { Move = Vector3.Forward * 0.2f, IsJumpHeld = true };
        arena.Pilot.Tap(arena.Pilot.Held with { Jump = true });
        (await arena.Until(() => hero.State == HeroState.Hang, 3)).ShouldBeTrue();
        arena.Pilot.Held = new Intent();
        await arena.Pass(0.5f);
        arena.Pilot.Held = new Intent { Move = Vector3.Forward };
        (await arena.Until(() => hero.State == HeroState.Climb, 2)).ShouldBeTrue();
        arena.Pilot.Held = new Intent();
        float least = float.MaxValue;
        (await arena.Until(() =>
        {
            least = MathF.Min(least, sides.Max(side => hero.Figure.Joint($"{side}Hand").Origin.Y));
            return hero.State != HeroState.Climb;
        }, 2)).ShouldBeTrue();
        least.ShouldBeGreaterThan(2.7f);
        await arena.Pass(0.3f);
        hero.GlobalPosition.Y.ShouldBe(3, 0.05f);
    }

    /// <summary>Hair swings by the clock of the world, so that it flies as high in slow motion as it does otherwise.</summary>
    [Test]
    public async Task SwingsHairAsSlowlyAsTheWorld()
    {
        arena = new Arena(TestScene, house, true);
        float usual = await Fly(1);
        float slow = await Fly(0.3f);
        slow.ShouldBe(usual, 0.1f);

        async Task<float> Fly(float pace)
        {
            arena.World.Pace = pace;
            arena.Pilot.Held = new Intent { IsJumpHeld = true };
            await arena.Pass(1);
            Skeleton3D skeleton = arena.World.Hero.Figure.Skeleton;
            int chest = skeleton.FindBone("Chest");
            int tip = skeleton.FindBone("Hair_4_3");
            float most = float.MinValue;
            skeleton.SkeletonUpdated += See;
            arena.Pilot.Tap(arena.Pilot.Held with { Jump = true });
            await arena.Pass(1.5f);
            skeleton.SkeletonUpdated -= See;
            return most;

            void See()
                => most = MathF.Max(most, (skeleton.GetBoneGlobalPose(chest).AffineInverse() * skeleton.GetBoneGlobalPose(tip).Origin).Y);
        }
    }

    /// <summary>While a blow holds the world still, hair and cloth stand still with it.</summary>
    [Test]
    public async Task HoldsTheHairWithTheWorld()
    {
        arena = new Arena(TestScene, house, true);
        Figure figure = house.Kit.Figures.Make(CastId.Champion);
        arena.World.AddChild(figure);
        figure.Motion.Repeat("Run", 0);
        Skeleton3D skeleton = figure.Skeleton;
        int tip = skeleton.FindBone("Hair_4_3");
        Vector3 place = Vector3.Zero;
        skeleton.SkeletonUpdated += () => place = skeleton.GetBoneGlobalPose(tip).Origin;
        await Go(1 / 60f, 60);
        figure.Motion.Perform("Light1", 0.09f);
        await Go(1 / 60f, 13);
        Vector3 before = place;
        await Go(0.04f / 60, 2);
        place.DistanceTo(before).ShouldBeLessThan(0.01f);

        async Task Go(float step, int count)
        {
            for (int index = 0; index < count; index++)
            {
                figure.Advance(step);
                await TestScene.ToSignal(TestScene.GetTree(), SceneTree.SignalName.ProcessFrame);
            }
        }
    }

    /// <summary>Hair that is flung about by a run that begins and ends stays behind the neck it lies on, and is not thrown through it.</summary>
    [Test]
    public async Task KeepsTheHairBehindTheNeck()
    {
        arena = new Arena(TestScene, house, true);
        Figure figure = house.Kit.Figures.Make(CastId.Sigrun);
        arena.World.AddChild(figure);
        Skeleton3D skeleton = figure.Skeleton;
        int neck = skeleton.FindBone("Neck");
        int[] strands = [.. Enumerable.Range(0, skeleton.GetBoneCount()).Where(bone => skeleton.GetBoneName(bone).StartsWith("Hair_", StringComparison.Ordinal))];
        Vector3[] places = [];
        skeleton.SkeletonUpdated += () => places = [.. strands.Select(bone => (skeleton.GetBoneGlobalPose(neck).AffineInverse() * skeleton.GetBoneGlobalPose(bone)).Origin)];
        Vector3[] before = [];
        float longest = 0;

        foreach (string clip in new[] { "Idle", "Run", "Idle" })
        {
            figure.Motion.Repeat(clip);

            for (int frame = 0; frame < 40; frame++)
            {
                figure.Advance(1 / 60f);
                await TestScene.ToSignal(TestScene.GetTree(), SceneTree.SignalName.ProcessFrame);
                longest = before.Length == 0 || clip == "Idle" && frame < 2 ? longest : MathF.Max(longest, places.Select((place, index) => place.DistanceTo(before[index])).Max());
                before = places;
            }
        }

        longest.ShouldBeLessThan(0.12f);
    }

    // How far the feet that are on the ground slide over it altogether, in meters.
    private async Task<float> Slip(Actor who, float seconds)
    {
        string[] bones = [.. sides.SelectMany(side => new[] { $"{side}Foot", $"{side}Toes" })];
        float[] thick = [.. bones.Select(bone => who.Figure.Skeleton.GetBoneGlobalRest(who.Figure.Skeleton.FindBone(bone)).Origin.Y)];
        Vector3[] before = [];
        double last = arena.World.Clock.Now;
        double end = last + seconds;
        float slid = 0;
        await arena.Until(() =>
        {
            if (arena.World.Clock.Now > last || before.Length == 0)
            {
                last = arena.World.Clock.Now;
                Vector3[] now = [.. bones.Select((bone, index) => who.Figure.Joint(bone).Origin - new Vector3(0, who.GlobalPosition.Y + thick[index], 0))];

                for (int foot = 0; before.Length > 0 && foot < bones.Length; foot += 2)
                {
                    int lower = now[foot].Y < now[foot + 1].Y ? foot : foot + 1;
                    slid += now[lower].Y < 0.03f && before[lower].Y < 0.03f ? ((now[lower] - before[lower]) with { Y = 0 }).Length() : 0;
                }

                before = now;
            }

            return last >= end;
        }, seconds * 20);
        return slid;
    }

    // The usual speed over the ground of a foot that stands on it, in meters in a second.
    private async Task<float> Slide(Actor who, float seconds)
    {
        List<float> speeds = [];
        Dictionary<string, Vector3> before = [];
        double last = arena.World.Clock.Now;
        double end = last + seconds;
        await arena.Until(() =>
        {
            float passed = (float)(arena.World.Clock.Now - last);
            last = arena.World.Clock.Now;

            foreach (string side in sides)
            {
                (Vector3 place, float height) = Sole(who, side);

                if (passed > 0.002f && height - who.GlobalPosition.Y < 0.02f && before.TryGetValue(side, out Vector3 old))
                {
                    speeds.Add(((place - old) with { Y = 0 }).Length() / passed);
                }

                before[side] = place;
            }

            return last >= end;
        }, seconds * 10);
        speeds.Count.ShouldBeGreaterThan(10);
        speeds.Sort();
        return speeds[speeds.Count / 2];
    }

    // Where the lower one of heel and ball of a foot is, and how high its sole.
    private (Vector3 Place, float Height) Sole(Actor who, string side)
    {
        Skeleton3D skeleton = who.Figure.Skeleton;
        return new[] { $"{side}Foot", $"{side}Toes" }
            .Select(bone => (Place: who.Figure.Joint(bone).Origin, Thick: skeleton.GetBoneGlobalRest(skeleton.FindBone(bone)).Origin.Y))
            .Select(part => (part.Place, Height: part.Place.Y - part.Thick))
            .MinBy(part => part.Height);
    }
}
