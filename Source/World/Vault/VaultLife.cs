namespace Markwardt.MaximumMight;

/// <summary>What burns, drips, crumbles and shines in the temple all the time.</summary>
internal sealed partial class VaultLife : Node3D, IFixture
{
    /// <summary>Brings the temple to life.</summary>
    /// <param name="world">The world it stands in.</param>
    public VaultLife(World world)
    {
        this.world = world;
        Name = "Life";

        foreach (VaultMark mark in world.Shell.Marks)
        {
            switch (mark.Kind)
            {
                case "Torch" or "Brazier":
                    Fire fire = world.Fires.Light(mark.Kind == "Torch" ? FireKind.Torch : giants.Contains(mark.Name) ? FireKind.Colossus : FireKind.Brazier);
                    fire.Position = mark.Place.Origin;
                    world.Add(fire, mark.Area);
                    fires.Add((fire, mark));
                    break;

                case "Fall":
                    falls.Add((mark.Place.Origin, mark.Area, 1 + (Random.Shared.NextSingle() * 6)));
                    break;

                case "Drip":
                    drips.Add((mark.Place.Origin, mark.Area, Random.Shared.NextSingle() * 3));
                    break;

                case "Shaft":
                    world.Add(Beam(mark.Place.Origin), mark.Area);
                    break;

                case "Dawn":
                    SpotLight3D dawn = world.Add(Dawn(mark.Place.Origin), mark.Area);
                    dawn.LookAt(new Vector3(0, 21, -36));
                    break;
            }
        }
    }

    private readonly World world;
    private readonly HashSet<string> giants = ["Brazier_41", "Brazier_42", "Brazier_43", "Brazier_44"];
    private readonly List<(Fire Fire, VaultMark Mark)> fires = [];
    private readonly List<(Vector3 Place, VaultArea Area, float In)> falls = [];
    private readonly List<(Vector3 Place, VaultArea Area, float In)> drips = [];
    private float quakeIn = 9;
    private float shadeIn;

    /// <summary>Whether the temple shakes and comes down.</summary>
    public bool IsQuaking { get; set; }

    /// <summary>The fires in a part of the temple.</summary>
    /// <param name="area">Which part.</param>
    /// <returns>The fires and where they are.</returns>
    public IEnumerable<Fire> FiresOf(VaultArea area)
        => fires.Where(each => each.Mark.Area == area).Select(each => each.Fire);

    /// <summary>Lets the whole temple shake once.</summary>
    /// <param name="strength">How hard.</param>
    public void Quake(float strength)
    {
        world.Camera.Shake(strength);
        world.Kit.Sounds.Play(Noise.Quake, (strength - 1) * 8);

        for (int index = 0; index < falls.Count; index++)
        {
            falls[index] = falls[index] with { In = MathF.Min(falls[index].In, 0.1f + (world.Dice.NextSingle() * 0.8f)) };
        }
    }

    /// <inheritdoc />
    public void Advance(float step)
    {
        Vector3 hero = world.Hero.GlobalPosition;
        Vector3 eye = world.Camera.GlobalPosition;
        VaultArea here = world.Shell.AreaOf(hero);
        shadeIn -= step;

        if (shadeIn <= 0)
        {
            shadeIn = 0.3f;
            Shade();
        }

        if (IsQuaking)
        {
            quakeIn -= step;

            if (quakeIn <= 0)
            {
                quakeIn = 9 + (world.Dice.NextSingle() * 10);
                Quake(0.75f + (world.Dice.NextSingle() * 0.35f));
            }
        }

        for (int index = 0; index < falls.Count; index++)
        {
            (Vector3 place, VaultArea area, float left) = falls[index];
            left -= step;

            if (left <= 0)
            {
                left = 5 + (world.Dice.NextSingle() * 9);

                if (area == here && place.DistanceTo(hero) < 45 && new Vector2(place.X - eye.X, place.Z - eye.Z).Length() > 2.6f)
                {
                    world.Add(new Debris(world, place));
                }
            }

            falls[index] = (place, area, left);
        }

        for (int index = 0; index < drips.Count; index++)
        {
            (Vector3 place, VaultArea area, float left) = drips[index];
            left -= step;

            if (left <= 0)
            {
                left = 1.4f + (world.Dice.NextSingle() * 3.5f);

                if (area == here && world.Ray(place, place + (Vector3.Down * 60)) is { } floor && floor.Place.DistanceTo(hero) < 26)
                {
                    world.Kit.Sounds.Play(Noise.Drip, floor.Place, -4);
                    world.Effects.Play(Burst.Drops, floor.Place, Vector3.Up, null, 0.25f);
                }
            }

            drips[index] = (place, area, left);
        }
    }

    // Every shadow draws the walls around its fire again, so only the nearest fires throw any.
    private void Shade()
    {
        foreach ((Fire fire, VaultMark mark) in fires)
        {
            fire.Visible = world.Shell.Has(mark);
        }

        Vector3 eye = world.Camera.GlobalPosition;
        int most = world.Kit.Graphics.Shadows switch { Detail.Low => 1, Detail.Medium => 3, _ => 5 };
        HashSet<Fire> near = [.. fires.Select(each => each.Fire).Where(fire => fire.IsVisibleInTree()).Select(fire => (Fire: fire, Far: fire.GlobalPosition.DistanceTo(eye) - (fire.HasShadow ? 1.5f : 0))).Where(each => each.Far < 26).OrderBy(each => each.Far).Take(most).Select(each => each.Fire)];

        foreach ((Fire fire, _) in fires)
        {
            fire.HasShadow = near.Contains(fire);
        }
    }

    // The first light, through a hole in the vault.
    private SpotLight3D Beam(Vector3 place)
    {
        SpotLight3D beam = new()
        {
            LightColor = new Color(1, 0.78f, 0.55f),
            LightEnergy = 14,
            SpotRange = 17,
            SpotAngle = 15,
            SpotAttenuation = 0.5f,
            LightVolumetricFogEnergy = 7,
            ShadowEnabled = true
        };
        beam.Position = place;
        beam.RotationDegrees = new Vector3(-84, 20, 0);
        return beam;
    }

    // The morning that shines in through the opening, all the way down the last stretch.
    private SpotLight3D Dawn(Vector3 place)
        => new()
        {
            Position = place + new Vector3(0, 2, 7),
            LightColor = new Color(1, 0.74f, 0.62f),
            LightEnergy = 11,
            SpotRange = 62,
            SpotAngle = 24,
            SpotAttenuation = 0.35f,
            SpotAngleAttenuation = 0.6f,
            LightVolumetricFogEnergy = 1.4f,
            ShadowEnabled = true
        };
}
