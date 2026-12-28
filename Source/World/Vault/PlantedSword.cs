namespace Markwardt.KingdomAction;

/// <summary>A plain soldier's sword that stands in the ground, or lies where somebody has dropped it.</summary>
internal sealed partial class PlantedSword : Node3D, IFixture
{
    /// <summary>Puts it somewhere.</summary>
    /// <param name="world">The world.</param>
    /// <param name="whose">Whose it was.</param>
    /// <param name="place">Where the point is, turned so that Y runs along the blade toward the hilt.</param>
    /// <param name="isGlinting">Whether it catches the eye.</param>
    public PlantedSword(World world, CastId whose, Transform3D place, bool isGlinting)
    {
        this.world = world;
        Whose = whose;
        Transform = place;
        Figure holder = world.Kit.Figures.Make(CastId.Soldier);
        AddChild(new SwordModel(holder));
        holder.QueueFree();

        if (isGlinting)
        {
            glow = new OmniLight3D { LightColor = new Color(0.75f, 0.82f, 1), OmniRange = 3.2f, LightEnergy = 1.2f, Position = new Vector3(0, 0.6f, 0) };
            AddChild(glow);
        }
    }

    private readonly World world;
    private readonly OmniLight3D? glow;
    private float clock;

    /// <summary>Whose it was.</summary>
    public CastId Whose { get; }

    /// <inheritdoc />
    public void Advance(float step)
    {
        clock += step;

        if (glow is not null)
        {
            glow.LightEnergy = 1.1f + (0.6f * MathF.Sin(clock * 2.4f));

            if ((int)((clock - step) / 1.7f) != (int)(clock / 1.7f))
            {
                world.Effects.Play(Burst.Motes, GlobalPosition + new Vector3(0, 0.4f, 0), Vector3.Up, new Color(0.75f, 0.85f, 1), 0.3f);
            }
        }
    }
}
