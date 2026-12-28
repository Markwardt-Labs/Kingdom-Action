namespace Markwardt.KingdomAction;

/// <summary>A question that is answered with yes or no.</summary>
internal sealed partial class AskPanel : SheetPanel
{
    /// <summary>Asks.</summary>
    /// <param name="kit">Everything the screens share.</param>
    /// <param name="heading">What it is about.</param>
    /// <param name="question">The question.</param>
    /// <param name="yes">What the plate that agrees says.</param>
    /// <param name="agreed">What to do when the player agrees.</param>
    /// <param name="left">What to do when the player does not.</param>
    public AskPanel(GameKit kit, string heading, string question, string yes, Action agreed, Action left)
        : base(kit, heading, left, 620)
    {
        Label words = kit.Bench.Passage(question, 600, 24);
        words.HorizontalAlignment = HorizontalAlignment.Center;
        Body.AddChild(words);
        HBoxContainer row = new() { Alignment = BoxContainer.AlignmentMode.Center };
        row.AddThemeConstantOverride("separation", 24);
        Body.AddChild(row);
        no = kit.Bench.Plate("No", left);
        row.AddChild(kit.Bench.Plate(yes, agreed, 240));
        row.AddChild(no);
    }

    private readonly Button no;

    /// <inheritdoc />
    public override void _Ready()
        => no.GrabFocus();
}
