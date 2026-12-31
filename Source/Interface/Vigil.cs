namespace Markwardt.MaximumMight;

/// <summary>The hero at the campfire above the burning capital before his story begins: what is seen behind the main menu and while he is made. It films the very world the story then goes on in, from a camera that never moves, so that nothing has to change when it does.</summary>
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
        picture = new Portrait().Still(seat);
        Vector3 toward = (picture.At - picture.From) with { Y = 0 };
        Vector3 right = new(-toward.Normalized().Z, 0, toward.Normalized().X);
        key = Lamp(new Color(1, 0.86f, 0.7f), picture.From + (right * 1.5f) + new Vector3(0, 0.9f, 0), light);
        fill = Lamp(new Color(0.55f, 0.66f, 1), picture.From - (right * 1.7f) + new Vector3(0, 0.5f, 0), 0.7f * light);
    }

    private readonly IFigureStore figures;
    private readonly World world;
    private readonly Vector3 seat;
    private readonly Vector3 ahead;
    private readonly Shot picture;
    private readonly float light = 0.5f;
    private readonly SpotLight3D key;
    private readonly SpotLight3D fill;
    private Figure? champion;
    private HeroLook look = new();
    private float clock;
    private Action? arrived;
    private bool isLeaving;

    /// <summary>Which of his two bodies is there: the soldier who sits at the fire, or the champion who stands in the same place.</summary>
    public CastId Body { get; private set; } = CastId.Soldier;

    /// <summary>Shows one of his two bodies. The one before fades away, and the picture stays as it is.</summary>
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
    }

    /// <summary>Gives him other colors.</summary>
    /// <param name="next">The colors.</param>
    public void Tint(HeroLook next)
    {
        look = next;
        world.Hero.Figure.Tint(look);
        champion?.Tint(look);
    }

    /// <summary>Waits until only the body asked for is left.</summary>
    /// <param name="then">What to do then.</param>
    public void Rest(Action then)
        => arrived = then;

    /// <summary>Shows what was asked for at once, for when nobody has seen anything yet.</summary>
    public void Settle()
    {
        world.Hero.Figure.Vanished = Body == CastId.Soldier ? 0 : 1;
        champion?.Vanished = Body == CastId.Champion ? 0 : 1;
        world.Camera.Film(picture);
    }

    /// <summary>Leaves the camera and him to the story. The lamps fade out, and then this is gone.</summary>
    public void Leave()
    {
        isLeaving = true;
        world.Hero.Figure.Blow(Vector3.Zero);
        world.Hero.Figure.Face.Gaze = Vector2.Zero;
    }

    /// <inheritdoc />
    public override void _Process(double delta)
    {
        float step = MathF.Min((float)delta, 0.1f);

        if (isLeaving)
        {
            Dim(step);
            return;
        }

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

        // He looks at whoever is watching him, as far as his eyes can turn.
        world.Hero.Figure.Face.Gaze = Gaze(world.Hero.Figure);

        if (champion is not null)
        {
            champion.Face.Gaze = Gaze(champion);
        }

        if (arrived is { } then && IsThere())
        {
            arrived = null;
            then();
        }
    }

    /// <inheritdoc />
    public override void _ExitTree()
        => world.Hero.Figure.Blow(Vector3.Zero);

    // As turns to the left and downward, from where his head is.
    private Vector2 Gaze(Figure figure)
    {
        Vector3 toEye = picture.From - figure.HeadPlace;
        float aside = Mathf.Wrap(MathF.Atan2(toEye.X, toEye.Z) - world.Hero.Yaw, -MathF.PI, MathF.PI);
        float down = -MathF.Atan2(toEye.Y, new Vector2(toEye.X, toEye.Z).Length());
        return new Vector2(Math.Clamp(aside, -0.4f, 0.4f), Math.Clamp(down, -0.15f, 0.15f));
    }

    private bool IsThere()
        => world.Hero.Figure.Vanished == (Body == CastId.Soldier ? 0 : 1) && (champion is null || champion.Vanished == (Body == CastId.Champion ? 0 : 1));

    private void Dim(float step)
    {
        float share = step / 1.5f;
        key.LightEnergy = MathF.Max(0, key.LightEnergy - (light * share));
        fill.LightEnergy = MathF.Max(0, fill.LightEnergy - (0.7f * light * share));

        if (key.LightEnergy <= 0 && fill.LightEnergy <= 0)
        {
            QueueFree();
        }
    }

    private SpotLight3D Lamp(Color color, Vector3 place, float energy)
    {
        SpotLight3D lamp = new() { LightColor = color, LightEnergy = energy, SpotRange = 9, SpotAngle = 30, SpotAngleAttenuation = 0.7f, LightVolumetricFogEnergy = 0, ShadowEnabled = true };
        AddChild(lamp);
        lamp.LookAtFromPosition(place, seat + new Vector3(0, 1.1f, 0), Vector3.Up);
        return lamp;
    }
}
