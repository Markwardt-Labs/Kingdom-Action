namespace Markwardt.MaximumMight;

/// <summary>Shows what everybody says, each beside whoever says it.</summary>
/// <param name="kit">Everything the screens share.</param>
/// <param name="world">The world they are in.</param>
/// <param name="heroName">What the hero is called.</param>
internal sealed partial class BubblePanel(GameKit kit, World world, string heroName) : Control
{
    private readonly BubblePainter painter = new(kit.Ui);
    private readonly List<Bubble> bubbles = [];
    private readonly List<(Bubble Bubble, Rect2 Box, Vector2? Tip)> placed = [];
    private float clock;

    /// <summary>How much of the picture is taken above and below by the bars of a scene.</summary>
    public float Bars { get; set; }

    /// <summary>Whether a scene is shown, in which nobody has to see what the hero does.</summary>
    public bool IsScene { get; set; }

    /// <summary>What else is written in the picture and has to stay readable, or null.</summary>
    public Rect2? Written { get; set; }

    /// <summary>What the hero is called.</summary>
    public string HeroName { get; set; } = heroName;

    /// <summary>What is said now.</summary>
    public IReadOnlyList<Bubble> Bubbles => bubbles;

    /// <summary>Lets somebody say something.</summary>
    /// <param name="who">Who.</param>
    /// <param name="text">What.</param>
    /// <param name="shape">How it is meant.</param>
    /// <returns>The bubble.</returns>
    public Bubble Say(Actor who, string text, BubbleShape shape)
    {
        // Nobody says two things at the same time.
        bubbles.Where(bubble => bubble.Who == who).ToList().ForEach(bubble => bubble.End());
        float letters = kit.Settings.TextPace switch
        {
            TextPace.Slow => 26,
            TextPace.Normal => 48,
            TextPace.Quick => 96,
            _ => 100000
        };
        Bubble next = new(who, who == world.Hero ? HeroName : who.Member.Name, text, shape, letters, kit.Ui, kit.Settings.TextSize);
        bubbles.Add(next);
        return next;
    }

    /// <summary>Goes on in the talk.</summary>
    /// <returns>Whether there was something to go on from.</returns>
    public bool Hasten()
    {
        if (bubbles.FindLast(bubble => !bubble.IsOver && bubble.Shape != BubbleShape.Remark) is not { } last)
        {
            return false;
        }

        last.Hasten();
        return true;
    }

    /// <summary>Ends all talk at once.</summary>
    public void Clear()
    {
        foreach (Bubble bubble in bubbles)
        {
            bubble.End();
            Quiet(bubble);
        }

        bubbles.Clear();
    }

    /// <summary>Takes away what has been said, when the picture changes and it would fade out in the wrong place.</summary>
    public void Cut()
    {
        bubbles.Where(bubble => bubble.IsOver).ToList().ForEach(Quiet);
        bubbles.RemoveAll(bubble => bubble.IsOver);
    }

    /// <summary>Lets time pass.</summary>
    /// <param name="delta">The seconds.</param>
    public void Advance(float delta)
    {
        clock += delta;
        placed.Clear();
        Vector2 picture = Size;
        List<Rect2> taken = [.. world.Friends.Concat(world.Foes).Where(IsShown).Select(actor => Find(actor, picture)).Where(anchor => anchor.IsSeen && anchor.Radius > 9).Select(anchor => anchor.Face)];

        // Whoever plays has to see what the hero does.
        if (!IsScene)
        {
            taken.Add(Find(world.Hero, picture).Body);
        }

        if (Written is { } written)
        {
            taken.Add(written);
        }

        float edge = 26;
        Rect2 room = new(new Vector2(edge, edge + Bars + 12), picture - new Vector2(edge * 2, (edge * 2) + (Bars * 2) + 12));

        for (int index = bubbles.Count - 1; index >= 0; index--)
        {
            Bubble bubble = bubbles[index];

            if (!IsInstanceValid(bubble.Who))
            {
                bubbles.RemoveAt(index);
                continue;
            }

            bubble.Advance(delta);
            Face face = bubble.Who.Figure.Face;

            // A scene tells every face by itself what it shows.
            face.IsShouting = !IsScene && bubbles.Any(each => each.Who == bubble.Who && each.IsShouted);
            face.IsTalking = face.IsShouting || bubbles.Any(each => each.Who == bubble.Who && !each.IsSaid && each.Shape != BubbleShape.Thought);

            if (bubble.HasVoice && bubble.Shape != BubbleShape.Thought)
            {
                kit.Sounds.Play(Noise.UiType, -13, bubble.Who.Member.Pitch * 0.8f);
            }

            if (bubble.IsGone)
            {
                bubbles.RemoveAt(index);
                continue;
            }

            BubbleAnchor anchor = Find(bubble.Who, picture);
            Rect2 box = bubble.Seat.Find(bubble.Size, anchor, taken, room, delta);
            taken.Add(box.Grow(10));
            Vector2 near = anchor.Head.Clamp(box.Position, box.End);
            Vector2 way = near.DistanceTo(anchor.Head) > 1 ? (near - anchor.Head).Normalized() : Vector2.Up;
            placed.Add((bubble, box, anchor.Head + (way * anchor.Radius * (anchor.IsSeen ? 1.3f : 0))));
        }

        QueueRedraw();
    }

