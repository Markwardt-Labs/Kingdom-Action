namespace Markwardt.KingdomAction;

/// <summary>A sound without an end that is heard for a while and then dies away.</summary>
internal sealed partial class Din : Node3D, IFixture
{
    /// <summary>Lets it be heard.</summary>
    /// <param name="world">The world.</param>
    /// <param name="noise">The sound.</param>
    /// <param name="place">Where it is.</param>
    /// <param name="volume">How much louder or softer than usual, in decibels.</param>
    public Din(World world, Noise noise, Vector3 place, float volume)
    {
        this.world = world;
        Position = place;
        player = world.Kit.Sounds.Loop(noise, 75);
        loud = player.VolumeDb + volume;
        player.VolumeDb = -60;
        AddChild(player);
    }

    private readonly World world;
    private readonly AudioStreamPlayer3D player;
    private readonly float loud;
    private float age;

    /// <inheritdoc />
    public void Advance(float step)
    {
        age += step;
        float share = Math.Clamp(MathF.Min(age * 1.6f, (6.5f - age) * 0.4f), 0.001f, 1);
        player.VolumeDb = loud + Mathf.LinearToDb(share);

        if (age > 6.5f)
        {
            world.Remove(this);
        }
    }
}
