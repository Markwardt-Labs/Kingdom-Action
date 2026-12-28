namespace Markwardt.KingdomAction;

/// <summary>Breaks a text into lines that fit a width. The lines are found from the whole text, so that nothing jumps while it is written out letter by letter.</summary>
/// <param name="font">The typeface.</param>
/// <param name="size">The height of its letters.</param>
/// <param name="width">The width there is.</param>
internal sealed class TextFlow(Font font, int size, float width)
{
    /// <summary>Gets the lines of a text.</summary>
    /// <param name="text">The text.</param>
    /// <returns>Its lines.</returns>
    public IReadOnlyList<string> Break(string text)
    {
        // Lines of about the same length look better than a full one with a single word below it.
        float whole = WidthOf(text);
        int count = Math.Max(1, (int)MathF.Ceiling(whole / width));
        return Fit(text, MathF.Min(width, (whole / count * 1.12f) + (size * 2)));
    }

    /// <summary>Measures a text.</summary>
    /// <param name="text">The text.</param>
    /// <returns>How wide it is on one line.</returns>
    public float WidthOf(string text)
        => font.GetStringSize(text, HorizontalAlignment.Left, -1, size).X;

    private List<string> Fit(string text, float wide)
    {
        List<string> lines = [];
        string line = "";

        foreach (string word in text.Split(' '))
        {
            string longer = line.Length == 0 ? word : $"{line} {word}";

            if (line.Length > 0 && WidthOf(longer) > wide)
            {
                lines.Add(line);
                line = word;
            }
            else
            {
                line = longer;
            }
        }

        lines.Add(line);
        return lines;
    }
}