    /// <inheritdoc />
    public override void _Ready()
        => MouseFilter = MouseFilterEnum.Ignore;

    /// <inheritdoc />
    public override void _Draw()
    {
        foreach ((Bubble bubble, Rect2 box, Vector2? tip) in placed)
        {
            float alpha = bubble.Alpha;
            float grown = 0.9f + (0.1f * alpha * alpha * (3 - (2 * alpha)));
            Vector2 middle = box.GetCenter();
            DrawSetTransform(middle * (1 - grown), 0, Vector2.One * grown);
            Color accent = painter.Accent(bubble.Who.Member.Accent);
            painter.Paint(this, bubble.Shape, box, tip, accent, alpha, clock);
            Color letters = painter.Letters(bubble.Shape) with { A = alpha };
            float left = bubble.Shown;

            for (int line = 0; line < bubble.Lines.Count && left > 0; line++)
            {
                string text = bubble.Lines[line];
                string part = left >= text.Length ? text : text[..(int)left];
                left -= text.Length;
                DrawString(bubble.Font, box.Position + bubble.Inset + new Vector2(0, (line * bubble.Leading) + (bubble.TextSize * 0.84f)), part, HorizontalAlignment.Left, -1, bubble.TextSize, letters);
            }

            if (bubble.Shape != BubbleShape.Thought)
            {
                painter.Name(this, box, bubble.Name, accent, alpha, bubble.NameSize);
            }

            if (bubble.Shape != BubbleShape.Remark && bubble.IsWritten && !bubble.IsOver)
            {
                Vector2 at = box.End - new Vector2(22, 16 - (MathF.Sin(clock * 7) * 2.5f));
                DrawPolygon([at - new Vector2(8, 5), at + new Vector2(8, -5), at + new Vector2(0, 6)], [accent with { A = alpha }]);
            }
        }

        DrawSetTransform(Vector2.Zero, 0, Vector2.One);
    }

    /// <summary>Finds a head in the picture.</summary>
    /// <param name="who">Whose.</param>
    /// <param name="picture">How large the picture is.</param>
    /// <returns>Where it is in the picture, or at which edge of it.</returns>
    public BubbleAnchor Find(Actor who, Vector2 picture)
    {
        Camera3D lens = world.Camera;
        Vector3 seen = lens.GlobalTransform.AffineInverse() * who.Figure.HeadPlace;
        float reach = picture.Y * 0.5f / MathF.Tan(Mathf.DegToRad(lens.Fov) * 0.5f);
        Vector2 middle = picture * 0.5f;

        if (seen.Z < -0.05f)
        {
            Vector2 place = middle + (new Vector2(seen.X, -seen.Y) * (reach / -seen.Z));

            if (new Rect2(Vector2.Zero, picture).HasPoint(place))
            {
                return new BubbleAnchor(place, MathF.Max(0.17f * reach / -seen.Z, 7), true);
            }
        }

        // Whoever is behind the camera is beyond the side they would come in from.
        Vector2 way = new(seen.X, -seen.Y * (seen.Z < 0 ? 1 : 0.2f));
        way = way.LengthSquared() < 0.0001f ? Vector2.Down : way.Normalized();
        Vector2 room = middle - (Vector2.One * 6);
        float far = MathF.Min(room.X / MathF.Max(MathF.Abs(way.X), 0.0001f), room.Y / MathF.Max(MathF.Abs(way.Y), 0.0001f));
        return new BubbleAnchor(middle + (way * far), 7, false);
    }

    private bool IsShown(Actor actor)
        => actor.Figure.Visible && actor.IsAlive && actor.GlobalPosition.DistanceTo(world.Camera.GlobalPosition) < 26;

    private void Quiet(Bubble bubble)
    {
        if (IsInstanceValid(bubble.Who))
        {
            bubble.Who.Figure.Face.IsTalking = bubble.Who.Figure.Face.IsShouting = false;
        }
    }
}
