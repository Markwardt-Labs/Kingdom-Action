namespace Markwardt.KingdomAction;

/// <summary>What is known about clips by their names, whoever performs them.</summary>
internal sealed class ClipBook
{
    private readonly HashSet<string> loops =
    [
        "Idle", "Ready", "Walk", "Run", "Sprint", "Talk", "Block", "Airborne", "Hang", "Sit", "SitTalk", "Kneel", "Stand", "Lie", "Sleep", "Rally", "Push", "Back", "Rest", "Struggle", "Crouch", "FoldArms", "Prowl", "Shamble", "Guard", "Vigil", "Plead", "Lift", "Cower", "Dead", "Hurt", "Limp", "Dying", "Lifted", "Plunge", "GuardWalk", "Stagger", "Hold", "Forge", "Pet", "Reach", "Overrun"
    ];
    private readonly Dictionary<string, string> titles = new()
    {
        ["Hit"] = "Struck",
        ["Die"] = "Fall",
        ["Airborne"] = "In the air",
        ["Light1"] = "Light attack 1",
        ["Light2"] = "Light attack 2",
        ["Light3"] = "Light attack 3",
        ["Heavy1"] = "Heavy attack",
        ["Heavy2"] = "Heavy finisher",
        ["BlockHit"] = "Blow on the guard",
        ["AirLight"] = "Attack in the air",
        ["HitHead"] = "Struck on the head",
        ["Knocked"] = "Knocked down",
        ["BlockDown"] = "Guard broken",
        ["GuardBroken"] = "Shield knocked aside",
        ["No"] = "Shake the head",
        ["Yes"] = "Nod",
        ["HitA"] = "Struck 1",
        ["HitB"] = "Struck 2",
        ["DieA"] = "Fall 1",
        ["DieB"] = "Fall 2",
        ["DieC"] = "Fall 3",
        ["GuardWalk"] = "Walk behind the shield",
        ["GuardHit"] = "Blow on the shield",
        ["Hands"] = "Look at his hands",
        ["Heave"] = "Heave the beam",
        ["Plant"] = "Plant the sword",
        ["Plunge"] = "Plunge",
        ["PlungeLand"] = "Plunge and land",
        ["Seize"] = "Take the relic",
        ["Pet"] = "Pet the tiger",
        ["Hook"] = "Swing the hook",
        ["Rake"] = "Rake with the hook"
    };

    /// <summary>Whether the end of a clip runs into its beginning.</summary>
    /// <param name="name">The clip.</param>
    /// <returns>Whether it does.</returns>
    public bool IsLoop(string name)
        => loops.Contains(name);

    /// <summary>Names a clip for the player.</summary>
    /// <param name="name">The clip.</param>
    /// <returns>Its title, with spaces between its words.</returns>
    public string Title(string name)
    {
        if (titles.TryGetValue(name, out string? title))
        {
            return title;
        }

        StringBuilder words = new();

        foreach (char letter in name)
        {
            bool isWord = words.Length > 0 && (char.IsUpper(letter) || (char.IsDigit(letter) && !char.IsDigit(words[^1])));
            words.Append(isWord ? " " : "").Append(isWord ? char.ToLowerInvariant(letter) : letter);
        }

        return words.ToString();
    }
}
