namespace Markwardt.KingdomAction;

/// <summary>Letters to pick with a gamepad, for those who have no keyboard at hand.</summary>
internal sealed partial class LetterBoard : SheetPanel
{
    /// <summary>Builds the board.</summary>
    /// <param name="kit">Everything the screens share.</param>
    /// <param name="name">What is written at first.</param>
    /// <param name="written">What to do with what was written.</param>
    /// <param name="left">What to do when the player goes back.</param>
    public LetterBoard(GameKit kit, string name, Action<string> written, Action left)
        : base(kit, "What Is He Called?", left, 860)
    {
        text = name;
        word = kit.Bench.Heading(name, 44);
        word.HorizontalAlignment = HorizontalAlignment.Center;
        word.CustomMinimumSize = new Vector2(0, 64);
        Body.AddChild(word);

        foreach (string line in new[] { "ABCDEFGHI", "JKLMNOPQR", "STUVWXYZ'", "- " })
        {
            HBoxContainer row = new() { Alignment = BoxContainer.AlignmentMode.Center };
            row.AddThemeConstantOverride("separation", 8);
            Body.AddChild(row);

            foreach (char letter in line)
            {
                Button plate = kit.Bench.Plate(letter == ' ' ? "Space" : letter.ToString(), () => Add(letter), letter == ' ' ? 180 : 82);
                row.AddChild(plate);
                first ??= plate;
            }

            if (line == "- ")
            {
                row.AddChild(kit.Bench.Plate("Erase", Erase, 180));
                row.AddChild(kit.Bench.Plate("Done", () => written(rules.Clean(text)), 180));
            }
        }

        Show();
    }

    private readonly CampaignRules rules = new();
    private readonly Label word;
    private readonly Button? first;
    private string text;

    /// <inheritdoc />
    public override void _Ready()
        => first?.GrabFocus();

    // The first letter of a word is a large one, the others are small.
    private void Add(char letter)
    {
        bool isFirst = text.Length == 0 || text[^1] is ' ' or '-';

        if (text.Length < rules.LongestName)
        {
            text += isFirst ? letter : char.ToLowerInvariant(letter);
            Show();
        }
    }

    private void Erase()
    {
        text = text.Length > 0 ? text[..^1] : text;
        Show();
    }

    private new void Show()
        => word.Text = $"{text}_";
}
