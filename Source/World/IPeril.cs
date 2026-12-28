namespace Markwardt.KingdomAction;

/// <summary>Something that is dangerous to be near.</summary>
internal interface IPeril
{
    /// <summary>Whether it could hurt somebody who stands in a place.</summary>
    /// <param name="place">The place.</param>
    /// <returns>Whether it could.</returns>
    bool Threatens(Vector3 place);
}
