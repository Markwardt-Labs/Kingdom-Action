namespace Markwardt.KingdomAction;

/// <summary>A dark side of the picture that letters can be read on.</summary>
/// <param name="isRight">Whether it is darkest at the right.</param>
internal sealed partial class Shade(bool isRight) : Control
{
    /// <inheritdoc />
    public override void _Ready()
        => MouseFilter = MouseFilterEnum.Ignore;

    /// <inheritdoc />
    public override void _Draw()
    {
        Color dark = new(0.02f, 0.01f, 0.018f, 0.86f);
        Color none = dark with { A = 0 };
        Color middle = dark with { A = 0.55f };
        float half = Size.X * 0.55f;
        Vector2[] near = [Vector2.Zero, new(half, 0), new(half, Size.Y), new(0, Size.Y)];
        Vector2[] far = [new(half, 0), new(Size.X, 0), Size, new(half, Size.Y)];

        if (isRight)
        {
            near = [.. near.Select(point => new Vector2(Size.X - point.X, point.Y))];
            far = [.. far.Select(point => new Vector2(Size.X - point.X, point.Y))];
        }

        DrawPolygon(near, [dark, middle, middle, dark]);
        DrawPolygon(far, [middle, none, none, middle]);
    }
}
