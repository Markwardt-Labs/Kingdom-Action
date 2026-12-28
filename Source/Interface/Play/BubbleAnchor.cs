namespace Markwardt.KingdomAction;

/// <summary>Whom a bubble belongs to, as the picture shows them.</summary>
/// <param name="Head">The middle of the head, or the place at the edge of the picture they are beyond.</param>
/// <param name="Radius">How large the head is in the picture.</param>
/// <param name="IsSeen">Whether the head is in the picture.</param>
internal readonly record struct BubbleAnchor(Vector2 Head, float Radius, bool IsSeen)
{
    /// <summary>What a bubble is to leave free of the head.</summary>
    public Rect2 Face => new(Head - (Vector2.One * Radius * 1.25f), Vector2.One * Radius * 2.5f);

    /// <summary>The body below the head, of somebody who stands.</summary>
    public Rect2 Body => new(Head - new Vector2(Radius * 1.8f, 0), new Vector2(Radius * 3.6f, Radius * 9));
}
