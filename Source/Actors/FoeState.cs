namespace Markwardt.KingdomAction;

/// <summary>What a minion is busy with.</summary>
internal enum FoeState
{
    /// <summary>Does what the story asks of it, or nothing.</summary>
    Idle,

    /// <summary>Has just noticed somebody.</summary>
    Alert,

    /// <summary>Hunts, and circles whoever it hunts.</summary>
    Hunt,

    /// <summary>Strikes.</summary>
    Attack,

    /// <summary>Has been hurt.</summary>
    Hurt,

    /// <summary>Reels, open to everything.</summary>
    Stagger,

    /// <summary>Is dead.</summary>
    Dead
}
