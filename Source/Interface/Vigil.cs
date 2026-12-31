namespace Markwardt.MaximumMight;

/// <summary>The hero at the campfire above the burning capital before his story begins: what is seen behind the main menu and while he is made. It films the very world the story then goes on in, so that nothing has to change when it does.</summary>
internal sealed partial class Vigil : Node3D
{
    /// <summary>Begins to film.</summary>
    /// <param name="kit">Everything the screens share.</param>
    /// <param name="world">The world of a story that waits for its first scene, already in the tree.</param>
    public Vigil(GameKit kit, World world)
    {
        Name = "Vigil";
        figures = kit.Figures;
        this.world = world;
        seat = world.Hero.GlobalPosition;
        ahead = world.Hero.Ahead;
        key = Lamp(new Color(1, 0.86f, 0.7f));
        fill = Lamp(new Color(0.55f, 0.66f, 1));
        goal = rest;
        start = rest;
    }

    private readonly IFigureStore figures;
    private readonly World world;
    private readonly Vector3 seat;
    private readonly Vector3 ahead;
    private readonly SpotLight3D key;
    private readonly SpotLight3D fill;
    private readonly VigilAngle rest = new(-0.16f, 4.6f, 2.45f, 1.85f, 0.27f, 42, 0.7f);
    private readonly VigilAngle study = new(-2.55f, 2.9f, 1.25f, 0.8f, 0.25f, 36, 1);
    private readonly VigilAngle whole = new(-2.55f, 4.2f, 1.5f, 1.05f, 0.27f, 36, 1);
    private readonly float swing = 1.8f;
    private VigilAngle start;
    private VigilAngle goal;
    private float share = 1;
    private Figure? champion;
    private HeroLook look = new();
    private float turn;
    private float turnNow;
    private float closeness;
    private float closenessNow;
    private float clock;
    private Action? arrived;

    /// <summary>Which of his two bodies is there: the soldier who sits at the fire, or the champion who stands in the same place.</summary>
    public CastId Body { get; private set; } = CastId.Soldier;

    /// <summary>Shows one of his two bodies. The one before fades away.</summary>
    /// <param name="body">Which one.</param>
    /// <param name="look">The colors the player has chosen.</param>
    public void Show(CastId body, HeroLook look)
    {
        Body = body;

        if (body == CastId.Champion && champion is null)
        {
            champion = figures.Make(CastId.Champion, look);
            champion.Vanished = 1;
            champion.Rotation = new Vector3(0, world.Hero.Yaw, 0);
            champion.Motion.Repeat("Idle", 0);
            AddChild(champion);
            champion.GlobalPosition = seat;
        }

        Tint(look);

        if (goal != rest)
        {
            Go(body == CastId.Champion ? whole : study);
        }
    }

    /// <summary>Gives him other colors.</summary>
    /// <param name="next">The colors.</param>
    public void Tint(HeroLook next)
    {
        look = next;
        world.Hero.Figure.Tint(look);
        champion?.Tint(look);
    }

    /// <summary>Shows him from behind, looking over the fire at the capital.</summary>
    /// <param name="arrived">What to do once the camera is there, or null for nothing.</param>
    public void Rest(Action? arrived = null)
    {
        this.arrived = arrived;
        Go(rest);
    }

    /// <summary>Shows him from the front, near enough to see his face.</summary>
    public void Study()
        => Go(Body == CastId.Champion ? whole : study);

    /// <summary>Shows what was asked for at once, for when nobody has seen anything yet.</summary>
    public void Settle()
    {
        share = 1;
        world.Hero.Figure.Vanished = Body == CastId.Soldier ? 0 : 1;
        champion?.Vanished = Body == CastId.Champion ? 0 : 1;
        Film(0);
    }

    /// <summary>Goes around him.</summary>
    /// <param name="by">How far, in radians.</param>
    public void Turn(float by)
        => turn += by;

    /// <summary>Goes nearer to him or farther away.</summary>
    /// <param name="by">How much, where one is all the way to his face.</param>
    public void Approach(float by)
        => closeness = Math.Clamp(closeness + by, -0.25f, 1);

