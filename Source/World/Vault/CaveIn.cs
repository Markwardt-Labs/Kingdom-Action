namespace Markwardt.MaximumMight;

/// <summary>A ceiling that comes down along a way, right behind whoever runs on it, and never quite reaches them.</summary>
/// <param name="world">The world.</param>
/// <param name="way">The middle of the floor of the way, from where it begins to where it ends.</param>
/// <param name="height">How high the ceiling is.</param>
internal sealed partial class CaveIn(World world, IReadOnlyList<Vector3> way, float height) : Node3D, IFixture
{
    private readonly List<(Node3D Rock, float Floor, float Speed, Vector3 Spin)> falling = [];
    private readonly Queue<Node3D> landed = new();
    private readonly int most = 60;
    private readonly float speed = 7.4f;
    private readonly float room = 6.5f;
    private readonly float creep = 1.5f;
    private readonly float apart = 9;
    private float next;
    private float loosened;
    private Fence? pile;

    /// <summary>How far along the way it has come, in meters.</summary>
    public float Front { get; private set; }

    /// <summary>Whether it has reached the end of the way.</summary>
    public bool IsOver => Front >= Length;

    private float Length => Enumerable.Range(1, way.Count - 1).Sum(index => way[index].DistanceTo(way[index - 1]));

    /// <summary>Has the rest of the way fall in bit by bit, however near somebody is.</summary>
    public bool IsLoose { get; set; }

    /// <inheritdoc />
    public void Advance(float step)
    {
        // It keeps right behind him, however slow or fast he is.
        float limit = IsLoose ? Length : Reached(world.Hero.GlobalPosition) - apart;
        Front = MathF.Max(MathF.Max(Front, limit - 9), MathF.Min(Front + ((IsLoose ? creep : speed) * step), limit));
        next -= step;

        if (next <= 0 && Front > 0.5f && !IsOver)
        {
            // Where he stops, the rest of the ceiling only crumbles.
            next = Front > loosened ? 0.13f : 1.4f;
            loosened = Front;
            Loosen(Front);
        }

        Block();

        for (int index = falling.Count - 1; index >= 0; index--)
        {
            (Node3D rock, float floor, float fall, Vector3 spin) = falling[index];
            fall += 22 * step;
            rock.Position += Vector3.Down * fall * step;
            rock.Rotation += spin * step;

            if (rock.Position.Y > floor)
            {
                falling[index] = (rock, floor, fall, spin);
                continue;
            }

            rock.Position = rock.Position with { Y = floor };
            falling.RemoveAt(index);
            landed.Enqueue(rock);
            world.Pound(rock.Position, 0.8f);
            world.Effects.Dust(rock.Position + new Vector3(0, 0.8f, 0), 3);
        }

        while (landed.Count > most)
        {
            landed.Dequeue().QueueFree();
        }
    }

    // Nobody runs back into what has come down, nor so close to it that it would lie between him and the camera.
    private void Block()
    {
        if (Front <= 0.5f)
        {
            return;
        }

        if (pile is null)
        {
            pile = new Fence(Vector3.Zero, new Vector3(9, 12, 1));
            AddChild(pile);
        }

        Vector3 along = Place(Front) - Place(Front - 0.5f);
        pile.Position = Place(Front + room) + new Vector3(0, 5, 0);
        pile.Rotation = new Vector3(0, MathF.Atan2(along.X, along.Z), 0);
    }

    private void Loosen(float at)
    {
        Vector3 place = Place(at) + new Vector3((world.Dice.NextSingle() - 0.5f) * 3.4f, 0, 0);

        if (world.Kit.Scenery.Make(world.Kit.Scenery.PathOf($"Boulder_{world.Dice.Next(1, 5)}")) is not { } rock)
        {
            return;
        }

        rock.FindChildren("*", nameof(StaticBody3D), true, false).ToList().ForEach(body => body.Free());
        AddChild(rock);
        rock.Position = place + new Vector3(0, height, 0);
        rock.Rotation = new Vector3(world.Dice.NextSingle(), world.Dice.NextSingle(), world.Dice.NextSingle()) * 6;
        falling.Add((rock, place.Y + 0.4f + (world.Dice.NextSingle() * 1.3f), 1, new Vector3(world.Dice.NextSingle() - 0.5f, 0, world.Dice.NextSingle() - 0.5f) * 5));
        world.Effects.Dust(place + new Vector3(0, height * 0.7f, 0), 2.4f);
    }

    private Vector3 Place(float at)
    {
        for (int index = 1; index < way.Count; index++)
        {
            float length = way[index].DistanceTo(way[index - 1]);

            if (at <= length)
            {
                return way[index - 1].Lerp(way[index], at / length);
            }

            at -= length;
        }

        return way[^1];
    }

    // How far along the way the nearest place to somebody is.
    private float Reached(Vector3 place)
    {
        float before = 0;
        float best = 0;
        float least = float.MaxValue;

        for (int index = 1; index < way.Count; index++)
        {
            Vector3 line = way[index] - way[index - 1];
            float share = Math.Clamp((place - way[index - 1]).Dot(line) / line.LengthSquared(), 0, 1);
            float far = place.DistanceTo(way[index - 1] + (line * share));

            if (far < least)
            {
                (least, best) = (far, before + (share * line.Length()));
            }

            before += line.Length();
        }

        return best;
    }
}
