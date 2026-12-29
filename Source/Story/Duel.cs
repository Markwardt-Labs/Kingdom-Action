namespace Markwardt.MaximumMight;

/// <summary>A knight and a foe who fight each other for as long as the story lets them. Blows are only shown: neither of the two can be harmed by them.</summary>
internal sealed partial class Duel : Node3D, IFixture
{
    /// <summary>Sets the two against each other.</summary>
    /// <param name="world">The world.</param>
    /// <param name="knight">The knight, who holds the east side.</param>
    /// <param name="foe">The foe, who holds the west side.</param>
    /// <param name="middle">What they fight around.</param>
    public Duel(World world, Comrade knight, Foe foe, Vector3 middle)
    {
        this.world = world;
        this.knight = knight;
        this.foe = foe;
        this.middle = middle;
    }

    private readonly World world;
    private readonly Comrade knight;
    private readonly Foe foe;
    private readonly Vector3 middle;
    private readonly float apart = 2.5f;

    // Who strikes, with what, when it lands and how long the whole of it takes.
    private readonly List<(bool IsFoe, string Clip, float Impact, float Length)> exchanges =
    [
        (true, "Attack1", 0.9f, 1.9f),
        (false, "Swing", 0.41f, 1.05f),
        (false, "Swing", 0.41f, 1.3f),
        (true, "Attack2", 0.8f, 1.8f),
        (false, "Swing", 0.41f, 1.4f)
    ];

    private float age;
    private float time;
    private int turn;
    private bool hasBegun;
    private bool hasWarded;
    private bool hasLanded;

    /// <summary>How many blows have been traded.</summary>
    public int Blows { get; private set; }

    /// <inheritdoc />
    public void Advance(float step)
    {
        if (!IsInstanceValid(knight) || !IsInstanceValid(foe))
        {
            return;
        }

        age += step;
        time += step;

        // A scene that ends gives back to everybody what they had, so it is taken again here.
        knight.IsActing = true;
        knight.Stance = foe.Stance = "Ready";

        // They circle each other a little.
        float angle = MathF.Sin(age * 0.4f) * 0.3f;
        Vector3 side = new Vector3(MathF.Cos(angle), 0, MathF.Sin(angle)) * apart * 0.5f;
        knight.Gaze = foe.GlobalPosition;
        foe.Gaze = knight.GlobalPosition;
        (bool isFoe, string clip, float impact, float length) = exchanges[turn % exchanges.Count];
        Actor striker = isFoe ? foe : knight;
        Actor other = isFoe ? knight : foe;

        if (!hasBegun)
        {
            hasBegun = true;
            striker.Figure.Motion.Perform(clip, 0.15f);
            striker.Thrust = striker.WayTo(other.GlobalPosition).Normalized() * 2.5f;
            world.Kit.Sounds.Play(isFoe ? Noise.FoeAttack : Noise.ManEffort, striker.GlobalPosition, -4, striker.Member.Pitch);
        }

        if (!hasWarded && time >= impact - 0.28f)
        {
            hasWarded = true;
            other.Figure.Motion.Perform(isFoe ? "Block" : "Guard", 0.14f, 1, 0, 0.7f);
        }

        if (!hasLanded && time >= impact)
        {
            hasLanded = true;
            Land(striker, other, isFoe);
        }

        // Whoever was driven off comes back.
        if (time < impact - 0.3f || time > impact + 0.35f)
        {
            Hold(knight, middle + side);
            Hold(foe, middle - side);
        }

        if (time >= length)
        {
            turn++;
            time = 0;
            hasBegun = hasWarded = hasLanded = false;
        }
    }

    private void Land(Actor striker, Actor other, bool isFoe)
    {
        Vector3 way = striker.WayTo(other.GlobalPosition).Normalized();
        world.Show(HitResult.Blocked, striker.GlobalPosition.Lerp(other.GlobalPosition, 0.55f) + new Vector3(0, 1.4f, 0), way, isFoe);
        other.Figure.Motion.Perform(isFoe ? "BlockHit" : "GuardHit", 0.05f, 1, 0, 0.35f);
        other.Thrust = way * (isFoe ? 4 : 2);
        Blows++;

        if (isFoe && world.Hero.GlobalPosition.DistanceTo(other.GlobalPosition) < 14)
        {
            world.Camera.Shake(0.2f);
        }
    }

    private void Hold(Actor who, Vector3 place)
    {
        Vector3 way = who.WayTo(place);

        if (way.Length() > 0.15f)
        {
            who.Thrust = way.Normalized() * MathF.Min(way.Length() * 3, 2);
        }
    }
}
