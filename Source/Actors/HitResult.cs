namespace Markwardt.KingdomAction;

/// <summary>What came of a blow.</summary>
internal enum HitResult
{
    /// <summary>It went past.</summary>
    Missed,

    /// <summary>It was stopped by a guard.</summary>
    Blocked,

    /// <summary>It hurt.</summary>
    Landed,

    /// <summary>It killed.</summary>
    Killed
}
