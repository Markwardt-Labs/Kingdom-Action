namespace Markwardt.MaximumMight;

/// <summary>Shows the air of a place: its sky, its light and its haze. Going from one place to another blends them.</summary>
internal sealed partial class Atmosphere : Node3D
{
    /// <summary>Makes an atmosphere.</summary>
    /// <param name="graphics">Draws the picture as the player has set it.</param>
    /// <param name="sounds">Where the sounds go.</param>
    /// <param name="air">The air to begin with.</param>
    public Atmosphere(IGraphics graphics, ISounds sounds, Air air)
    {
        this.graphics = graphics;
        this.sounds = sounds;
        Air = air;
        from = air;
        sky = new Sky { SkyMaterial = panorama, RadianceSize = Sky.RadianceSizeEnum.Size128 };
        Environment = new Environment
        {
            TonemapMode = Environment.ToneMapper.Agx,
            AdjustmentEnabled = true,
            AdjustmentContrast = 1.05f,
            AdjustmentSaturation = 1.1f,
            AmbientLightSource = Environment.AmbientSource.Color,
            ReflectedLightSource = Environment.ReflectionSource.Disabled,
            SsaoEnabled = true,
            SsaoRadius = 1.6f,
            SsaoIntensity = 2.2f,
            SsaoPower = 1.5f,
            GlowEnabled = true,
            GlowIntensity = 0.7f,
            GlowBloom = 0.04f,
            GlowHdrThreshold = 1.05f,
            GlowBlendMode = Environment.GlowBlendModeEnum.Softlight,
            FogEnabled = true,
            FogMode = Environment.FogModeEnum.Exponential,
            FogSkyAffect = 0.12f,
            VolumetricFogEnabled = true,
            VolumetricFogDetailSpread = 2,
            VolumetricFogAnisotropy = 0.35f,
            VolumetricFogAmbientInject = 0.25f,
            VolumetricFogSkyAffect = 0
        };
        Environment.SetGlowLevel(0, 0.4f);
        Environment.SetGlowLevel(1, 0.8f);
        Environment.SetGlowLevel(3, 0.7f);
        Environment.SetGlowLevel(5, 0.6f);
        AddChild(new WorldEnvironment { Environment = Environment });
        Sun = new DirectionalLight3D
        {
            ShadowEnabled = true,
            ShadowBlur = 1.4f,
            DirectionalShadowMode = DirectionalLight3D.ShadowMode.Parallel4Splits,
            LightAngularDistance = 0.6f
        };
        AddChild(Sun);
        Lay();
    }

    private readonly IGraphics graphics;
    private readonly ISounds sounds;
    private readonly Sky sky;
    private readonly PanoramaSkyMaterial panorama = new() { Filter = true };
    private Air from;
    private float share = 1;
    private float speed = 1;
    private float bolt;

    /// <summary>The engine's side of it.</summary>
    public Environment Environment { get; }

    /// <summary>The moon or the sun.</summary>
    public DirectionalLight3D Sun { get; }

    /// <summary>The air that is shown or being blended to.</summary>
    public Air Air { get; private set; }

    /// <summary>A factor on the brightness of the picture, for what blinds the eye.</summary>
    public float Glare { get; set; } = 1;

    /// <summary>Goes over to other air.</summary>
    /// <param name="air">The air.</param>
    /// <param name="seconds">How long it takes.</param>
    public void Become(Air air, float seconds)
    {
        if (air == Air)
        {
            return;
        }

        // From one sky to another there is nothing to blend.
        from = air.Sky != Air.Sky ? air : Air;
        Air = air;
        share = seconds <= 0 || from == air ? 1 : 0;
        speed = 1 / MathF.Max(seconds, 0.01f);
        Lay();
    }

    /// <summary>Lights the sky up for a moment.</summary>
    public void Lightning()
        => bolt = 1;

    /// <inheritdoc />
    public override void _EnterTree()
    {
        graphics.Changed += Dress;
        Dress();
        sounds.Echo(Air.Echo);
        sounds.Surround(Air.Sound);
    }

    /// <inheritdoc />
    public override void _ExitTree()
    {
        graphics.Changed -= Dress;
        sounds.Surround(null);
    }

    /// <inheritdoc />
    public override void _Process(double delta)
    {
        if (share < 1)
        {
            share = MathF.Min(1, share + ((float)delta * speed));
        }

        bolt = MathF.Max(0, bolt - ((float)delta * 2.2f));
        Lay();
    }

    private void Dress()
        => graphics.Dress(Environment);

    private void Lay()
    {
        float at = share * share * (3 - (2 * share));

        if (Air.Sky.Length > 0)
        {
            panorama.Panorama ??= ResourceLoader.Load<Texture2D>(Air.Sky);

            if (panorama.Panorama.ResourcePath != Air.Sky)
            {
                panorama.Panorama = ResourceLoader.Load<Texture2D>(Air.Sky);
            }

            panorama.EnergyMultiplier = Air.SkyEnergy * (1 + (bolt * 1.6f));
            Environment.Sky = sky;
            Environment.BackgroundMode = Environment.BGMode.Sky;
        }
        else
        {
            Environment.BackgroundMode = Environment.BGMode.Color;
            Environment.BackgroundColor = from.Haze.Lerp(Air.Haze, at).Darkened(0.4f);
        }

        Environment.AmbientLightColor = from.Ambient.Lerp(Air.Ambient, at);
        Environment.AmbientLightEnergy = Mathf.Lerp(from.AmbientEnergy, Air.AmbientEnergy, at) * (1 + (bolt * 1.4f));
        Environment.FogLightColor = from.Haze.Lerp(Air.Haze, at);
        Environment.FogLightEnergy = Mathf.Lerp(from.HazeEnergy, Air.HazeEnergy, at);
        Environment.FogDensity = Mathf.Lerp(from.HazeDensity, Air.HazeDensity, at);
        Environment.FogAerialPerspective = Mathf.Lerp(from.Depth, Air.Depth, at);
        Environment.FogHeight = Air.Bottom;
        Environment.FogHeightDensity = Mathf.Lerp(from.BottomDensity, Air.BottomDensity, at);
        Environment.VolumetricFogDensity = Mathf.Lerp(from.Dust, Air.Dust, at);
        Environment.VolumetricFogAlbedo = from.DustColor.Lerp(Air.DustColor, at);
        Environment.VolumetricFogLength = Mathf.Lerp(from.DustReach, Air.DustReach, at);
        Environment.TonemapExposure = Mathf.Lerp(from.Exposure, Air.Exposure, at) * Glare;
        Sun.LightColor = from.Sun.Lerp(Air.Sun, at);
        Sun.LightEnergy = Mathf.Lerp(from.SunEnergy, Air.SunEnergy, at) * (1 + (bolt * 3));
        Sun.DirectionalShadowMaxDistance = Air.ShadowReach;
        Sun.Visible = Sun.LightEnergy > 0.01f;
        Sun.RotationDegrees = new Vector3(-Air.SunPlace.X, Air.SunPlace.Y, 0);

        if (IsInsideTree())
        {
            sounds.Echo(Mathf.Lerp(from.Echo, Air.Echo, at));
            sounds.Surround(Air.Sound);
        }
    }
}
