namespace Markwardt.MaximumMight;

/// <summary>A thing that has gone to pieces: each of them flies its own way, falls, and stays where it comes to rest or vanishes in the depth.</summary>
internal sealed partial class Shards : Node3D, IFixture
{
    /// <summary>Lets it go to pieces.</summary>
    /// <param name="world">The world.</param>
    /// <param name="model">The pieces, each a child whose origin is its middle, still in their places.</param>
    /// <param name="throws">Tells for the middle of a piece how it is thrown and after how many seconds.</param>
    /// <param name="floor">How high the ground lies they come to rest on, or null when there is none below them.</param>
    public Shards(World world, Node3D model, Func<Vector3, (Vector3 Speed, float Delay)> throws, float? floor)
    {
        this.world = world;
        this.floor = floor;
        this.throws = throws;
        AddChild(model);
        model.FindChildren("*", nameof(StaticBody3D), true, false).ToList().ForEach(body => body.Free());

        pieces = [.. model.GetChildren().OfType<Node3D>()];
    }

    private readonly World world;
    private readonly float? floor;
    private readonly Func<Vector3, (Vector3 Speed, float Delay)> throws;
    private readonly List<Node3D> pieces;
    private readonly List<(Node3D Piece, Vector3 Speed, Vector3 Spin, float Delay, int Bounces)> flying = [];
    private int landed;

    /// <summary>Whether every piece has come to rest.</summary>
    public bool IsAtRest => pieces.Count == 0 && flying.Count == 0;

    /// <summary>Lays every piece where it comes to rest, without anybody having seen it fly.</summary>
    public void Settle()
    {
        for (int step = 0; step < 600 && !IsAtRest; step++)
        {
            Go(0.02f, true);
        }
    }

    /// <inheritdoc />
    public void Advance(float step)
        => Go(step, false);

    private void Go(float step, bool isHidden)
    {
        foreach (Node3D piece in pieces)
        {
            (Vector3 speed, float delay) = throws(piece.GlobalPosition);
            flying.Add((piece, speed, new Vector3(Chance(), Chance(), Chance()) * 5, delay, 0));
        }

        pieces.Clear();

        for (int index = flying.Count - 1; index >= 0; index--)
        {
            (Node3D piece, Vector3 speed, Vector3 spin, float delay, int bounces) = flying[index];

            if (delay > 0)
            {
                flying[index] = (piece, speed, spin, delay - step, bounces);
                continue;
            }

            speed += Vector3.Down * 17 * step;
            piece.GlobalPosition += speed * step;
            piece.Rotation += spin * step;

            if (floor is { } ground && piece.GlobalPosition.Y < ground + 0.1f)
            {
                piece.GlobalPosition = piece.GlobalPosition with { Y = ground + 0.1f };
                speed = new Vector3(speed.X * 0.45f, -speed.Y * 0.22f, speed.Z * 0.45f);
                spin *= 0.35f;
                bounces++;

                if (bounces == 1 && landed++ < 5 && !isHidden)
                {
                    world.Effects.Dust(piece.GlobalPosition, 0.8f);
                }
            }

            if (bounces > 3)
            {
                flying.RemoveAt(index);
                continue;
            }

            if (floor is null && piece.GlobalPosition.Y < -60)
            {
                piece.QueueFree();
                flying.RemoveAt(index);
                continue;
            }

            flying[index] = (piece, speed, spin, 0, bounces);
        }
    }

    private float Chance()
        => (world.Dice.NextSingle() - 0.5f) * 2;
}
