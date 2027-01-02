namespace Markwardt.MaximumMight;

/// <summary>The keg of powder that Old Wat carries for locked doors, and what is left of a bridge once he has lit it.</summary>
internal sealed partial class PowderKeg : Node3D, IFixture
{
    /// <summary>Sets it down.</summary>
    /// <param name="world">The world.</param>
    /// <param name="place">Where.</param>
    public PowderKeg(World world, Vector3 place)
    {
        this.world = world;
        Position = place;

        if (world.Kit.Scenery.Make(world.Kit.Scenery.PathOf("PowderKeg")) is { } model)
        {
            AddChild(model);
        }

        lamp = new OmniLight3D { Position = new Vector3(0, 0.6f, 0), LightColor = new Color(1, 0.6f, 0.25f), OmniRange = 4, LightEnergy = 0 };
        AddChild(lamp);
    }

    private readonly World world;
    private readonly OmniLight3D lamp;
    private float hissIn;
    private bool isLit;

    /// <summary>Lights its fuse.</summary>
    public void Light()
        => isLit = true;

    /// <summary>Lets it go off, and the bridge with it: the pieces fall into the depth together with whoever stands on them.</summary>
    public void Burst()
    {
        Vector3 heart = GlobalPosition + new Vector3(0, 0.4f, 0);
        world.Shell.Enter(VaultArea.Causeway, VaultState.After);
        world.Add(new Blast(world, heart));

        for (int index = 0; index < 8; index++)
        {
            float turn = index * MathF.Tau / 8;
            Vector3 aside = new(MathF.Sin(turn) * 2.4f, 0.4f + (index % 3), MathF.Cos(turn) * 4);
            world.Effects.Play(MaximumMight.Burst.Chips, heart + aside, Vector3.Up, null, 4);
        }

        world.Kit.Sounds.Play(Noise.DoorBreak, heart, 8, 0.55f);
        world.Kit.Sounds.Play(Noise.Quake, 6);
        world.Kit.Sounds.Play(Noise.RockFall, heart, 6, 0.8f);
        world.Camera.Shake(1.6f);

        if (world.Kit.Scenery.Make(world.Kit.Scenery.PathOf("BridgeSpan")) is { } span)
        {
            world.Add(new Shards(world, span, Throw, null), VaultArea.Causeway);
        }

        foreach (Foe foe in world.Foes.Where(foe => foe.IsAlive && MathF.Abs(foe.GlobalPosition.Z - GlobalPosition.Z) < 16).ToArray())
        {
            Vector3 way = foe.GlobalPosition - GlobalPosition;
            float near = Math.Clamp(1.3f - (way.Length() / 16), 0.15f, 1);

            // No two are thrown alike: away from the powder, but each a little to its own side, as high and as far as it happens, and head over heels.
            Vector3 off = (way with { Y = 0 }).Normalized().Rotated(Vector3.Up, Chance() * 0.9f);
            Vector3 over = Vector3.Up.Cross(off) + new Vector3(Chance(), Chance(), Chance());
            foe.Fly(new Flight(foe.GlobalPosition + (off * (11 + (Chance() * 6)) * near) + new Vector3(0, -34, 0), 2.1f + (Chance() * 0.3f)) { Height = (5.5f + (Chance() * 4)) * near, IsLoop = true, Clip = "Swept", Speed = 1 + (Chance() * 0.3f), Tumble = over.Normalized() * (7 + (Chance() * 5)) * near });
        }

        world.Remove(this);

        (Vector3 Speed, float Delay) Throw(Vector3 piece)
        {
            // Nearest to the powder it is thrown high, farther away the bridge breaks a little later and just falls.
            Vector3 way = piece - heart;
            float near = Math.Clamp(1.25f - (way.Length() / 9), 0, 1);
            Vector3 speed = (way.Normalized() * near * 9) + new Vector3(world.Dice.NextSingle() - 0.5f, near * 7, world.Dice.NextSingle() - 0.5f);
            return (speed, MathF.Max(0, (way.Length() - 5) * 0.055f));
        }

        float Chance()
            => (world.Dice.NextSingle() * 2) - 1;
    }

    /// <inheritdoc />
    public void Advance(float step)
    {
        if (!isLit)
        {
            return;
        }

        hissIn -= step;
        lamp.LightEnergy = 3 + world.Dice.NextSingle();

        if (hissIn <= 0)
        {
            hissIn = 0.09f;
            world.Effects.Play(MaximumMight.Burst.Sparks, GlobalPosition + new Vector3(0, 0.5f, 0), Vector3.Up, null, 0.45f);
        }
    }
}
