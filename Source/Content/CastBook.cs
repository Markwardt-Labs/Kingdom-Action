namespace Markwardt.MaximumMight;

/// <summary>Everybody who has a body in the game, in the order the hall of heroes shows them.</summary>
internal interface ICastBook
{
    /// <summary>All of them.</summary>
    IReadOnlyList<CastMember> All { get; }

    /// <summary>Finds somebody.</summary>
    /// <param name="id">Who.</param>
    /// <returns>What the game knows about them.</returns>
    CastMember this[CastId id] { get; }
}

/// <inheritdoc cref="ICastBook" />
internal sealed class CastBook : ICastBook
{
    /// <summary>Writes the book.</summary>
    public CastBook()
        => index = All.ToDictionary(member => member.Id);

    private readonly Dictionary<CastId, CastMember> index;

    /// <inheritdoc />
    public IReadOnlyList<CastMember> All { get; } =
    [
        new(CastId.Soldier, "soldier", "The Soldier", "Who he was", CastGroup.Hero, "One of the last six men Highcrown could spare. No name anybody wrote down, no great deeds, and a sword that came out of a barrel with forty others.", new Color(0.72f, 0.6f, 0.42f))
        {
            Shared = ["Walk", "Run", "Block", "Hit", "Die", "Kneel"]
        },
        new(CastId.Champion, "champion", "The Champion", "Who he became", CastGroup.Hero, "The Wellstone took his dying for a claim and poured nine hundred years into the nearest living thing. The shirt did not survive it. The sword suddenly looks small.", new Color(0.62f, 0.36f, 0.95f))
        {
            Pitch = 0.86f,
            Shared = ["Walk", "Run", "Sprint", "Light1", "Light2", "Light3", "Roll", "Leap", "Airborne", "Land", "Climb", "Hit", "Die"]
        },
        new(CastId.Fenn, "fenn", "Ser Aldous Fenn", "Knight of Highcrown", CastGroup.Squad, "Large, calm, and the only one in good boots. If the Vault was ever meant to have a champion, it was him.", new Color(0.36f, 0.5f, 0.82f))
        {
            Pitch = 0.88f,
            TrunkGirth = 1.15f,
            Shared = ["Hit"]
        },
        new(CastId.Hob, "hob", "Hob", "Spearman without a spear", CastGroup.Squad, "Tall, lanky, and talks when he is nervous. He has been nervous since spring.", new Color(0.5f, 0.68f, 0.4f))
        {
            Pitch = 1.12f,
            Shared = ["Hit"]
        },
        new(CastId.Wat, "wat", "Old Wat", "Has seen every year of the war", CastGroup.Squad, "Broad, grey, and one ear short. He has buried three captains and remembers what each of them owed him.", new Color(0.62f, 0.62f, 0.64f))
        {
            Pitch = 0.92f,
            Shared = ["Hit"]
        },
        new(CastId.Jory, "jory", "Jory", "The older twin, by an hour", CastGroup.Squad, "He and Tam have shared a bed, a bowl and a watch since they could stand. He does the talking.", new Color(0.86f, 0.55f, 0.28f))
        {
            Shared = ["Hit"]
        },
        new(CastId.Tam, "tam", "Tam", "The younger twin", CastGroup.Squad, "Quieter than his brother and a little stronger. He has never in his life left a room before Jory did.", new Color(0.82f, 0.42f, 0.3f))
        {
            Pitch = 0.97f,
            Shared = ["Hit"]
        },
        new(CastId.Hadric, "hadric", "Hadric", "The smith", CastGroup.Companions, "Born to the forge clans, and once the partner of a man he does not talk about. He sold steel to whoever paid until minions burned his shop. He follows the work, and admits to liking the hero.", new Color(0.86f, 0.5f, 0.24f)) { Pitch = 0.84f, LegGirth = 1.6f, TrunkGirth = 1.15f, Greeting = "Put that down. It is not finished, and neither am I." },
        new(CastId.Aurelia, "aurelia", "Aurelia", "The princess", CastGroup.Companions, "King Osric's daughter. She was sent to a hunting lodge for her safety and turned it into a refuge. When the capital fell she was the only royal left who was still giving orders.", new Color(0.95f, 0.76f, 0.3f)) { Pitch = 1.42f, HasFlowingHair = true, HasFlowingSkirt = true, Greeting = "Stand up straight, champion. People are looking at you now. So am I." },
        new(CastId.Kessa, "kessa", "Kessa", "Champion of the forge clans", CastGroup.Companions, "Winner of the clans' summer games five years running. Loud, competitive, and the first to suggest arm wrestling. She says what the prize is.", new Color(0.92f, 0.36f, 0.2f)) { Pitch = 1.24f, Greeting = "You lift like you mean it. Good. Come and prove it before supper." },
        new(CastId.Oren, "oren", "Oren", "Ranger chieftain", CastGroup.Companions, "Chieftain of the treetop clans and descendant of Talwyn, the Founder's huntress. Caught three times by the lord of the Blightwood, and let go twice for the pleasure of catching him again.", new Color(0.42f, 0.68f, 0.32f)) { Pitch = 0.94f, Greeting = "You walk loudly. The forest forgives it. I am still deciding." },
        new(CastId.Sigrun, "sigrun", "Sigrun", "Beast tamer of the northern wall", CastGroup.Companions, "Warden of the wall in the Frostpeaks. When the ward went dark she stayed at her post alone for a season. She speaks little, means all of it, and is very good with animals.", new Color(0.55f, 0.78f, 0.95f)) { Pitch = 1.34f, Greeting = "Hold still and let her smell you. There. Now you may come closer to me as well." },
        new(CastId.Tiger, "tiger", "The White Tiger", "At Sigrun's side", CastGroup.Companions, "Raised by hand from a cub, and as high at the back as Sigrun's hip. When her mistress was frozen she stood guard over the ice.", new Color(0.75f, 0.86f, 0.96f)),
        new(CastId.Selvira, "selvira", "Selvira", "The banished sorceress", CastGroup.Companions, "Court mage of Highcrown until she read what the Founder had sealed. She was right about everything, warned nobody kindly, and is still angry.", new Color(0.66f, 0.34f, 0.95f)) { Pitch = 1.3f, Greeting = "All that power, and you use it to jump over things. Come here. Let me have a proper look." },
        new(CastId.Hespera, "hespera", "Hespera", "The poisoner", CastGroup.Companions, "Her own village tried to burn her as a poisoner, so she became a good one. She wants the whole forest, run properly, and is not sorry.", new Color(0.5f, 0.82f, 0.3f)) { Pitch = 1.38f, Greeting = "Do not touch the vials. Touching me is only slightly less dangerous." },
        new(CastId.Tamsin, "tamsin", "Tamsin", "River pirate captain", CastGroup.Companions, "For years she took a toll from anyone who floated. When the dikes broke she had the only fleet worth the name. She says she owes the dead nothing, and does not like being asked twice.", new Color(0.22f, 0.74f, 0.74f)) { Pitch = 1.32f, Greeting = "Careful, big man. I charge by the hour, and I have not said for what." },
        new(CastId.Lucian, "lucian", "Lucian", "The court duelist", CastGroup.Companions, "He joined a frozen queen's court for the parties and the promise of eternal youth, and left when she meant it. Vain, witty, and honest about being on whichever side is winning.", new Color(0.86f, 0.24f, 0.36f)) { Pitch = 1.06f, Greeting = "Do try to die in better light. I would hate to describe it badly." },
        new(CastId.Rusher, "rusher", "Chain Raider", "Minion of the Chain legion", CastGroup.DarkArmy, "Took the collar for a full belly and got a hook as well. Runs at whatever is nearest.", new Color(0.8f, 0.3f, 0.2f))
        {
            Pitch = 0.8f
        },
        new(CastId.Bearer, "bearer", "Chain Bulwark", "Shield bearer of the Chain legion", CastGroup.DarkArmy, "A cellar door with a man behind it. Light blows ring off it. Heavy ones do not.", new Color(0.7f, 0.42f, 0.22f))
        {
            Pitch = 0.7f
        },
        new(CastId.Thrower, "thrower", "Chain Hurler", "Hook thrower of the Chain legion", CastGroup.DarkArmy, "Keeps his distance and a belt full of hooks. Fetching them back is somebody else's work.", new Color(0.76f, 0.5f, 0.3f))
        {
            Pitch = 0.92f
        },
        new(CastId.Headsman, "headsman", "Iron Headsman", "Elite of the Chain legion", CastGroup.DarkArmy, "A head over the tallest man and twice as wide, with nothing to see in his helm but the fire behind the slit. The legion sends him where somebody has to die.", new Color(0.86f, 0.32f, 0.16f))
        {
            Pitch = 0.55f
        }
    ];

    /// <inheritdoc />
    public CastMember this[CastId id] => index[id];
}
