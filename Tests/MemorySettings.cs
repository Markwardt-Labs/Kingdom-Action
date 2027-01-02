namespace Markwardt.MaximumMight;

/// <summary>Settings that are kept in memory, so that no test touches what the player has set.</summary>
internal sealed class MemorySettings : ISettingsStore
{
    /// <summary>Starts with the usual settings.</summary>
    public MemorySettings()
        => Restore();

    /// <summary>How often they were written down.</summary>
    public int Saves { get; private set; }

    /// <inheritdoc />
    public float Master { get; set; }

    /// <inheritdoc />
    public float Music { get; set; }

    /// <inheritdoc />
    public float Effects { get; set; }

    /// <inheritdoc />
    public float MouseSpeed { get; set; }

    /// <inheritdoc />
    public float StickSpeed { get; set; }

    /// <inheritdoc />
    public bool IsLookInverted { get; set; }

    /// <inheritdoc />
    public float CameraShake { get; set; }

    /// <inheritdoc />
    public float Vibration { get; set; }

    /// <inheritdoc />
    public string Bindings { get; set; } = "";

    /// <inheritdoc />
    public TextPace TextPace { get; set; }

    /// <inheritdoc />
    public float TextSize { get; set; }

    /// <inheritdoc />
    public bool HasHints { get; set; }

    /// <inheritdoc />
    public ScreenMode ScreenMode { get; set; }

    /// <inheritdoc />
    public bool IsVsync { get; set; }

    /// <inheritdoc />
    public int RenderScale { get; set; }

    /// <inheritdoc />
    public Detail Shadows { get; set; }

    /// <inheritdoc />
    public Detail Effect { get; set; }

    /// <inheritdoc />
    public float FieldOfView { get; set; }

    /// <inheritdoc />
    public float Brightness { get; set; }

    /// <inheritdoc />
    public bool IsDeveloper { get; set; }

    /// <inheritdoc />
    public void Restore()
        => new UsualSettings().Lay(this);

    /// <inheritdoc />
    public void Save()
        => Saves++;
}
