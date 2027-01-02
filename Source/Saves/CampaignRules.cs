namespace Markwardt.MaximumMight;

/// <summary>What a name may be.</summary>
internal sealed class CampaignRules
{
    /// <summary>The longest name.</summary>
    public int LongestName { get; } = 16;

    /// <summary>Makes a name out of what was typed: letters with their marks, digits, spaces, hyphens and apostrophes, without spaces at its ends or two in a row.</summary>
    /// <param name="typed">What was typed.</param>
    /// <returns>The name, which may be empty.</returns>
    public string Clean(string typed)
    {
        StringBuilder name = new();

        // Code points that stand for no character at all cannot be normalized.
        string known = string.Concat(typed.EnumerateRunes().Where(rune => (rune.Value & 0xFFFE) != 0xFFFE && rune.Value is < 0xFDD0 or > 0xFDEF));

        foreach (char letter in known.Normalize(NormalizationForm.FormC))
        {
            bool isSpace = letter is ' ' or '\t';

            // In some scripts a vowel is a mark on the letter before it.
            bool isMark = name.Length > 0 && char.GetUnicodeCategory(letter) is UnicodeCategory.NonSpacingMark or UnicodeCategory.SpacingCombiningMark;
            bool isGood = char.IsLetterOrDigit(letter) || isMark || letter is '\'' or '-';

            if ((isGood || (isSpace && name.Length > 0 && name[^1] != ' ')) && name.Length < LongestName)
            {
                name.Append(isSpace ? ' ' : letter);
            }
        }

        return name.ToString().TrimEnd();
    }
}
