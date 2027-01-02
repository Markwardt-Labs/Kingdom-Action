namespace Markwardt.MaximumMight;

/// <summary>The settings the game comes with.</summary>
internal sealed class UsualSettings
{
    /// <summary>Lays them over what the player has set. The keys stay as they are.</summary>
    /// <param name="settings">What the player has set.</param>
    public void Lay(ISettingsStore settings)
    {
        settings.Master = 0.8f;
        settings.Music = 0.8f;
        settings.Effects = 1;
        settings.MouseSpeed = 1;
        settings.StickSpeed = 1;
        settings.IsLookInverted = false;
        settings.CameraShake = 1;
        settings.Vibration = 1;
        settings.TextPace = TextPace.Normal;
        settings.TextSize = 1;
        settings.HasHints = true;
        settings.ScreenMode = ScreenMode.Windowed;
        settings.IsVsync = true;
        settings.RenderScale = 100;
        settings.Shadows = Detail.High;
        settings.Effect = Detail.High;
        settings.FieldOfView = 58;
        settings.Brightness = 1;
        settings.IsDeveloper = false;
    }
}
