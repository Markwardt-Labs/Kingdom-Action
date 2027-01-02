namespace Markwardt.MaximumMight;

/// <summary>Something that somebody says, as it is written out and gone again.</summary>
internal sealed class Bubble
{
    /// <summary>Begins to say something.</summary>
    /// <param name="who">Who says it.</param>
    /// <param name="name">What they are called.</param>
    /// <param name="text">What they say.</param>
    /// <param name="shape">How it is drawn.</param>
    /// <param name="letters">How many letters are written in a second.</param>
    /// <param name="ui">The fonts and colors.</param>
    /// <param name="scale">How much larger than usual all of it is.</param>
    public Bubble(Actor who, string name, string text, BubbleShape shape, float letters, IUiKit ui, float scale = 1)
    {
        Who = who;
        Name = name;
        Shape = shape;
        speed = letters;
        Font = shape == BubbleShape.Shout ? ui.Bold : ui.Text;
        float size = shape switch
        {
            BubbleShape.Remark => 22,
            BubbleShape.Shout => 31,
            _ => 27
        };
        TextSize = (int)MathF.Round(size * scale);
        TextFlow flow = new(Font, TextSize, (shape == BubbleShape.Remark ? 330 : 460) * scale);
        Lines = flow.Break(text);
        length = Lines.Sum(line => line.Length);
        Leading = TextSize * 1.18f;
        Vector2 margin = (shape == BubbleShape.Remark ? new Vector2(20, 14) : new Vector2(30, 20)) * scale;
        float wide = MathF.Max(Lines.Max(flow.WidthOf), (shape == BubbleShape.Remark ? 120 : 90) * scale);

        // The plate with the name lies within the bubble, or a long name would leave the picture beside a short word.
        NameSize = (int)MathF.Round((shape == BubbleShape.Remark ? 15 : 21) * scale);
        float named = shape == BubbleShape.Thought ? 0 : ui.Title.GetStringSize(name, HorizontalAlignment.Left, -1, NameSize).X + (NameSize * 1.4f) + 40;
        Size = new Vector2(MathF.Max(wide + (margin.X * 2), named), (Lines.Count * Leading) - (TextSize * 0.1f) + (margin.Y * 2));
        Inset = margin;
        rest = 0.9f + (length * (shape == BubbleShape.Remark ? 0.034f : 0.045f));
    }

    private readonly float speed;
    private readonly int length;
    private readonly float breath = 48;
    private readonly float cry = 1.1f;
    private float rest;
    private float voiced;
    private float said;
    private float age;

    /// <summary>Who says it.</summary>
    public Actor Who { get; }

    /// <summary>What they are called.</summary>
    public string Name { get; }

    /// <summary>How it is drawn.</summary>
    public BubbleShape Shape { get; }

    /// <summary>The typeface.</summary>
    public Font Font { get; }

    /// <summary>The size of the letters.</summary>
    public int TextSize { get; }

    /// <summary>The size of the letters of the name.</summary>
    public int NameSize { get; }

    /// <summary>The height of a line.</summary>
    public float Leading { get; }

    /// <summary>The lines.</summary>
    public IReadOnlyList<string> Lines { get; }

    /// <summary>How large the bubble is.</summary>
    public Vector2 Size { get; }

    /// <summary>The room around the words.</summary>
    public Vector2 Inset { get; }

    /// <summary>Finds its place.</summary>
    public BubbleSeat Seat { get; } = new();

    /// <summary>How many letters are written.</summary>
    public float Shown { get; private set; }

    /// <summary>How much of it is to be seen.</summary>
    public float Alpha { get; private set; }

    /// <summary>Whether all of it is written.</summary>
    public bool IsWritten => Shown >= length;

    /// <summary>Whether all of it has been said, which takes longer than writing it where it is written at once.</summary>
    public bool IsSaid => IsOver || said >= length;

    /// <summary>Whether it is being shouted, which takes long enough for a face to show it, however short it is.</summary>
    public bool IsShouted => Shape == BubbleShape.Shout && !IsOver && (!IsSaid || age < cry);

    /// <summary>Whether it has been read, or gone on from.</summary>
    public bool IsOver { get; private set; }

    /// <summary>Whether it can be forgotten.</summary>
    public bool IsGone => IsOver && Alpha <= 0;

    /// <summary>Whether a letter has just been written that is to be heard.</summary>
    public bool HasVoice { get; private set; }

    /// <summary>Writes the rest at once, or goes on when it is written already.</summary>
    public void Hasten()
    {
        if (IsWritten)
        {
            IsOver = true;
        }
        else
        {
            Shown = length;
            said = length;
        }
    }

    /// <summary>Ends it.</summary>
    public void End()
        => IsOver = true;

    /// <summary>Lets time pass.</summary>
    /// <param name="delta">The seconds.</param>
    public void Advance(float delta)
    {
        Alpha = Mathf.MoveToward(Alpha, IsOver ? 0 : 1, delta * (IsOver ? 7 : 8));
        HasVoice = false;

        if (IsOver)
        {
            return;
        }

        age += delta;
        said += MathF.Min(speed, breath) * delta;

        if (!IsWritten)
        {
            Shown = MathF.Min(length, Shown + (speed * delta));
            HasVoice = Shown - voiced >= MathF.Max(3.5f, speed / 14); // Faster than this it is a rattle.
            voiced = HasVoice ? Shown : voiced;
        }
        else
        {
            rest -= delta;
            IsOver = rest <= 0;
        }
    }
}
