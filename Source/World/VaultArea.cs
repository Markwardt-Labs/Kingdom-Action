namespace Markwardt.KingdomAction;

/// <summary>The parts of the temple, from the camp outside to the chamber of the relic. Each is a file of the same name in <c>Assets/Vault/</c>.</summary>
internal enum VaultArea
{
    /// <summary>The camp, the path and the forecourt.</summary>
    Outside,

    /// <summary>The hall behind the great doors.</summary>
    Gatehall,

    /// <summary>The hall of carvings.</summary>
    Carvings,

    /// <summary>The square shaft with the great stair.</summary>
    GreatStair,

    /// <summary>The bridge between the kneeling statues.</summary>
    Causeway,

    /// <summary>The cistern, the ossuary and the corridors between them.</summary>
    Undercroft,

    /// <summary>The round chamber of the relic.</summary>
    RelicChamber
}
