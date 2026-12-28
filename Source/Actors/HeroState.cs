namespace Markwardt.KingdomAction;

/// <summary>What the hero is busy with.</summary>
internal enum HeroState
{
    /// <summary>Stands or goes, on the ground.</summary>
    Free,

    /// <summary>Strikes.</summary>
    Attack,

    /// <summary>Holds his guard up.</summary>
    Block,

    /// <summary>Rolls out of the way.</summary>
    Dodge,

    /// <summary>Is in the air.</summary>
    Air,

    /// <summary>Hangs from a ledge.</summary>
    Hang,

    /// <summary>Pulls himself up.</summary>
    Climb,

    /// <summary>Has been hurt.</summary>
    Hurt,

    /// <summary>Does what the story asks of him.</summary>
    Acting,

    /// <summary>Is dead.</summary>
    Dead
}
