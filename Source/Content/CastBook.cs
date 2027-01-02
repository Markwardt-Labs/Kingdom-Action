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
        new(CastId.Soldier, "soldier", "The Soldier", "Who he was", CastGroup.Hero, "An ordinary soldier from Highcrown, and one of the six who made it to the Founder's Vault. He's no captain and no hero, and his sword is the same cheap one everybody else got.", new Color(0.72f, 0.6f, 0.42f))
        {
            Shared = ["Walk", "Run", "Block", "Hit", "Die", "Kneel"]
        },
        new(CastId.Champion, "champion", "The Champion", "Who he became", CastGroup.Hero, "When he was about to die, the relic poured nine hundred years of power into him. Now he breaks down doors with his shoulder, and his sword looks small. His shirt didn't survive.", new Color(0.62f, 0.36f, 0.95f))
        {
            Pitch = 0.86f,
            ArmGirth = 1.3f,
            TrunkGirth = 0.85f,
            HairSheen = 0.3f,
            HairRelief = 1,
            Shared = ["Walk", "Run", "Sprint", "Light1", "Light2", "Light3", "Roll", "Leap", "Airborne", "Land", "Climb", "Hit", "Die"]
        },
        new(CastId.Fenn, "fenn", "Ser Aldous Fenn", "Knight of Highcrown", CastGroup.Squad, "The best knight Highcrown has left. Calm, kind, and the one everybody looks to when things go wrong. He leads the mission to the Founder's Vault.", new Color(0.36f, 0.5f, 0.82f))
        {
            Pitch = 0.88f,
            LegGirth = 1.5f,
            TrunkGirth = 1.15f,
            HasCloak = true,
            HairSheen = 0.6f,
            HairRelief = 0.7f
        },
        new(CastId.Hob, "hob", "Hob", "Spearman without a spear", CastGroup.Squad, "Tall, skinny, and talks when he's nervous. He's been nervous since spring, but he hasn't run away yet.", new Color(0.5f, 0.68f, 0.4f))
        {
            Pitch = 1.12f
        },
        new(CastId.Wat, "wat", "Old Wat", "Has seen every year of the war", CastGroup.Squad, "A gruff old veteran with one ear missing. He's outlived three captains, and all three still owed him money.", new Color(0.62f, 0.62f, 0.64f))
        {
            Pitch = 0.92f
        },
        new(CastId.Jory, "jory", "Jory", "The older twin, by an hour", CastGroup.Squad, "Tam's older brother by one hour, and he never lets him forget it. He does the talking for both of them.", new Color(0.86f, 0.55f, 0.28f))
        {
            Shared = ["Hit"]
        },
        new(CastId.Tam, "tam", "Tam", "The younger twin", CastGroup.Squad, "Quieter than his brother and a little stronger. The two of them have never spent a day apart.", new Color(0.82f, 0.42f, 0.3f))
        {
            Pitch = 0.97f
        },
        new(CastId.Hadric, "hadric", "Hadric", "The smith", CastGroup.Companions, "Born to the forge clans. He once had a partner he won't talk about. He sold weapons to anyone who paid, until the enemy burned down his shop. Now he goes where the work is, and he admits he likes the hero.", new Color(0.86f, 0.5f, 0.24f)) { Pitch = 0.84f, LegGirth = 1.6f, TrunkGirth = 1.15f, Greeting = "Careful with that, it's not finished yet. Good to see you, though." },
        new(CastId.Aurelia, "aurelia", "Aurelia", "The princess", CastGroup.Companions, "King Osric's daughter. She was sent to a hunting lodge to keep her safe, and turned it into a refuge instead. When the capital fell, she was the only royal still giving orders.", new Color(0.95f, 0.76f, 0.3f)) { Pitch = 1.42f, HasFlowingHair = true, HasFlowingSkirt = true, Greeting = "Stand up straight, champion. Everyone's looking at you. Including me." },
        new(CastId.Kessa, "kessa", "Kessa", "Champion of the forge clans", CastGroup.Companions, "She's won the clans' summer games five years in a row. Loud, competitive, and always the first to suggest arm wrestling. She also decides what the prize is.", new Color(0.92f, 0.36f, 0.2f)) { Pitch = 1.24f, HasFlowingHair = true, Greeting = "There you are! Arm wrestling, you and me, before supper. I won't go easy on you." },
        new(CastId.Oren, "oren", "Oren", "Ranger chieftain", CastGroup.Companions, "Leader of the clans who live in the treetops, and a descendant of Talwyn, the Founder's huntress. The lord of the Blightwood has caught him three times, and twice let him go just to hunt him again.", new Color(0.42f, 0.68f, 0.32f)) { Pitch = 0.94f, Greeting = "I heard you coming a mile away. We really need to work on that." },
        new(CastId.Sigrun, "sigrun", "Sigrun", "Beast tamer of the northern wall", CastGroup.Companions, "Warden of the wall in the Frostpeaks. When its magic failed, she stayed at her post alone for a whole season. She doesn't say much, but she means it. Very good with animals.", new Color(0.55f, 0.78f, 0.95f)) { Pitch = 1.34f, HasFlowingHair = true, Greeting = "Hold still and let her smell you. Good. She likes you. So do I." },
        new(CastId.Tiger, "tiger", "The White Tiger", "At Sigrun's side", CastGroup.Companions, "Sigrun raised her by hand from a cub, and now she stands as high as Sigrun's hip. When Sigrun was frozen, the tiger guarded the ice.", new Color(0.75f, 0.86f, 0.96f)),
        new(CastId.Selvira, "selvira", "Selvira", "The banished sorceress", CastGroup.Companions, "Court mage of Highcrown, until she found out what the Founder had locked away. She tried to warn everyone, and they banished her for it. She was right, and she's still angry.", new Color(0.66f, 0.34f, 0.95f)) { Pitch = 1.3f, HasFlowingHair = true, HairSheen = 0.55f, HasFlowingSkirt = true, Greeting = "So you're the one with all that power. Come closer. Let me have a proper look at you." },
        new(CastId.Hespera, "hespera", "Hespera", "The poisoner", CastGroup.Companions, "Her own village tried to burn her as a poisoner, so she became one. She wants to rule the whole forest, and she isn't sorry about it.", new Color(0.5f, 0.82f, 0.3f)) { Pitch = 1.38f, HasFlowingHair = true, HasFlowingSkirt = true, Greeting = "Don't touch the bottles, they're poison. I'm a little safer. Not much." },
        new(CastId.Tamsin, "tamsin", "Tamsin", "River pirate captain", CastGroup.Companions, "For years she charged every boat on the river a toll. When the dikes broke, she had the only real fleet left. She says she owes the dead nothing, and she doesn't like being asked twice.", new Color(0.22f, 0.74f, 0.74f)) { Pitch = 1.32f, HasFlowingHair = true, HairSheen = 0.2f, Greeting = "Careful, big man. My help isn't cheap. For you, I might make an exception." },
        new(CastId.Lucian, "lucian", "Lucian", "The court duelist", CastGroup.Companions, "He joined a frozen queen's court for the parties and the promise of eternal youth. Then he found out what it meant, and left. Vain, witty, and honest about always picking the winning side.", new Color(0.86f, 0.24f, 0.36f)) { Pitch = 1.06f, Greeting = "Oh good, you're alive. The others are terrible company." },
        new(CastId.Rusher, "rusher", "Chain Raider", "Minion of the Chain legion", CastGroup.DarkArmy, "He joined the Chain legion for the free meals, and got a collar and a hook along with them. Runs at whatever is closest.", new Color(0.8f, 0.3f, 0.2f))
        {
            Pitch = 0.8f
        },
        new(CastId.Bearer, "bearer", "Chain Bulwark", "Shield bearer of the Chain legion", CastGroup.DarkArmy, "A big man behind a shield the size of a door. Light attacks bounce off it. Heavy attacks don't.", new Color(0.7f, 0.42f, 0.22f))
        {
            Pitch = 0.7f
        },
        new(CastId.Thrower, "thrower", "Chain Hurler", "Hook thrower of the Chain legion", CastGroup.DarkArmy, "Stays back and throws hooks at you. He carries a whole belt of them, so don't wait for him to run out.", new Color(0.76f, 0.5f, 0.3f))
        {
            Pitch = 0.92f
        },
        new(CastId.Headsman, "headsman", "Iron Headsman", "Elite of the Chain legion", CastGroup.DarkArmy, "A head taller than any man, and twice as wide. All you can see inside his helmet is fire. The legion sends him when it wants somebody dead.", new Color(0.86f, 0.32f, 0.16f))
        {
            Pitch = 0.55f
        }
    ];

    /// <inheritdoc />
    public CastMember this[CastId id] => index[id];
}
