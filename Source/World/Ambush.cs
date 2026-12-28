namespace Markwardt.KingdomAction;

/// <summary>A few minions who stand about until the hero comes near enough, and then go for him together.</summary>
internal sealed partial class Ambush : Node3D, IFixture
{
    /// <summary>Lets them stand about.</summary>
    /// <param name="world">The world.</param>
    /// <param name="foes">The minions.</param>
    /// <param name="sight">How far they see.</param>
    public Ambush(World world, IReadOnlyList<Foe> foes, float sight)
    {
        this.world = world;
        this.sight = sight;
        Foes = foes;
    }

    private readonly World world;
    private readonly float sight;
    private float alarm = -1;
    private int woken;

    /// <summary>The minions.</summary>
    public IReadOnlyList<Foe> Foes { get; }

    /// <summary>Whether they have noticed him.</summary>
    public bool IsAwake => alarm >= 0;

    /// <summary>Whether all of them are dead.</summary>
    public bool IsBeaten => Foes.All(foe => !IsInstanceValid(foe) || !foe.IsAlive);

    /// <summary>Lets them notice him now.</summary>
    public void Wake()
        => alarm = MathF.Max(alarm, 0);

    /// <inheritdoc />
    public void Advance(float step)
    {
        if (alarm < 0)
        {
            Vector3 hero = world.Hero.GlobalPosition;
            bool isSeen = world.Hero.State != HeroState.Acting && Foes.Any(foe => IsInstanceValid(foe) && foe.IsAlive && (foe.State != FoeState.Idle || (foe.WayTo(hero).Length() < sight && MathF.Abs(foe.GlobalPosition.Y - hero.Y) < 3.4f && world.Sees(foe, world.Hero))));
            alarm = isSeen ? 0 : -1;
            return;
        }

        // Not all of them turn around in the same moment.
        alarm += step;

        while (woken < Foes.Count && alarm > woken * 0.22f)
        {
            if (IsInstanceValid(Foes[woken]) && Foes[woken].IsAlive)
            {
                Foes[woken].Wake(world.Hero);
            }

            woken++;
        }
    }
}
