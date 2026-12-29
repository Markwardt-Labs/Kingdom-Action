namespace Markwardt.MaximumMight;

/// <summary>What is seen behind the main menu: the champion before the temple, and the burning kingdom under a storm.</summary>
internal sealed partial class TitleScene : Node3D
{
    /// <summary>Builds the scene.</summary>
    /// <param name="kit">Everything the screens share.</param>
    /// <param name="look">What the hero looks like.</param>
    public TitleScene(GameKit kit, HeroLook look)
    {
        sounds = kit.Sounds;
        VaultShell shell = new(kit.Scenery, kit.Graphics, [VaultArea.Outside]);
        AddChild(shell);
        shell.Enter(VaultState.Before);

        if (kit.Scenery.Make(VistaPath) is { } vista)
        {
            AddChild(vista);
        }

        Fires fires = new(sounds);

        foreach (VaultMark mark in shell.Marks.Where(mark => mark.Kind is "Torch" or "Brazier"))
        {
            Fire fire = fires.Light(mark.Kind == "Torch" ? FireKind.Torch : FireKind.Brazier);
            fire.Position = mark.Place.Origin;
            AddChild(fire);
        }

        air = new Atmosphere(kit.Graphics, sounds, new AirBook().Storm);
        AddChild(air);
        champion = kit.Figures.Make(CastId.Champion, look);
        champion.Position = new Vector3(-1.05f, 0, 20.4f);
        champion.RotationDegrees = new Vector3(0, 180 - 20, 0);
        AddChild(champion);
        champion.Motion.Repeat(champion.Motion.Knows("Vigil") ? "Vigil" : "Ready", 0);
        champion.Face.Mood = Mood.Calm;
        AddChild(Lamp(new Vector3(1.6f, 2.9f, 16.6f), new Color(1, 0.74f, 0.5f), 4.2f));
        AddChild(Lamp(new Vector3(-4.2f, 3.2f, 23.2f), new Color(0.72f, 0.45f, 1), 7));
        AddChild(Lamp(new Vector3(1.6f, 3, 23.4f), new Color(0.5f, 0.66f, 1), 5));
        lens = new Camera3D { Fov = 40, Near = 0.1f, Far = 3000 };
        AddChild(lens);
        lens.MakeCurrent();
        embers = Embers(fires);
        AddChild(embers);
    }

    private readonly ISounds sounds;
    private readonly Atmosphere air;
    private readonly Figure champion;
    private readonly Camera3D lens;
    private readonly GpuParticles3D embers;
    private float clock;
    private float thunderIn = 3.5f;
    private float strikeIn = 3;

    /// <summary>The model of the kingdom in the distance.</summary>
    public static string VistaPath => "res://Assets/Vault/Vista.glb";

    /// <inheritdoc />
    public override void _Process(double delta)
    {
        float step = MathF.Min((float)delta, 0.1f);
        clock += step;
        champion.Advance(step);
        float sway = MathF.Sin(clock * 0.13f);
        lens.Position = new Vector3(0.45f + (sway * 0.32f), 1.02f + (MathF.Sin(clock * 0.21f) * 0.05f), 16.05f + (MathF.Cos(clock * 0.11f) * 0.12f));
        lens.LookAt(new Vector3(0.1f + (sway * 0.1f), 1.55f, 20.4f));
        strikeIn -= step;
        thunderIn -= step;

        if (strikeIn <= 0)
        {
            strikeIn = 7 + (Random.Shared.NextSingle() * 9);
            thunderIn = 0.7f + (Random.Shared.NextSingle() * 1.4f);
            air.Lightning();
        }

        if (thunderIn <= 0)
        {
            thunderIn = 1000;
            sounds.Play(Noise.Thunder, -9);
        }
    }

    private SpotLight3D Lamp(Vector3 place, Color color, float energy)
    {
        SpotLight3D lamp = new() { LightColor = color, LightEnergy = energy, SpotRange = 9, SpotAngle = 30, SpotAngleAttenuation = 0.7f, LightVolumetricFogEnergy = 0.2f, ShadowEnabled = true };
        lamp.LookAtFromPosition(place, champion.Position + new Vector3(0, 1.3f, 0), Vector3.Up);
        return lamp;
    }

    // What the wind carries over from the fires in the valley.
    private GpuParticles3D Embers(Fires fires)
        => new()
        {
            Amount = 90,
            Lifetime = 9,
            Preprocess = 9,
            Position = new Vector3(0, 1.5f, 21),
            VisibilityAabb = new Aabb(new Vector3(-14, -6, -14), new Vector3(28, 16, 28)),
            DrawPass1 = fires.Dot(0.045f, 5),
            ProcessMaterial = new ParticleProcessMaterial
            {
                EmissionShape = ParticleProcessMaterial.EmissionShapeEnum.Box,
                EmissionBoxExtents = new Vector3(10, 3.5f, 6),
                Direction = new Vector3(-1, 0.35f, -0.3f),
                Spread = 18,
                InitialVelocityMin = 0.5f,
                InitialVelocityMax = 1.7f,
                Gravity = new Vector3(0, 0.05f, 0),
                TurbulenceEnabled = true,
                TurbulenceNoiseStrength = 1.6f,
                TurbulenceNoiseScale = 2.4f,
                ScaleMin = 0.4f,
                ScaleMax = 1.3f,
                Color = new Color(1, 0.42f, 0.12f)
            }
        };
}
