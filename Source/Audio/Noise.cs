namespace Markwardt.KingdomAction;

/// <summary>The sounds. Which files each of them picks from is written in <see cref="NoiseBook"/>.</summary>
internal enum Noise
{
    /// <summary>A soldier's boot on stone.</summary>
    StepStone,

    /// <summary>The changed hero's boot on stone.</summary>
    StepHeavy,

    /// <summary>A boot on earth.</summary>
    StepDirt,

    /// <summary>A boot in shallow water.</summary>
    StepWater,

    /// <summary>A landing.</summary>
    Land,

    /// <summary>A landing that shakes the floor.</summary>
    LandHeavy,

    /// <summary>A leap.</summary>
    Jump,

    /// <summary>A roll.</summary>
    Roll,

    /// <summary>Hands catch a ledge.</summary>
    Grab,

    /// <summary>A light blade through air.</summary>
    Swing,

    /// <summary>A heavy blade through air.</summary>
    SwingHeavy,

    /// <summary>A blade bites.</summary>
    HitFlesh,

    /// <summary>A mighty blow lands.</summary>
    HitHeavy,

    /// <summary>A blow rings off a blade.</summary>
    Block,

    /// <summary>A guard is broken.</summary>
    GuardBreak,

    /// <summary>A sword is drawn.</summary>
    SwordDraw,

    /// <summary>A sword is driven into the earth.</summary>
    SwordPlant,

    /// <summary>A blade meets stone.</summary>
    HitStone,

    /// <summary>A man puts his back into it.</summary>
    ManEffort,

    /// <summary>A man is hurt.</summary>
    ManHurt,

    /// <summary>A man falls.</summary>
    ManDeath,

    /// <summary>The roar of the change.</summary>
    ManRoar,

    /// <summary>A woman puts her back into it.</summary>
    WomanEffort,

    /// <summary>A woman laughs.</summary>
    WomanLaugh,

    /// <summary>A minion growls.</summary>
    FoeGrowl,

    /// <summary>A minion strikes.</summary>
    FoeAttack,

    /// <summary>A minion is hurt.</summary>
    FoeHurt,

    /// <summary>A minion falls.</summary>
    FoeDeath,

    /// <summary>Many minions, far off, without an end.</summary>
    FoeHorde,

    /// <summary>The horn of the dark army.</summary>
    WarHorn,

    /// <summary>The great door grinds.</summary>
    DoorStone,

    /// <summary>The great door falls shut.</summary>
    DoorSlam,

    /// <summary>The great door bursts open.</summary>
    DoorBreak,

    /// <summary>The beam drops into its place.</summary>
    Beam,

    /// <summary>A grate bursts.</summary>
    Grate,

    /// <summary>The temple shakes.</summary>
    Quake,

    /// <summary>The temple trembles without an end.</summary>
    QuakeLoop,

    /// <summary>Rocks fall.</summary>
    RockFall,

    /// <summary>A slab gives way.</summary>
    Crumble,

    /// <summary>A great blade swings by.</summary>
    BladeSwing,

    /// <summary>A dart flies.</summary>
    Dart,

    /// <summary>Spikes.</summary>
    Spikes,

    /// <summary>Chains rattle.</summary>
    Chain,

    /// <summary>A mechanism moves.</summary>
    Lever,

    /// <summary>A torch burns.</summary>
    TorchLoop,

    /// <summary>A great fire burns.</summary>
    BrazierLoop,

    /// <summary>The campfire burns.</summary>
    CampfireLoop,

    /// <summary>A fire is lit.</summary>
    FireLight,

    /// <summary>A drop of water.</summary>
    Drip,

    /// <summary>Still water in a vault.</summary>
    WaterLoop,

    /// <summary>Something falls into deep water.</summary>
    Splash,

    /// <summary>Wind on the mountain.</summary>
    WindLoop,

    /// <summary>A huge empty hall.</summary>
    CaveLoop,

    /// <summary>Thunder.</summary>
    Thunder,

    /// <summary>The hum of the relic.</summary>
    RelicLoop,

    /// <summary>The relic is taken.</summary>
    RelicTake,

    /// <summary>The relic breaks open.</summary>
    RelicBurst,

    /// <summary>A heartbeat.</summary>
    Heartbeat,

    /// <summary>Magic gathers.</summary>
    MagicCharge,

    /// <summary>A bolt of magic.</summary>
    MagicBolt,

    /// <summary>Magic bursts.</summary>
    MagicBurst,

    /// <summary>Wounds close.</summary>
    Heal,

    /// <summary>Poison hisses.</summary>
    Poison,

    /// <summary>A bow is drawn.</summary>
    BowDraw,

    /// <summary>An arrow flies.</summary>
    BowShot,

    /// <summary>A noble horn.</summary>
    Horn,

    /// <summary>The tiger growls.</summary>
    TigerGrowl,

    /// <summary>The tiger roars.</summary>
    TigerRoar,

    /// <summary>A sledgehammer meets the ground.</summary>
    HammerHit,

    /// <summary>A thin quick blade.</summary>
    Rapier,

    /// <summary>A banner snaps in the wind.</summary>
    Flag,

    /// <summary>Something is thrown.</summary>
    Throw,

    /// <summary>A net flies.</summary>
    Net,

    /// <summary>A great axe swings.</summary>
    AxeSwing,

    /// <summary>A coin.</summary>
    Coin,

    /// <summary>A vial breaks.</summary>
    Glass,

    /// <summary>The cursor of a menu moves.</summary>
    UiMove,

    /// <summary>Something is chosen.</summary>
    UiAccept,

    /// <summary>One step back.</summary>
    UiBack,

    /// <summary>That does not work.</summary>
    UiError,

    /// <summary>A campaign begins.</summary>
    UiStart,

    /// <summary>A letter is written.</summary>
    UiType,

    /// <summary>A panel opens.</summary>
    UiOpen,

    /// <summary>A panel closes.</summary>
    UiClose,

    /// <summary>A glint before a strike.</summary>
    Warning
}
