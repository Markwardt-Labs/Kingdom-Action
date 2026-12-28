namespace Markwardt.KingdomAction;

/// <summary>Whoever decides what the hero does.</summary>
internal interface IPilot
{
    /// <summary>Decides what he does at this moment.</summary>
    /// <param name="world">The world he is in.</param>
    /// <returns>What he does.</returns>
    Intent Read(World world);

    /// <summary>Lets time pass that has nothing to do with the world, for turning the camera.</summary>
    /// <param name="world">The world.</param>
    /// <param name="delta">The seconds.</param>
    void Look(World world, float delta);
}
