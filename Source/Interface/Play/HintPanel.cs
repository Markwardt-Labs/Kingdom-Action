namespace Markwardt.MaximumMight;

/// <summary>Explains the controls when they are needed, and says what can be done with something nearby.</summary>
/// <param name="kit">Everything the screens share.</param>
/// <param name="world">The world.</param>
internal sealed partial class HintPanel(GameKit kit, World world) : Control
{
    private readonly KeyCap cap = new(kit.Ui);
    private (StringName[] Keys, string What)? hint;
    private (StringName[] Keys, string What)? before;
    private (Vector3 Place, string What)? prompt;
    private (Vector3 Place, string What)? promptBefore;
    private float hinted;
    private float prompted;
    private float raised;
    private float clock;
    private float flash;

    /// <summary>Whether anything may be seen.</summary>
    public bool IsOn { get; set; } = true;

    /// <summary>What is explained now, or null.</summary>
    public string? Explained => hint?.What;

    /// <summary>Whether an explanation is still to be seen.</summary>
    public bool IsSeen => hinted > 0;

    /// <summary>What can be done here, or null.</summary>
    public string? Offered => prompt?.What;

    /// <summary>Where it says what can be done here, or null when that is not in the picture. It stands at the thing itself, but above the hero where he is before it.</summary>
    public Rect2? Seat { get; private set; }

    private float PromptTall => 34 * kit.Settings.TextSize;

    private int PromptSize => SizeOf(23);

    /// <summary>Explains something.</summary>
    /// <param name="what">What the keys do.</param>
    /// <param name="keys">The actions they belong to.</param>
    public void Explain(string what, params StringName[] keys)
    {
        if (hint?.What != what)
        {
            hint = (keys, what);
            before = hint;
            hinted = 0;
            flash = 1;

            if (kit.Settings.HasHints)
            {
                kit.Sounds.Play(Noise.UiOpen, -8);
            }
        }
    }

    /// <summary>Stops explaining.</summary>
    public void Hush()
        => hint = null;

    /// <summary>Says what can be done with something.</summary>
    /// <param name="place">Where it is.</param>
    /// <param name="what">What can be done.</param>
    public void Offer(Vector3 place, string what)
    {
        if (prompt?.What != what)
        {
            prompted = 0;
        }

        prompt = (place, what);
        promptBefore = prompt;
    }

    /// <summary>Has nothing to do here any more.</summary>
    public void Withdraw()
        => prompt = null;

    /// <summary>Lets time pass.</summary>
    /// <param name="delta">The seconds.</param>
    public void Advance(float delta)
    {
        clock += delta;
        flash = MathF.Max(0, flash - (delta * 1.4f));
        hinted = Mathf.MoveToward(hinted, IsOn && kit.Settings.HasHints && hint is not null ? 1 : 0, delta * 5);
        Place(prompted > 0 ? 1 - MathF.Exp(-10 * delta) : 1);
        prompted = Mathf.MoveToward(prompted, IsOn && prompt is not null ? 1 : 0, delta * 6);
        QueueRedraw();
    }

    /// <summary>What is drawn for some actions: a stick that stands for several of them once, and a key that is to be pressed twice as often as that.</summary>
    /// <param name="keys">The actions.</param>
    /// <returns>The names on the caps, in turn.</returns>
    public IEnumerable<string> Caps(params StringName[] keys)
        => keys.Where((key, index) => !keys.Take(index).Any(other => other != key && CapOf(other) == CapOf(key))).Select(CapOf);

    /// <inheritdoc />
    public override void _Ready()
        => MouseFilter = MouseFilterEnum.Ignore;

    /// <inheritdoc />
    public override void _Draw()
    {
        if (hinted > 0 && before is { } explained)
        {
            Row(new Vector2(Size.X * 0.5f, Size.Y - 128 + ((1 - hinted) * 16)), explained.Keys, explained.What, 40 * kit.Settings.TextSize, SizeOf(27), hinted, 0.35f + (flash * 0.5f));
        }

        if (prompted > 0 && promptBefore is { } offered && Seat is { } seat)
        {
            Row(seat.GetCenter() + new Vector2(0, MathF.Sin(clock * 3) * 3), [kit.Keys.Act], offered.What, PromptTall, PromptSize, prompted, 0.35f);
        }
    }

