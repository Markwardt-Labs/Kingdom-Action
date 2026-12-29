namespace Markwardt.MaximumMight;

/// <summary>Dust and a few stones that come down from a ceiling.</summary>
internal sealed partial class Debris : Node3D, IFixture
{
    /// <summary>Lets it fall.</summary>
    /// <param name="world">The world.</param>
    /// <param name="place">Where it comes loose.</param>
    public Debris(World world, Vector3 place)
    {
        this.world = world;
        Position = place;
        int count = world.Dice.Next(2, 5);

        for (int index = 0; index < count; index++)
        {
            float size = 0.1f + (world.Dice.NextSingle() * 0.22f);
            Vector3 aside = new((world.Dice.NextSingle() - 0.5f) * 1.6f, world.Dice.NextSingle() * -0.5f, (world.Dice.NextSingle() - 0.5f) * 1.6f);
            MeshInstance3D stone = new() { Mesh = world.Stones[world.Dice.Next(world.Stones.Count)], Position = aside, Scale = Vector3.One * size, Rotation = new Vector3(world.Dice.NextSingle(), world.Dice.NextSingle(), world.Dice.NextSingle()) * 6 };
            AddChild(stone);
            floor = world.Ray(place + aside + (Vector3.Down * 0.4f), place + aside + (Vector3.Down * 50)) is { } ground ? ground.Place.Y : place.Y - 40;
            stones.Add((stone, -world.Dice.NextSingle(), floor, 0, size));
        }

        world.Effects.Play(Burst.Dust, place, Vector3.Down, null, 1.3f);
    }

    private readonly World world;
    private readonly List<(MeshInstance3D Stone, float Speed, float Floor, int Bounces, float Size)> stones = [];
    private readonly float floor;
    private float age;

    /// <inheritdoc />
    public void Advance(float step)
    {
        age += step;

        for (int index = 0; index < stones.Count; index++)
        {
            (MeshInstance3D stone, float speed, float ground, int bounces, float size) = stones[index];

            if (bounces > 2)
            {
                continue;
            }

            speed -= 18 * step;
            stone.Position += new Vector3(0, speed * step, 0);
            stone.Rotation += new Vector3(3, 1.7f, 2.2f) * step * (3 - bounces);

            if (stone.GlobalPosition.Y < ground + 0.08f)
            {
                stone.GlobalPosition = stone.GlobalPosition with { Y = ground + 0.08f };

                if (bounces == 0)
                {
                    world.Effects.Play(Burst.Chips, stone.GlobalPosition, Vector3.Up, null, 0.8f);
                    world.Effects.Dust(stone.GlobalPosition, 0.8f);
                    world.Kit.Sounds.Play(Noise.RockFall, stone.GlobalPosition, -5);
                }

                speed *= -0.28f;
                bounces++;
            }

            stones[index] = (stone, speed, ground, bounces, size);
        }

        if (age > 6)
        {
            float left = 1 - ((age - 6) / 0.8f);
            stones.ForEach(each => each.Stone.Scale = Vector3.One * each.Size * MathF.Max(left, 0.01f));
        }

        if (age > 6.8f)
        {
            world.Remove(this);
        }
    }
}
