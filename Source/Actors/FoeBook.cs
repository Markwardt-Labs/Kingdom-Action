namespace Markwardt.KingdomAction;

/// <summary>The minions of the Chain legion.</summary>
internal sealed class FoeBook
{
    private readonly Dictionary<CastId, FoeKind> kinds = new FoeKind[]
    {
        new(CastId.Rusher, 4.9f, new Blow("Attack1", [0.8f], 20) { Chain = 1.2f, End = 1.35f, Reach = 2.1f, Arc = 120, Push = 4, Stride = 1.5f }, new Blow("Attack2", [0.95f], 20) { Chain = 1.4f, End = 1.6f, Reach = 2.1f, Arc = 90, Push = 5, Stride = 3 }),
        new(CastId.Bearer, 3.2f, new Blow("Attack1", [0.85f], 20) { Chain = 1.2f, End = 1.4f, Reach = 2.1f, Arc = 90, Push = 4, Stride = 1 }, new Blow("Attack2", [0.7f], 20) { Chain = 1.1f, End = 1.3f, Reach = 2, Arc = 110, Push = 7, Stride = 1.6f })
        {
            Distance = 2.8f,
            HasShield = true,
            Patience = 2.2f,
            Pitch = 0.8f
        },
        new(CastId.Thrower, 3.9f, new Blow("Attack1", [0.95f], 20) { Chain = 1.4f, End = 1.6f, Push = 3.5f, Stride = 0 }, new Blow("Attack2", [0.6f], 20) { Chain = 1, End = 1.2f, Reach = 1.9f, Arc = 90, Push = 3, Stride = 0.6f })
        {
            Distance = 8.5f,
            IsThrower = true,
            Patience = 2.6f,
            Pitch = 1.15f
        }
    }.ToDictionary(kind => kind.Who);

    /// <summary>Gets a kind of minion.</summary>
    /// <param name="who">Which.</param>
    public FoeKind this[CastId who] => kinds[who];
}
