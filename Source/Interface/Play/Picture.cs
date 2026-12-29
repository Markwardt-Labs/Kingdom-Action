namespace Markwardt.MaximumMight;

/// <summary>A painted picture and the text below it.</summary>
/// <param name="Image">The picture.</param>
/// <param name="Lines">The lines of the text.</param>
/// <param name="From">Where the eye begins: across and down from zero to one, and how near.</param>
/// <param name="To">Where the eye goes.</param>
internal sealed record Picture(Texture2D Image, IReadOnlyList<string> Lines, Vector3 From, Vector3 To)
{
    /// <summary>The seconds the eye takes to get from where it begins to where it goes.</summary>
    public float Span { get; init; } = 13;

    /// <summary>How long it has been shown.</summary>
    public float Age { get; set; }
}
