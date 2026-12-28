namespace Markwardt.KingdomAction;

/// <summary>The files of a sound.</summary>
/// <param name="File">Their name, without the number of the variant.</param>
/// <param name="Count">How many variants there are, or zero for a single file without a number.</param>
/// <param name="Volume">A correction of the loudness, in decibels.</param>
internal sealed record NoiseEntry(string File, int Count, float Volume = 0)
{
    /// <summary>The places of the files in the project.</summary>
    public IReadOnlyList<string> Paths { get; } = Count == 0 ? [$"res://Assets/Audio/Sounds/{File}.ogg"] : [.. Enumerable.Range(1, Count).Select(number => $"res://Assets/Audio/Sounds/{File}_{number}.ogg")];

    /// <summary>Whether it goes on without an end.</summary>
    public bool IsLoop => Count == 0 && File.EndsWith("loop", StringComparison.Ordinal);
}
