namespace Markwardt.KingdomAction;

/// <summary>A stone mouth in the wall that spits a dart now and then, after it has glowed for a moment.</summary>
internal sealed partial class DartMouth : Node3D, IFixture, IPeril
{
    /// <summary>Sets it into the wall.</summary>
    /// <param name="world">The world.</param>
    /// <param name="mark">Where it is. Darts fly along the local -Z.</param>
    /// <param name="shift">The seconds until its first dart.</param>
    public DartMouth(World world, Transform3D mark, float shift)
    {
        this.world = world;
        Transform = mark;
        left = shift;

        if (world.Kit.Scenery.Make(world.Kit.Scenery.PathOf("Dart")) is { } model)
        {
            AddChild(model);
        }

        glow = new OmniLight3D { LightColor = new Color(1, 0.35f, 0.15f), OmniRange = 2.6f, LightEnergy = 0, Position = new Vector3(0, 0, -0.4f) };
        AddChild(glow);
    }

    private readonly World world;
    private readonly OmniLight3D glow;
    private readonly List<(Node3D Bolt, float Gone)> bolts = [];
    private readonly float pause = 2.6f;
    private float left;
    private bool isWarned;

    /// <summary>Whether it spits darts.</summary>
    public bool IsOn { get; set; } = true;

    private Vector3 Way => -GlobalBasis.Z.Normalized();

    /// <inheritdoc />
    public bool Threatens(Vector3 place)
        => MathF.Abs((place - GlobalPosition).Dot(GlobalBasis.X.Normalized())) < 1.1f && (place - GlobalPosition).Length() < 7;

    /// <inheritdoc />
    public void Advance(float step)
    {
        if (IsOn)
        {
            left -= step;
            glow.LightEnergy = left < 0.7f ? 3.5f * (1 - (left / 0.7f)) : 0;

            if (left < 0.7f && !isWarned)
            {
                isWarned = true;
                world.Kit.Sounds.Play(Noise.Lever, GlobalPosition, -5, 1.5f);
            }

            if (left <= 0)
            {
                left = pause;
                isWarned = false;
                Spit();
            }
        }

        for (int index = bolts.Count - 1; index >= 0; index--)
        {
            (Node3D bolt, float gone) = bolts[index];
            Vector3 from = bolt.GlobalPosition;
            Vector3 to = from + (Way * 17 * step);
            gone += 17 * step;
            bool isSpent = gone > 14;

            foreach (Actor actor in world.Friends.Concat(world.Foes).Where(actor => actor.IsAlive && !isSpent))
            {
                Vector3 off = to - actor.Middle;

                if (new Vector2(off.X, off.Z).Length() < actor.Radius + 0.2f && MathF.Abs(off.Y) < actor.Figure.Height * 0.52f)
                {
                    HitResult result = actor.Suffer(new Hit(null, actor is Foe ? 60 : 15, Way, 4));

                    if (result != HitResult.Missed)
                    {
                        world.Report(actor, result);
                        world.Show(result, to, Way, false);
                        isSpent = true;
                    }
                }
            }

            if (!isSpent && gone > 0.8f && world.Ray(from, to) is { } wall)
            {
                world.Effects.Play(Burst.Sparks, wall.Place, wall.Normal, null, 0.5f);
                world.Effects.Play(Burst.Chips, wall.Place, wall.Normal, null, 0.5f);
                world.Kit.Sounds.Play(Noise.HitStone, wall.Place, -6, 1.2f);
                isSpent = true;
            }

            bolt.GlobalPosition = to;
            bolts[index] = (bolt, gone);

            if (isSpent)
            {
                bolt.QueueFree();
                bolts.RemoveAt(index);
            }
        }
    }

    private void Spit()
    {
        if (world.Kit.Scenery.Make(world.Kit.Scenery.PathOf("DartBolt")) is not { } bolt || GlobalPosition.DistanceTo(world.Hero.GlobalPosition) > 40)
        {
            return;
        }

        world.AddChild(bolt);
        bolt.GlobalTransform = GlobalTransform;
        bolts.Add((bolt, 0));
        world.Kit.Sounds.Play(Noise.Dart, GlobalPosition);
    }
}
