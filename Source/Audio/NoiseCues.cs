namespace Markwardt.KingdomAction;

/// <summary>What is heard at which moment of a movement, for those that sound the same wherever they are done.</summary>
internal sealed class NoiseCues
{
    private readonly Dictionary<(CastId Who, string Clip), (float Time, Noise Noise)[]> own = new()
    {
        [(CastId.Aurelia, "Strike")] = [(1.02f, Noise.SwingHeavy), (1.2f, Noise.Flag)],
        [(CastId.Aurelia, "Cheer")] = [(0.55f, Noise.Flag), (0.62f, Noise.WomanLaugh), (1.12f, Noise.Flag)],
        [(CastId.Kessa, "Strike")] = [(0.54f, Noise.AxeSwing), (0.56f, Noise.WomanEffort), (1.14f, Noise.AxeSwing)],
        [(CastId.Kessa, "Cheer")] = [(0.5f, Noise.WomanLaugh)],
        [(CastId.Hadric, "Strike")] = [(0.84f, Noise.SwingHeavy), (0.8f, Noise.ManEffort), (1.02f, Noise.HammerHit)],
        [(CastId.Hadric, "Forge")] = [(0.78f, Noise.HammerHit)],
        [(CastId.Hadric, "Cheer")] = [(0.5f, Noise.ManRoar)],
        [(CastId.Oren, "Strike")] = [(0.3f, Noise.BowDraw), (0.8f, Noise.BowShot), (1.27f, Noise.BowShot), (1.73f, Noise.BowShot)],
        [(CastId.Oren, "Cheer")] = [(0.5f, Noise.ManRoar)],
        [(CastId.Sigrun, "Strike")] = [(0.42f, Noise.Horn), (1.34f, Noise.TigerRoar)],
        [(CastId.Sigrun, "Cheer")] = [(0.35f, Noise.Horn), (1.2f, Noise.WomanLaugh)],
        [(CastId.Tiger, "Strike")] = [(0.2f, Noise.TigerGrowl), (0.42f, Noise.Swing)],
        [(CastId.Tiger, "Pounce")] = [(0.55f, Noise.TigerGrowl), (1.13f, Noise.LandHeavy)],
        [(CastId.Tiger, "Roar")] = [(0.3f, Noise.TigerRoar)],
        [(CastId.Selvira, "Strike")] = [(0.25f, Noise.MagicCharge), (0.8f, Noise.MagicBolt), (1.14f, Noise.MagicBolt), (1.58f, Noise.MagicBurst)],
        [(CastId.Selvira, "Cheer")] = [(0.5f, Noise.WomanLaugh), (0.62f, Noise.MagicBolt)],
        [(CastId.Hespera, "Strike")] = [(0.8f, Noise.Throw), (1.26f, Noise.Grab), (1.52f, Noise.Throw), (1.95f, Noise.Glass), (2, Noise.Poison)],
        [(CastId.Hespera, "Cheer")] = [(0.55f, Noise.WomanLaugh)],
        [(CastId.Tamsin, "Strike")] = [(0.52f, Noise.Throw), (1.3f, Noise.Chain), (1.72f, Noise.Grab)],
        [(CastId.Tamsin, "Cheer")] = [(0.4f, Noise.WomanLaugh)],
        [(CastId.Lucian, "Strike")] = [(0.74f, Noise.Rapier), (0.98f, Noise.Rapier), (1.22f, Noise.Rapier), (1.64f, Noise.Rapier)],
        [(CastId.Champion, "Roar")] = [(0.13f, Noise.ManRoar)]
    };
    private readonly Dictionary<string, (float Time, Noise Noise)[]> shared = new()
    {
        ["Swing"] = [(0.38f, Noise.Swing)],
        ["Heavy1"] = [(0.3f, Noise.SwingHeavy)],
        ["Heavy2"] = [(0.42f, Noise.SwingHeavy)],
        ["AirLight"] = [(0.1f, Noise.Swing)],
        ["PlungeLand"] = [(0.05f, Noise.LandHeavy)],
        ["BlockHit"] = [(0.03f, Noise.Block)],
        ["Heave"] = [(0.7f, Noise.Beam), (0.9f, Noise.ManEffort)],
        ["Plant"] = [(0.62f, Noise.SwordPlant)],
        ["Seize"] = [(0.42f, Noise.Grab)],
        ["Struck"] = [(0.04f, Noise.HitFlesh)],
        ["Attack1"] = [(0.35f, Noise.FoeAttack), (0.7f, Noise.Swing)],
        ["Attack2"] = [(0.4f, Noise.FoeAttack), (0.82f, Noise.Swing)],
        ["Taunt"] = [(0.4f, Noise.FoeGrowl)],
        ["Alert"] = [(0.2f, Noise.FoeGrowl)],
        ["HitA"] = [(0.03f, Noise.HitFlesh), (0.06f, Noise.FoeHurt)],
        ["HitB"] = [(0.03f, Noise.HitFlesh), (0.06f, Noise.FoeHurt)],
        ["DieA"] = [(0.05f, Noise.FoeDeath)],
        ["DieB"] = [(0.05f, Noise.FoeDeath)],
        ["DieC"] = [(0.05f, Noise.FoeDeath)],
        ["GuardHit"] = [(0.03f, Noise.Block)],
        ["GuardBroken"] = [(0.03f, Noise.GuardBreak)],
        ["Light1"] = [(0.12f, Noise.Swing)],
        ["Light2"] = [(0.14f, Noise.Swing)],
        ["Light3"] = [(0.12f, Noise.Swing), (0.62f, Noise.SwingHeavy)],
        ["Smash"] = [(0.3f, Noise.SwingHeavy)],
        ["Lunge"] = [(0.22f, Noise.SwingHeavy)],
        ["Roll"] = [(0.1f, Noise.Roll)],
        ["Leap"] = [(0.05f, Noise.Jump)],
        ["Land"] = [(0.02f, Noise.LandHeavy)],
        ["Hook"] = [(0.12f, Noise.Swing)],
        ["Rake"] = [(0.55f, Noise.Swing)],
        ["Throw"] = [(0.3f, Noise.Throw)],
        ["Bash"] = [(0.2f, Noise.SwingHeavy)]
    };

    /// <summary>Finds what is heard in a movement.</summary>
    /// <param name="who">Who does it.</param>
    /// <param name="clip">What they do.</param>
    /// <returns>The sounds and their seconds.</returns>
    public (float Time, Noise Noise)[] Of(CastId who, string clip)
        => own.TryGetValue((who, clip), out (float, Noise)[]? cues) ? cues : shared.GetValueOrDefault(clip, []);
}
