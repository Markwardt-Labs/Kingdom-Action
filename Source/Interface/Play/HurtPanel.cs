namespace Markwardt.KingdomAction;

/// <summary>Reddens the edges of the picture when the hero is hurt, and beats like a heart when little is left of him.</summary>
/// <param name="kit">Everything the screens share.</param>
/// <param name="hero">The hero.</param>
internal sealed partial class HurtPanel(GameKit kit, Hero hero) : Control
{
    private readonly GradientTexture2D rim = new()
    {
        Fill = GradientTexture2D.FillEnum.Radial,
        FillFrom = new Vector2(0.5f, 0.5f),
        FillTo = new Vector2(1.12f, 0.5f),
        Width = 256,
        Height = 256,
        Gradient = new Gradient { Colors = [new Color(1, 1, 1, 0), new Color(1, 1, 1, 0), new Color(1, 1, 1, 0.85f)], Offsets = [0, 0.6f, 1] }
    };
    private float pain;
    private float last = 100;
    private float beatIn;
    private float beat;

    /// <summary>Lets time pass.</summary>
    /// <param name="delta">The seconds.</param>
    /// <param name="isPlayed">Whether the hero is in the player's hands.</param>
    public void Advance(float delta, bool isPlayed)
    {
        pain = MathF.Max(hero.Health < last - 0.5f ? 1 : 0, pain - (delta * 1.8f));
        last = hero.Health;
        beat = MathF.Max(0, beat - (delta * 1.6f));
        beatIn -= delta;

        if (isPlayed && hero.IsAlive && hero.Health < hero.MaxHealth * 0.3f && beatIn <= 0)
        {
            beatIn = 0.95f;
            beat = 1;
            kit.Sounds.Play(Noise.Heartbeat, -6);
        }

        QueueRedraw();
    }

    /// <inheritdoc />
    public override void _Ready()
        => MouseFilter = MouseFilterEnum.Ignore;

    /// <inheritdoc />
    public override void _Draw()
    {
        float alpha = MathF.Max(pain * 0.4f, beat * 0.3f);

        if (alpha > 0.01f)
        {
            DrawTextureRect(rim, new Rect2(Vector2.Zero, Size), false, new Color(0.72f, 0.03f, 0.02f, alpha));
        }
    }
}
