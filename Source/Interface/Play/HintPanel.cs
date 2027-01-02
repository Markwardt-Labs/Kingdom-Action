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
            Row(new Vector2(Size.X * 0.5f, Size.Y - 128 + ((1 - hinted) * 16)), explained.Keys, explained.What, 40, 27, hinted, 0.35f + (flash * 0.5f));
        }

        if (prompted > 0 && promptBefore is { } offered && !world.Camera.IsPositionBehind(offered.Place))
        {
            Vector2 at = world.Camera.UnprojectPosition(offered.Place).Clamp(new Vector2(160, 110), Size - new Vector2(160, 170));
            Row(at + new Vector2(0, MathF.Sin(clock * 3) * 3), [kit.Keys.Act], offered.What, 34, 23, prompted, 0.35f);
        }
    }

    private string CapOf(StringName key)
        => InputMap.HasAction(key) ? kit.Keys.Cap(key) : key.ToString();

    // Keys and what they do, on a dark strip that fades out at its ends.
    private void Row(Vector2 middle, StringName[] keys, string what, float tall, int size, float alpha, float glow)
    {
        float gap = tall * 0.2f;
        string[] names = [.. Caps(keys)];
        float caps = names.Sum(name => cap.WidthOf(name, tall) + gap);
        float words = kit.Ui.Bold.GetStringSize(what, HorizontalAlignment.Left, -1, size).X;
        float wide = caps + (gap * 2) + words;
        float half = (tall * 0.5f) + 13;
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
