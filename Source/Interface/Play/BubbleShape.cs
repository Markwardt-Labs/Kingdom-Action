namespace Markwardt.KingdomAction;

/// <summary>How a bubble is drawn, which tells how its words are meant before they are read.</summary>
internal enum BubbleShape
{
    /// <summary>Round and calm, with a name, for what somebody says in a talk.</summary>
    Speech,

    /// <summary>With points all around, for what somebody shouts.</summary>
    Shout,

    /// <summary>A dark cloud with smaller ones below it, for what the hero does not say aloud.</summary>
    Thought,

    /// <summary>A small one, for what somebody says in passing.</summary>
    Remark
}
