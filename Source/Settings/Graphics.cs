namespace Markwardt.MaximumMight;

/// <summary>Draws the picture as the player has set it.</summary>
internal interface IGraphics
{
    /// <summary>Something was changed, so whoever dressed a sky or a lamp dresses it again.</summary>
    event Action? Changed;

    /// <summary>How fine shadows are.</summary>
    Detail Shadows { get; }

    /// <summary>How fine fog, glow, and the shade where things meet are.</summary>
    Detail Effect { get; }

    /// <summary>Whether to draw as fine as the game can, whatever the player has set, as pictures that are taken to be compared do.</summary>
    bool IsHeld { get; set; }

    /// <summary>Takes over what the player has set for everything but the window.</summary>
    /// <param name="screen">The viewport the game is drawn in.</param>
    void Apply(Viewport screen);

    /// <summary>Takes over what the player has set for the window.</summary>
    void ApplyWindow();

    /// <summary>Finishes the picture under a sky.</summary>
    /// <param name="sky">The sky and how the picture is finished.</param>
    void Dress(Environment sky);
}

/// <inheritdoc cref="IGraphics" />
/// <param name="settings">What the player has set.</param>
internal sealed class Graphics(ISettingsStore settings) : IGraphics
{
    /// <inheritdoc />
    public event Action? Changed;

    /// <inheritdoc />
    public Detail Shadows => IsHeld ? Detail.High : settings.Shadows;

    /// <inheritdoc />
    public Detail Effect => IsHeld ? Detail.High : settings.Effect;

    /// <inheritdoc />
    public bool IsHeld { get; set; }

    /// <inheritdoc />
    public void Apply(Viewport screen)
    {
        screen.Scaling3DScale = IsHeld ? 1 : settings.RenderScale / 100f;
        screen.Msaa3D = Effect == Detail.Low ? Viewport.Msaa.Msaa2X : Viewport.Msaa.Msaa4X;

        // The edges of what is brighter than white stay jagged with multisampling alone.
        screen.ScreenSpaceAA = Effect == Detail.Low ? Viewport.ScreenSpaceAAEnum.Fxaa : Viewport.ScreenSpaceAAEnum.Smaa;
        screen.UseDebanding = true;
        RenderingServer.ShadowQuality softness = Shadows switch
        {
            Detail.Low => RenderingServer.ShadowQuality.SoftVeryLow,
            Detail.Medium => RenderingServer.ShadowQuality.SoftLow,
            _ => RenderingServer.ShadowQuality.SoftMedium
        };
        RenderingServer.DirectionalSoftShadowFilterSetQuality(softness);
        RenderingServer.PositionalSoftShadowFilterSetQuality(softness);
        RenderingServer.DirectionalShadowAtlasSetSize(Shadows == Detail.Low ? 2048 : 4096, true);
        screen.PositionalShadowAtlasSize = Shadows switch { Detail.Low => 2048, Detail.Medium => 4096, _ => 6144 };
        RenderingServer.EnvironmentSetSsaoQuality(Effect == Detail.High ? RenderingServer.EnvironmentSsaoQuality.Medium : RenderingServer.EnvironmentSsaoQuality.Low, true, 0.5f, 2, 50, 300);

        // The haze of the great halls is soft enough to be worked out coarsely.
        int grain = Effect == Detail.High ? 64 : 32;
        RenderingServer.EnvironmentSetVolumetricFogVolumeSize(grain, grain);
        Changed?.Invoke();
    }

    /// <inheritdoc />
    public void ApplyWindow()
    {
        if (DisplayServer.GetName() == "headless")
        {
            return;
        }

        DisplayServer.WindowSetVsyncMode(settings.IsVsync ? DisplayServer.VSyncMode.Enabled : DisplayServer.VSyncMode.Disabled);
        bool isFull = DisplayServer.WindowGetMode() is DisplayServer.WindowMode.Fullscreen or DisplayServer.WindowMode.ExclusiveFullscreen;

        if (isFull != (settings.ScreenMode == ScreenMode.Fullscreen))
        {
            DisplayServer.WindowSetMode(isFull ? DisplayServer.WindowMode.Windowed : DisplayServer.WindowMode.Fullscreen);
        }
    }

    /// <inheritdoc />
    public void Dress(Environment sky)
    {
        sky.GlowEnabled = Effect != Detail.Low;
        sky.SsaoEnabled = Effect != Detail.Low;
        sky.VolumetricFogEnabled = Effect != Detail.Low && sky.VolumetricFogDensity > 0;
        float brightness = IsHeld ? 1 : settings.Brightness;
        sky.AdjustmentEnabled = true;
        sky.AdjustmentBrightness = brightness;
    }
}
