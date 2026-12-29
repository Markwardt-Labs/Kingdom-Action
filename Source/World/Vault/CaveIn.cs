namespace Markwardt.MaximumMight;

/// <summary>A ceiling that comes down along a way, right behind whoever runs on it, and never quite reaches them.</summary>
/// <param name="world">The world.</param>
/// <param name="way">The middle of the floor of the way, from where it begins to where it ends.</param>
/// <param name="height">How high the ceiling is.</param>
internal sealed partial class CaveIn(World world, IReadOnlyList<Vector3> way, float height) : Node3D, IFixture
{
    private readonly List<(Node3D Rock, float Floor, float Speed, Vector3 Spin)> falling = [];
    private readonly float speed = 7.4f;
    private readonly float apart = 5.5f;
    private float next;

    /// <summary>How far along the way it has come, in meters.</summary>
    public float Front { get; private set; }

    /// <summary>Whether it has reached the end of the way.</summary>
    public bool IsOver => Front >= Length;

    private float Length => Enumerable.Range(1, way.Count - 1).Sum(index => way[index].DistanceTo(way[index - 1]));

    /// <summary>Has the whole way fall in, however near somebody is.</summary>
    public bool IsLoose { get; set; }

    /// <inheritdoc />
    public void Advance(float step)
    {
        // It keeps right behind him, however slow or fast he is.
        float limit = IsLoose ? Length : Reached(world.Hero.GlobalPosition) - apart;
        Front = MathF.Min(MathF.Max(Front, limit - 9), MathF.Max(Front, MathF.Min(Front + (speed * step), limit)));
        next -= step;

        if (next <= 0 && Front > 0.5f && !IsOver)
        {
            next = 0.13f;
            Loosen(Front);
        }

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
            world.Pound(rock.Position, 0.8f);
            world.Effects.Dust(rock.Position + new Vector3(0, 0.8f, 0), 3);
        }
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
