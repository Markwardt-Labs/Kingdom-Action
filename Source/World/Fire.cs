namespace Markwardt.MaximumMight;

/// <summary>A fire that flickers, with its light and its sound.</summary>
internal sealed partial class Fire : Node3D
{
    /// <summary>Lights it.</summary>
    /// <param name="fires">All fires, which tell how fast time passes for them.</param>
    /// <param name="kind">What burns.</param>
    /// <param name="sheet">What the flames are drawn on.</param>
    /// <param name="material">What draws the flames.</param>
    /// <param name="sparks">The sparks above it.</param>
    /// <param name="sounds">Where the sounds go.</param>
    public Fire(Fires fires, FireKind kind, Mesh sheet, ShaderMaterial material, GpuParticles3D sparks, ISounds sounds)
    {
        (float wide, float tall, float energy, float range, Noise? noise, float heard) = kind switch
        {
            FireKind.Torch => (0.62f, 0.95f, 4f, 13f, (Noise?)Noise.TorchLoop, 11f),
            FireKind.Brazier => (1.35f, 1.7f, 7, 18, Noise.BrazierLoop, 18f),
            FireKind.Colossus => (3.4f, 4.2f, 14, 34, Noise.BrazierLoop, 30f),
            FireKind.Candle => (0.13f, 0.24f, 0, 1, null, 0f),
            _ => (1.5f, 1.75f, 6, 18, Noise.CampfireLoop, 16f)
        };
        this.fires = fires;
        this.energy = energy;
        seed = Random.Shared.NextSingle() * 10;

        for (int index = 0; index < (kind is FireKind.Torch or FireKind.Candle ? 1 : 3); index++)
        {
            MeshInstance3D flame = new()
            {
                Mesh = sheet,
                MaterialOverride = material,
                CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
                Position = index == 0 ? Vector3.Zero : new Vector3(index == 1 ? wide * 0.24f : wide * -0.26f, 0, index == 1 ? 0.1f : -0.12f),
                Scale = new Vector3(wide, tall, wide) * (index == 0 ? 1 : 0.66f),
                ExtraCullMargin = 2
            };
            flame.SetInstanceShaderParameter("seed", seed + (index * 3.7f));
            AddChild(flame);
            flames.Add(flame);
        }

        this.sparks = sparks;
        sparks.Visible = kind != FireKind.Candle;
        AddChild(sparks);
        Lamp = new OmniLight3D
        {
            LightColor = new Color(1, 0.55f, 0.22f),
            LightEnergy = energy,
            OmniRange = range,
            OmniAttenuation = 1.25f,
            LightSize = 0.12f,
            LightVolumetricFogEnergy = 1.6f,
            ShadowBias = 0.04f,
            ShadowBlur = 1.6f,
            Position = new Vector3(0, tall * 0.5f, 0),
            DistanceFadeEnabled = true,
            DistanceFadeBegin = 60,
            DistanceFadeLength = 15,
            DistanceFadeShadow = 40,
            Visible = energy > 0
        };
        AddChild(Lamp);

        if (noise is { } heardNoise)
        {
            sound = sounds.Loop(heardNoise, heard);
            AddChild(sound);
        }
    }

    private readonly Fires fires;
    private readonly List<MeshInstance3D> flames = [];
    private readonly GpuParticles3D sparks;
    private readonly AudioStreamPlayer3D? sound;
    private readonly float energy;
    private readonly float seed;
    private float clock;
    private float shade;
    private float strength = 1;
    private float pace = 1;

    /// <summary>The light it throws.</summary>
    public OmniLight3D Lamp { get; }

    /// <summary>Whether what stands in its light throws a shadow. Coming and going, the shadows fade.</summary>
    public bool HasShadow { get; set; }

    /// <summary>How strongly it burns, where zero is out and one is as usual.</summary>
    public float Strength
    {
        get => strength;
        set
        {
            strength = value;
            flames.ForEach(flame => flame.SetInstanceShaderParameter("strength", value));
            flames.ForEach(flame => flame.Visible = value > 0.02f);
            sparks.Emitting = value > 0.2f;
            Lamp.Visible = value > 0.02f && energy > 0;

            if (sound is not null)
            {
                sound.VolumeDb = value > 0.02f ? Mathf.LinearToDb(Math.Min(value, 1)) - 4 : -80;
            }
        }
    }

    /// <inheritdoc />
    public override void _Process(double delta)
    {
        if (pace != fires.Pace)
        {
            pace = fires.Pace;
            sparks.SpeedScale = pace;
        }

        clock += (float)delta * pace;
        shade = Mathf.MoveToward(shade, HasShadow ? 1 : 0, (float)delta * 2);
        Lamp.ShadowEnabled = shade > 0;
        Lamp.ShadowOpacity = shade;
        float at = clock + seed;
        float flicker = 1 + (0.1f * MathF.Sin(at * 11.3f)) + (0.07f * MathF.Sin((at * 23.7f) + 1.1f)) + (0.08f * MathF.Sin((at * 5.1f) + 0.4f));
        Lamp.LightEnergy = energy * flicker * strength;
    }
}
