namespace Markwardt.MaximumMight;

/// <summary>What the player has set, kept between runs of the game.</summary>
internal interface ISettingsStore
{
    /// <summary>The loudness of everything, from zero to one.</summary>
    float Master { get; set; }

    /// <summary>The loudness of the music, from zero to one.</summary>
    float Music { get; set; }

    /// <summary>The loudness of the sounds, from zero to one.</summary>
    float Effects { get; set; }

    /// <summary>How fast the mouse turns the camera, where one is the usual speed.</summary>
    float MouseSpeed { get; set; }

    /// <summary>How fast the stick turns the camera, where one is the usual speed.</summary>
    float StickSpeed { get; set; }

    /// <summary>Whether pushing up tilts the camera down.</summary>
    bool IsLookInverted { get; set; }

    /// <summary>How much the camera shakes at blows, from zero to one.</summary>
    float CameraShake { get; set; }

    /// <summary>How hard a gamepad vibrates at blows, from zero to one.</summary>
    float Vibration { get; set; }

    /// <summary>The keys and buttons the player has changed, as <see cref="IInputBindings.Overrides"/> writes them.</summary>
    string Bindings { get; set; }

    /// <summary>How fast talk is written out.</summary>
    TextPace TextPace { get; set; }

    /// <summary>How large talk, told text and hints are written while playing, where one is the usual size.</summary>
    float TextSize { get; set; }

    /// <summary>Whether the controls are explained as the story goes.</summary>
    bool HasHints { get; set; }

    /// <summary>How the game sits on the screen.</summary>
    ScreenMode ScreenMode { get; set; }

    /// <summary>Whether pictures wait for the screen, so that none is torn.</summary>
    bool IsVsync { get; set; }

    /// <summary>How large the world is drawn, in percent of the window.</summary>
    int RenderScale { get; set; }

    /// <summary>How fine shadows are.</summary>
    Detail Shadows { get; set; }

    /// <summary>How fine fog, glow, and the shade where things meet are.</summary>
    Detail Effect { get; set; }

    /// <summary>How wide the camera sees, in degrees from top to bottom.</summary>
    float FieldOfView { get; set; }

    /// <summary>How bright the picture is, where one is as it was painted.</summary>
    float Brightness { get; set; }

    /// <summary>Whether the tools of a developer are offered, such as going straight to any part of the story.</summary>
    bool IsDeveloper { get; set; }

    /// <summary>Puts everything back to how it came, except for the keys.</summary>
    void Restore();

    /// <summary>Writes the settings to disk.</summary>
    void Save();
}

/// <inheritdoc cref="ISettingsStore" />
[ExcludeFromCodeCoverage]
internal sealed class SettingsStore : ISettingsStore
{
    /// <summary>Reads the settings, or starts with the usual ones when there are none.</summary>
    public SettingsStore()
    {
        ConfigFile file = new();
        file.Load(path);
        Restore();
        Master = Within(file, "master", Master, 0, 1);
        Music = Within(file, "music", Music, 0, 1);
        Effects = Within(file, "effects", Effects, 0, 1);
        MouseSpeed = Within(file, "mouse_speed", MouseSpeed, 0.2f, 3);
        StickSpeed = Within(file, "stick_speed", StickSpeed, 0.2f, 3);
        IsLookInverted = Flag(file, "inverts_look", IsLookInverted);
        CameraShake = Within(file, "camera_shake", CameraShake, 0, 1);
        Vibration = Within(file, "vibration", Vibration, 0, 1);
        Bindings = file.GetValue(section, "bindings", Bindings).AsString();
        TextPace = Choice(file, "text_pace", TextPace);
        TextSize = Within(file, "text_size", TextSize, 1, 1.5f);
        HasHints = Flag(file, "hints", HasHints);
        ScreenMode = Choice(file, "screen_mode", ScreenMode);
        IsVsync = Flag(file, "vsync", IsVsync);
        RenderScale = Math.Clamp(file.GetValue(section, "render_scale", RenderScale).AsInt32(), 50, 150);
        Shadows = Choice(file, "shadows", Shadows);
        Effect = Choice(file, "picture_effects", Effect);
        FieldOfView = Within(file, "field_of_view", FieldOfView, 45, 80);
        Brightness = Within(file, "brightness", Brightness, 0.7f, 1.5f);
        IsDeveloper = Flag(file, "developer_mode", IsDeveloper);
    }

    private readonly string path = "user://settings.cfg";
    private readonly string section = "settings";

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
    {
        ConfigFile file = new();
        file.SetValue(section, "master", Master);
        file.SetValue(section, "music", Music);
        file.SetValue(section, "effects", Effects);
        file.SetValue(section, "mouse_speed", MouseSpeed);
        file.SetValue(section, "stick_speed", StickSpeed);
        file.SetValue(section, "inverts_look", IsLookInverted);
        file.SetValue(section, "camera_shake", CameraShake);
        file.SetValue(section, "vibration", Vibration);
        file.SetValue(section, "bindings", Bindings);
        file.SetValue(section, "text_pace", (int)TextPace);
        file.SetValue(section, "text_size", TextSize);
        file.SetValue(section, "hints", HasHints);
        file.SetValue(section, "screen_mode", (int)ScreenMode);
        file.SetValue(section, "vsync", IsVsync);
        file.SetValue(section, "render_scale", RenderScale);
        file.SetValue(section, "shadows", (int)Shadows);
        file.SetValue(section, "picture_effects", (int)Effect);
        file.SetValue(section, "field_of_view", FieldOfView);
        file.SetValue(section, "brightness", Brightness);
        file.SetValue(section, "developer_mode", IsDeveloper);

        // Written beside the old ones first, so that a crash or a full disk never costs them.
        string draft = $"{path}.new";
        string written = file.EncodeToText();

        using (FileAccess? place = FileAccess.Open(draft, FileAccess.ModeFlags.Write))
        {
            place?.StoreString(written);
        }

        if (!FileAccess.FileExists(draft) || FileAccess.GetFileAsString(draft) != written || DirAccess.RenameAbsolute(draft, path) != Error.Ok)
        {
            GD.PushError("The settings could not be written.");
        }
    }

    private bool Flag(ConfigFile file, string key, bool usual)
        => file.GetValue(section, key, usual).AsBool();

    private float Within(ConfigFile file, string key, float usual, float low, float high)
        => file.GetValue(section, key, usual) is { VariantType: Variant.Type.Float or Variant.Type.Int } read && float.IsFinite(read.AsSingle()) ? Math.Clamp(read.AsSingle(), low, high) : usual;

    private T Choice<T>(ConfigFile file, string key, T usual)
        where T : struct, Enum
    {
        T read = (T)Enum.ToObject(typeof(T), file.GetValue(section, key, Convert.ToInt32(usual, CultureInfo.InvariantCulture)).AsInt32());
        return Enum.IsDefined(read) ? read : usual;
    }
}