    // Goes a share of the way to where the offer is to stand now, so that it does not jump when he steps before the thing.
    private void Place(float share)
    {
        Camera3D lens = world.Camera;

        if (promptBefore is not { } offered || lens.IsPositionBehind(offered.Place))
        {
            Seat = null;
            return;
        }

        Vector2 at = lens.UnprojectPosition(offered.Place).Clamp(new Vector2(160, 110), Size - new Vector2(160, 170));
        Vector2 size = new(WidthOf([.. Caps(kit.Keys.Act)], offered.What, PromptTall, PromptSize) + 20, HeightOf(PromptTall));
        Hero hero = world.Hero;
        float over = 0;

        if (!lens.IsPositionBehind(hero.GlobalPosition) && !lens.IsPositionBehind(hero.Figure.HeadPlace))
        {
            Vector2 feet = lens.UnprojectPosition(hero.GlobalPosition);
            Vector2 crown = lens.UnprojectPosition(hero.Figure.HeadPlace + new Vector3(0, hero.Figure.Height * 0.14f, 0));
            float wide = MathF.Abs(feet.Y - crown.Y) * 0.4f;
            Rect2 body = new(crown.X - (wide * 0.5f), crown.Y, wide, MathF.Max(feet.Y - crown.Y, 1));
            over = body.Intersects(new Rect2(at - (size * 0.5f), size)) ? at.Y + (size.Y * 0.5f) + 8 - crown.Y : 0;
        }

        raised = Mathf.Lerp(raised, over, share);
        at.Y = MathF.Max(at.Y - raised, 110);
        Seat = new Rect2(at - (size * 0.5f), size);
    }

    private int SizeOf(float letters)
        => (int)MathF.Round(letters * kit.Settings.TextSize);

    private float HeightOf(float tall)
        => tall + 26;

    private float WidthOf(string[] names, string what, float tall, int size)
        => names.Sum(name => cap.WidthOf(name, tall) + (tall * 0.2f)) + (tall * 0.4f) + kit.Ui.Bold.GetStringSize(what, HorizontalAlignment.Left, -1, size).X;

    private string CapOf(StringName key)
        => InputMap.HasAction(key) ? kit.Keys.Cap(key) : key.ToString();

    // Keys and what they do, on a dark strip that fades out at its ends.
    private void Row(Vector2 middle, StringName[] keys, string what, float tall, int size, float alpha, float glow)
    {
        float gap = tall * 0.2f;
        string[] names = [.. Caps(keys)];
        float wide = WidthOf(names, what, tall, size);
        float half = HeightOf(tall) * 0.5f;
        Color dark = new(0.03f, 0.015f, 0.02f, 0.8f * alpha);
        Color none = dark with { A = 0 };
        Color ember = kit.Ui.Ember with { A = glow * alpha };
        float left = middle.X - (wide * 0.5f);
        float right = middle.X + (wide * 0.5f);

        foreach ((float from, float to, Color near, Color far, Color lineNear, Color lineFar) in new[] { (left - 110, left - 10, none, dark, ember with { A = 0 }, ember), (left - 10, right + 10, dark, dark, ember, ember), (right + 10, right + 110, dark, none, ember, ember with { A = 0 }) })
        {
            DrawPolygon([new(from, middle.Y - half), new(to, middle.Y - half), new(to, middle.Y + half), new(from, middle.Y + half)], [near, far, far, near]);
            DrawPolygon([new(from, middle.Y - half), new(to, middle.Y - half), new(to, middle.Y - half + 2), new(from, middle.Y - half + 2)], [lineNear, lineFar, lineFar, lineNear]);
            DrawPolygon([new(from, middle.Y + half - 2), new(to, middle.Y + half - 2), new(to, middle.Y + half), new(from, middle.Y + half)], [lineNear, lineFar, lineFar, lineNear]);
        }

        float at = left;

        foreach (string name in names)
        {
            at += cap.Draw(this, new Vector2(at, middle.Y - (tall * 0.5f)), name, tall, kit.Keys.IsPad, alpha) + gap;
        }

        kit.Ui.Write(this, kit.Ui.Bold, new Vector2(at + (gap * 2), middle.Y + (size * 0.33f)), what, size, kit.Ui.Bone with { A = alpha });
    }
}
