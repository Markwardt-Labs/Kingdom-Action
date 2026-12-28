namespace Markwardt.KingdomAction;

/// <summary>Writes how long something has lasted.</summary>
internal sealed class SpanText
{
    /// <summary>Writes it in words.</summary>
    /// <param name="seconds">The seconds.</param>
    /// <returns>The words, such as "1 h 5 min".</returns>
    public string Long(double seconds)
    {
        int minutes = (int)(Math.Max(0, seconds) / 60);
        return minutes >= 60 ? $"{minutes / 60} h {minutes % 60} min" : $"{minutes} min";
    }
}
