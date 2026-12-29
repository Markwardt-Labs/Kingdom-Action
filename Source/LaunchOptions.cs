namespace Markwardt.MaximumMight;

/// <summary>What the command line asks for, after the <c>--</c> that separates the game's options from the engine's.</summary>
internal sealed class LaunchOptions
{
    /// <summary>Reads options of the form <c>--name</c> or <c>--name=value</c>.</summary>
    /// <param name="arguments">The arguments.</param>
    public LaunchOptions(IEnumerable<string> arguments)
        => values = arguments
            .Where(argument => argument.StartsWith("--", StringComparison.Ordinal))
            .Select(argument => argument[2..].Split('=', 2))
            .GroupBy(parts => parts[0])
            .ToDictionary(group => group.Key, group => group.Last().Length > 1 ? group.Last()[1] : "");

    private readonly Dictionary<string, string> values;

    /// <summary>The scripted scenario to run, or null.</summary>
    public string? Auto => values.GetValueOrDefault("auto");

    /// <summary>The folder scripted scenarios write pictures to.</summary>
    public string Out => values.GetValueOrDefault("out") ?? "user://shots";

    /// <summary>The safe point of the story to begin at, or null.</summary>
    public StoryPoint? Point => Enum.TryParse(values.GetValueOrDefault("point"), true, out StoryPoint point) && Enum.IsDefined(point) ? point : null;

    /// <summary>What a scripted scenario is about, or null for everything.</summary>
    public string? Only => values.GetValueOrDefault("only");

    /// <summary>The movements a scripted scenario shows, or an empty list for all.</summary>
    public IReadOnlyList<string> Clips => (values.GetValueOrDefault("clips") ?? "").Split(',', StringSplitOptions.RemoveEmptyEntries);

    /// <summary>The sides from which a scripted scenario looks at somebody, or an empty list for all.</summary>
    public IReadOnlyList<string> Views => (values.GetValueOrDefault("views") ?? "").Split(',', StringSplitOptions.RemoveEmptyEntries);

    /// <summary>The places a scripted scenario goes to, each as x, y, z and a turn in degrees, or an empty list.</summary>
    public IReadOnlyList<(Vector3 Place, float Yaw)> Places => [.. (values.GetValueOrDefault("at") ?? "").Split(';', StringSplitOptions.RemoveEmptyEntries).Select(text => text.Split(',').Select(part => float.Parse(part, CultureInfo.InvariantCulture)).ToArray()).Select(parts => (new Vector3(parts[0], parts[1], parts[2]), Mathf.DegToRad(parts[3])))];

    /// <summary>How many times faster than usual a scripted scenario is played.</summary>
    public float Pace => float.TryParse(values.GetValueOrDefault("pace"), NumberStyles.Float, CultureInfo.InvariantCulture, out float pace) ? pace : 1;

    /// <summary>How many seconds pass between two pictures of a scripted scenario, or null for its usual pace.</summary>
    public float? Every => float.TryParse(values.GetValueOrDefault("every"), NumberStyles.Float, CultureInfo.InvariantCulture, out float every) ? every : null;

    /// <summary>How many seconds a scripted scenario lasts, or null for its usual length.</summary>
    public float? Seconds => float.TryParse(values.GetValueOrDefault("seconds"), NumberStyles.Float, CultureInfo.InvariantCulture, out float seconds) ? seconds : null;
}
