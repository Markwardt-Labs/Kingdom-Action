namespace Markwardt.KingdomAction;

/// <summary>What a name may be.</summary>
internal sealed class CampaignRules
{
    /// <summary>The longest name.</summary>
    public int LongestName { get; } = 16;

    /// <summary>Makes a name out of what was typed: letters, digits, spaces, hyphens and apostrophes, without spaces at its ends or two in a row.</summary>
    /// <param name="typed">What was typed.</param>
    /// <returns>The name, which may be empty.</returns>
    public string Clean(string typed)
    {
        StringBuilder name = new();

        foreach (char letter in typed.Normalize(NormalizationForm.FormC))
        {
            bool isSpace = letter is ' ' or '\t';
            bool isGood = char.IsLetterOrDigit(letter) || letter is '\'' or '-';

            if ((isGood || (isSpace && name.Length > 0 && name[^1] != ' ')) && name.Length < LongestName)
            {
                name.Append(isSpace ? ' ' : letter);
            }
        }

        return name.ToString().TrimEnd();
    }
}
