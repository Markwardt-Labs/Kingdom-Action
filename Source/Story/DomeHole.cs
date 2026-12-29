namespace Markwardt.MaximumMight;

/// <summary>An opening high in the dome over the chamber of the relic, through which somebody can leap down.</summary>
/// <param name="Start">Where they crouch before, in the dark above it.</param>
/// <param name="Rim">The edge of it.</param>
/// <param name="Landing">Where they land on the floor.</param>
internal sealed record DomeHole(Vector3 Start, Vector3 Rim, Vector3 Landing);
