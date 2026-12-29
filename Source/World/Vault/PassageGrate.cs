namespace Markwardt.MaximumMight;

/// <summary>A grate before one of the passages around the chamber of the Heartquake. It holds, whatever beats against it.</summary>
internal sealed partial class PassageGrate : Node3D, IFixture
{
    /// <summary>Sets it in place.</summary>
    /// <param name="world">The world.</param>
    /// <param name="mark">Where it stands. The local +Z looks into the chamber.</param>
    public PassageGrate(World world, Transform3D mark)
    {
        this.world = world;
        Transform = mark;
        bars = world.Kit.Scenery.Make(world.Kit.Scenery.PathOf("Grate"));

        if (bars is not null)
        {
            AddChild(bars);
        }
    }

    private readonly World world;
    private readonly Node3D? bars;
    private float shake;

    /// <summary>Lets somebody beat against it from behind.</summary>
    public void Rattle()
    {
        shake = 0.3f;
        world.Kit.Sounds.Play(Noise.Grate, GlobalPosition, -5, 1.2f);
        world.Effects.Dust(GlobalPosition + new Vector3(0, 4, 0), 1);
    }

    /// <inheritdoc />
    public void Advance(float step)
    {
        if (bars is not null && shake > 0)
        {
            shake = MathF.Max(0, shake - step);
            bars.Position = new Vector3(0, 0, MathF.Sin(shake * 90) * shake * 0.12f);
        }
    }
}
