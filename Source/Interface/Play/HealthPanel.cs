namespace Markwardt.MaximumMight;

/// <summary>The health of the hero, in an iron frame that hangs on two chains, headed by a skull. It goes away while nothing happens.</summary>
/// <param name="kit">Everything the screens share.</param>
/// <param name="hero">The hero.</param>
internal sealed partial class HealthPanel(GameKit kit, Hero hero) : Control
{
    private float shown = 1;
    private float trail = 1;
    private float trailRest;
    private float seen;
    private float quiet;
    private float jolt;
    private float clock;
    private float last = 1;

    /// <summary>Whether it may be seen at all.</summary>
    public bool IsOn { get; set; } = true;

    /// <summary>Lets it be seen for a while.</summary>
    public void Remind()
        => quiet = 0;

    /// <summary>Lets time pass.</summary>
    /// <param name="delta">The seconds.</param>
    public void Advance(float delta)
    {
        clock += delta;
        float health = Math.Clamp(hero.Health / hero.MaxHealth, 0, 1);

        if (health < last - 0.001f)
        {
            jolt = 1;
            trailRest = 0.45f;
        }

        if (MathF.Abs(health - last) > 0.001f || hero.IsAlert || health < 0.35f)
        {
            quiet = 0;
        }

        last = health;
        jolt = MathF.Max(0, jolt - (delta * 3));
        shown = Mathf.Lerp(shown, health, 1 - MathF.Exp(-16 * delta));
        trailRest -= delta;
        trail = trail < shown ? shown : trailRest > 0 ? trail : Mathf.MoveToward(trail, shown, delta * 0.55f);
        quiet += delta;
        seen = Mathf.MoveToward(seen, IsOn && quiet < 5 ? 1 : 0, delta * (IsOn ? 2.4f : 5));
        QueueRedraw();
    }

    /// <inheritdoc />
    public override void _Ready()
    {
        MouseFilter = MouseFilterEnum.Ignore;
        TextureFilter = TextureFilterEnum.LinearWithMipmaps;
    }

    /// <inheritdoc />
    public override void _Draw()
    {
        if (seen <= 0)
        {
            return;
        }

        float ease = seen * seen * (3 - (2 * seen));
        float swing = MathF.Sin(clock * 34) * jolt * 0.018f;
        Vector2 size = new(420, 52.5f);
        Vector2 at = new(46, 46 - ((1 - ease) * 120));
        Color white = Colors.White with { A = ease };

        // The chains hang from above the picture, link by link, every second one seen from its edge.
        foreach (float x in new[] { 62f, size.X - 62 })
        {
            for (int link = 0; link < 7; link++)
            {
                float y = at.Y + 6 - ((link + 1) * 15);

                if (y > -22)
                {
                    float wide = link % 2 == 0 ? 15 : 6;
                    DrawTextureRect(kit.Ui.Frame("Link"), new Rect2(at.X + x - (wide * 0.5f) + (swing * 200 * (1 - (link / 7f))), y, wide, 21), false, white);
                }
            }
        }

        DrawSetTransform(at + (size * 0.5f), swing, Vector2.One);
        Rect2 inside = new(-size.X * 0.5f + 35, -10.5f, size.X - 70, 21);
        DrawRect(inside.Grow(3), new Color(0.03f, 0.015f, 0.02f, 0.92f * ease));
        Fill(inside, trail, new Color(1, 0.86f, 0.62f, ease), new Color(0.95f, 0.6f, 0.3f, ease));
        bool isLow = shown < 0.35f;
        float beat = isLow ? 0.75f + (0.25f * MathF.Sin(clock * 8)) : 1;
        Fill(inside, shown, new Color(0.98f * beat, 0.3f * beat, 0.16f * beat, ease), new Color(0.52f * beat, 0.04f * beat, 0.06f * beat, ease));

        if (shown > 0.01f)
        {
            DrawRect(new Rect2(inside.Position + new Vector2(2, 3), new Vector2(MathF.Max(0, (inside.Size.X * shown) - 4), 3.5f)), new Color(1, 0.8f, 0.66f, 0.5f * ease));
        }

        DrawTextureRect(kit.Ui.Frame("Bar"), new Rect2(size * -0.5f, size), false, white);
        DrawTextureRect(kit.Ui.Logo("Head"), new Rect2((size.X * -0.5f) - 36, -36, 72, 72), false, white);
        DrawSetTransform(Vector2.Zero, 0, Vector2.One);
    }

    private void Fill(Rect2 box, float share, Color above, Color below)
    {
        if (share > 0)
        {
            Vector2 end = box.Position + new Vector2(box.Size.X * share, box.Size.Y);
            DrawPolygon([box.Position, new Vector2(end.X, box.Position.Y), end, new Vector2(box.Position.X, end.Y)], [above, above, below, below]);
        }
    }
}
