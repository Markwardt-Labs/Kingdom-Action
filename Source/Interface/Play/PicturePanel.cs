namespace Markwardt.MaximumMight;

/// <summary>Shows painted pictures with a text below them, one after the other.</summary>
/// <param name="kit">Everything the screens share.</param>
internal sealed partial class PicturePanel(GameKit kit) : Control
{
    private readonly float fade = 1.3f;
    private readonly List<(Vector2 Place, float Speed, float Size, float Turn)> embers = [.. Enumerable.Range(0, 46).Select(_ => (new Vector2(Random.Shared.NextSingle(), Random.Shared.NextSingle()), 0.03f + (Random.Shared.NextSingle() * 0.07f), 1 + (Random.Shared.NextSingle() * 2.6f), Random.Shared.NextSingle() * 6))];
    private Picture? now;
    private Picture? before;
    private float age;
    private float left;
    private float clock;
    private float said;
    private IReadOnlyList<string> words = [];
    private float shown;

    /// <summary>How much of the picture is taken above and below by the bars of a scene.</summary>
    public float Bars { get; set; }

    /// <summary>Whether pictures are shown.</summary>
    public bool IsOn { get; private set; }

    /// <summary>Whether the picture has been looked at for long enough.</summary>
    public bool IsOver => now is null || left <= 0;

    /// <summary>Shows a picture.</summary>
    /// <param name="next">The picture.</param>
    /// <param name="seconds">For how long.</param>
    public void Show(Picture next, float seconds)
    {
        IsOn = true;
        before = now;
        now = next;
        age = 0;
        words = next.Lines;
        said = 0;
        left = seconds;
    }

    /// <summary>Says something else below the picture that is shown, while the eye goes on over it.</summary>
    /// <param name="lines">The lines.</param>
    /// <param name="seconds">For how long.</param>
    public void Speak(IReadOnlyList<string> lines, float seconds)
    {
        words = lines;
        said = 0;
        left = seconds;
    }

    /// <summary>Goes on to the next picture.</summary>
    public void Hasten()
        => left = said > fade ? 0 : left;

    /// <summary>Takes the pictures away.</summary>
    public void Leave()
    {
        IsOn = false;
        now = before = null;
    }

    /// <summary>Lets time pass.</summary>
    /// <param name="delta">The seconds.</param>
    public void Advance(float delta)
    {
        Visible = IsOn;

        if (IsOn)
        {
            clock += delta;
            age += delta;
            said += delta;
            left -= delta;
            shown = age;
            QueueRedraw();
        }
    }

    /// <inheritdoc />
    public override void _Ready()
        => MouseFilter = MouseFilterEnum.Ignore;

    /// <inheritdoc />
    public override void _Draw()
    {
        DrawRect(new Rect2(Vector2.Zero, Size), Colors.Black);

        if (now is not { } picture)
        {
            return;
        }

        float share = Mathf.SmoothStep(0, fade, age);

        if (before is { } last && share < 1)
        {
            Lay(last, last.Age + shown, 1);
        }

        picture.Age = age;
        Lay(picture, age, share);

        foreach ((Vector2 place, float speed, float size, float turn) in embers)
        {
            float rise = Mathf.PosMod(place.Y - (clock * speed), 1);
            Vector2 at = new((Mathf.PosMod(place.X + (clock * speed * 0.4f), 1) * Size.X) + (MathF.Sin((clock * 0.9f) + turn) * 24), rise * Size.Y);
            float alpha = MathF.Sin(rise * MathF.PI) * (0.5f + (0.5f * MathF.Sin((clock * 3) + turn))) * 0.8f;
            DrawCircle(at, size * 2.4f, new Color(1, 0.4f, 0.1f, alpha * 0.16f));
            DrawCircle(at, size, new Color(1, 0.62f, 0.25f, alpha));
        }

        Color dark = new(0.015f, 0.008f, 0.012f, 0.9f);
        Color none = dark with { A = 0 };
        float top = Size.Y * 0.62f;
        DrawPolygon([new(0, top), new(Size.X, top), new(Size.X, Size.Y * 0.86f), new(0, Size.Y * 0.86f)], [none, none, dark, dark]);
        DrawRect(new Rect2(0, Size.Y * 0.86f, Size.X, Size.Y * 0.14f), dark);
        float heard = Math.Clamp((said - 0.7f) * 1.3f, 0, 1) * Math.Clamp(left * 1.6f, 0, 1);

        for (int line = 0; line < words.Count; line++)
        {
            kit.Ui.Write(this, kit.Ui.Bold, new Vector2(0, (Size.Y * 0.835f) + ((line - ((words.Count - 1) * 0.5f)) * 41)), words[line], 32, kit.Ui.Bone with { A = heard }, HorizontalAlignment.Center, Size.X, 9);
        }
    }

    // The picture is larger than the screen, and the eye wanders slowly over it.
    private void Lay(Picture picture, float time, float alpha)
    {
        float share = Math.Clamp(time / picture.Span, 0, 1);
        share = Mathf.Lerp(share, share * share * (3 - (2 * share)), 0.6f);
        Vector2 whole = picture.Image.GetSize();
        Vector2 room = Size - new Vector2(0, Bars * 2);
        float cover = MathF.Max(room.X / whole.X, room.Y / whole.Y);
        Vector2 size = whole * cover * Mathf.Lerp(picture.From.Z, picture.To.Z, share);
        Vector2 at = new Vector2(Mathf.Lerp(picture.From.X, picture.To.X, share), Mathf.Lerp(picture.From.Y, picture.To.Y, share)) * (room - size);
        DrawTextureRect(picture.Image, new Rect2(at + new Vector2(0, Bars), size), false, new Color(1, 1, 1, alpha));
    }
}
