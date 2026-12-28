namespace Markwardt.KingdomAction;

/// <summary>Shows whom the hero has locked on to, and how much is left of those he has just struck.</summary>
/// <param name="kit">Everything the screens share.</param>
/// <param name="world">The world.</param>
internal sealed partial class FoePanel(GameKit kit, World world) : Control
{
    private float clock;
    private float locked;
    private Vector2 mark;

    /// <summary>Lets time pass.</summary>
    /// <param name="delta">The seconds.</param>
    public void Advance(float delta)
    {
        clock += delta;
        locked = Mathf.MoveToward(locked, world.Camera.Target is null ? 0 : 1, delta * 6);
        QueueRedraw();
    }

    /// <inheritdoc />
    public override void _Ready()
        => MouseFilter = MouseFilterEnum.Ignore;

    /// <inheritdoc />
    public override void _Draw()
    {
        Camera3D lens = world.Camera;

        foreach (Foe foe in world.Foes)
        {
            float alpha = foe.IsAlive ? Math.Clamp((world.Camera.Target == foe ? 9 : 2.6f) - foe.SinceHurt, 0, 0.5f) * 2 : Math.Clamp(0.5f - foe.SinceHurt, 0, 0.5f) * 2;
            Vector3 above = foe.Figure.HeadPlace + new Vector3(0, 0.42f, 0);

            if (alpha <= 0 || lens.IsPositionBehind(above) || (foe.IsAlive && foe.Health >= foe.MaxHealth))
            {
                continue;
            }

            Vector2 at = lens.UnprojectPosition(above).Round();
            Rect2 box = new(at - new Vector2(31, 4), new Vector2(62, 8));
            DrawRect(box.Grow(3), new Color(0.03f, 0.015f, 0.02f, 0.85f * alpha));
            DrawRect(box.Grow(3), new Color(0.62f, 0.62f, 0.7f, 0.9f * alpha), false, 1.5f);
            float share = Math.Clamp(foe.Health / foe.MaxHealth, 0, 1);
            DrawRect(new Rect2(box.Position, new Vector2(box.Size.X * share, box.Size.Y)), new Color(0.86f, 0.24f, 0.1f, alpha));
            DrawRect(new Rect2(box.Position, new Vector2(box.Size.X * share, 2.5f)), new Color(1, 0.62f, 0.4f, alpha));
        }

        if (locked <= 0)
        {
            return;
        }

        if (world.Camera.Target is { } target && !lens.IsPositionBehind(target.Middle))
        {
            mark = lens.UnprojectPosition(target.Middle + new Vector3(0, 0.1f, 0));
        }

        // Four iron points that close in on whoever is meant.
        float far = 25 + ((1 - locked) * 40) + (MathF.Sin(clock * 5) * 2);
        Color hot = kit.Ui.Ember with { A = locked };
        Color dark = kit.Ui.Ink with { A = 0.7f * locked };

        for (int side = 0; side < 4; side++)
        {
            Vector2 way = Vector2.FromAngle((side * MathF.PI * 0.5f) + (MathF.PI * 0.25f) + ((1 - locked) * 1.2f));
            Vector2 aside = way.Orthogonal();
            Vector2 tip = mark + (way * far);
            DrawPolygon([tip - (way * 4), tip + (way * 19) + (aside * 9), tip + (way * 14), tip + (way * 19) - (aside * 9)], [dark]);
            DrawPolygon([tip, tip + (way * 16) + (aside * 6), tip + (way * 12), tip + (way * 16) - (aside * 6)], [hot]);
        }
    }
}