    /// <inheritdoc />
    public override void _Process(double delta)
    {
        float step = MathF.Min((float)delta, 0.1f);
        clock += step;
        float gust = 0.55f + (0.3f * MathF.Sin(clock * 0.9f)) + (0.2f * MathF.Sin(clock * 2.3f));
        Vector3 wind = -ahead * gust;
        world.Hero.Figure.Blow(wind);
        world.Hero.Figure.Vanished = Mathf.MoveToward(world.Hero.Figure.Vanished, Body == CastId.Soldier ? 0 : 1, step * 2.4f);

        if (champion is not null)
        {
            champion.Blow(wind);
            champion.Vanished = Mathf.MoveToward(champion.Vanished, Body == CastId.Champion ? 0 : 1, step * 2.4f);
            champion.Advance(step);
        }

        Film(step);

        // Seen from the front he looks at whoever is making him, as far as his eyes can turn.
        Vector3 toEye = world.Camera.GlobalPosition - seat;
        float aside = Mathf.Wrap(MathF.Atan2(toEye.X, toEye.Z) - world.Hero.Yaw, -MathF.PI, MathF.PI);
        Vector2 gaze = goal == rest ? Vector2.Zero : new Vector2(Math.Clamp(aside, -0.4f, 0.4f), 0);
        world.Hero.Figure.Face.Gaze = gaze;
        champion?.Face.Gaze = gaze;

        if (share >= 1 && arrived is { } then)
        {
            arrived = null;
            then();
        }
    }

    /// <inheritdoc />
    public override void _ExitTree()
        => world.Hero.Figure.Blow(Vector3.Zero);

    private void Go(VigilAngle next)
    {
        if (next == goal)
        {
            return;
        }

        start = Now() with { Turn = Now().Turn + turnNow };
        goal = next;
        share = 0;
        turn = 0;
        turnNow = 0;
        closeness = 0;

        // The shorter way around him, however often he has been turned.
        start = start with { Turn = goal.Turn + Mathf.Wrap(start.Turn - goal.Turn, -MathF.PI, MathF.PI) };
    }

    private VigilAngle Now()
        => start.Toward(goal, share * share * (3 - (2 * share)));

    private void Film(float step)
    {
        share = MathF.Min(1, share + (step / swing));
        turnNow = Mathf.Lerp(turnNow, turn, 1 - MathF.Exp(-10 * step));
        closenessNow = Mathf.Lerp(closenessNow, closeness, 1 - MathF.Exp(-8 * step));
        VigilAngle now = Now();
        Vector3 head = Body == CastId.Champion && champion is not null ? champion.HeadPlace : world.Hero.Figure.HeadPlace;
        float far = Mathf.Lerp(now.Far, 1.15f, closenessNow);
        float high = Mathf.Lerp(now.High, head.Y - seat.Y, MathF.Max(0, closenessNow));
        float at = Mathf.Lerp(now.At, head.Y - seat.Y, MathF.Max(0, closenessNow));
        Vector3 toward = ahead.Rotated(Vector3.Up, now.Turn + turnNow);
        Vector3 middle = seat.Lerp(head with { Y = seat.Y }, MathF.Max(0, closenessNow));
        Vector3 place = middle - (toward * far) + new Vector3(0, high, 0);
        Vector3 aim = (place + (toward.Rotated(Vector3.Up, now.Aside) * far)) with { Y = seat.Y + at };
        world.Camera.Film(new Shot(place, aim) { Fov = now.Fov, Sway = 1.6f });
        Vector3 right = new(-toward.Z, 0, toward.X);
        Vector3 chest = seat + new Vector3(0, 1.1f, 0);
        Light(key, place + (right * 1.5f) + new Vector3(0, 0.9f, 0), chest, 1.0f * now.Light);
        Light(fill, place - (right * 1.7f) + new Vector3(0, 0.5f, 0), chest, 0.7f * now.Light);
    }

    private void Light(SpotLight3D lamp, Vector3 place, Vector3 at, float energy)
    {
        lamp.LightEnergy = energy;
        lamp.Visible = energy > 0.01f;
        lamp.LookAtFromPosition(place, at, Vector3.Up);
    }

    private SpotLight3D Lamp(Color color)
    {
        SpotLight3D lamp = new() { LightColor = color, SpotRange = 9, SpotAngle = 30, SpotAngleAttenuation = 0.7f, LightVolumetricFogEnergy = 0, ShadowEnabled = true };
        AddChild(lamp);
        return lamp;
    }
}
