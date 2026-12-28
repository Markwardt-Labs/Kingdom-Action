namespace Markwardt.KingdomAction;

/// <summary>A part of a place that moves, such as a blade or a slab that breaks away.</summary>
internal interface IFixture
{
    /// <summary>Lets time pass.</summary>
    /// <param name="step">The seconds.</param>
    void Advance(float step);
}
