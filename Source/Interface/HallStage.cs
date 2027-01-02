namespace Markwardt.MaximumMight;

/// <summary>A place in the temple where somebody stands to be looked at from all sides.</summary>
internal sealed partial class HallStage : Node3D
{
    /// <summary>Builds the place.</summary>
    /// <param name="kit">Everything the screens share.</param>
    public HallStage(GameKit kit)
    {
        figures = kit.Figures;
        VaultShell shell = new(kit.Scenery, kit.Graphics, [VaultArea.Gatehall]);
        AddChild(shell);
        shell.Enter(VaultState.Before);
        fires = new Fires(kit.Sounds);

        foreach (VaultMark mark in shell.Marks.Where(mark => mark.Kind is "Torch" or "Brazier" && mark.Place.Origin.Z > -23))
        {
            Fire fire = fires.Light(mark.Kind == "Torch" ? FireKind.Torch : FireKind.Brazier);
            fire.Position = mark.Place.Origin;
            AddChild(fire);
        }

        air = new Atmosphere(kit.Graphics, kit.Sounds, new AirBook().Heroes);
        AddChild(air);

        // The stair behind leads down to a hall that is not there, so the light of its torches is only painted.
        AddChild(new MeshInstance3D
        {
            Mesh = new QuadMesh { Size = new Vector2(12, 12) },
            Position = new Vector3(0, -3, -33.6f),
            MaterialOverride = new StandardMaterial3D { ShadingMode = BaseMaterial3D.ShadingModeEnum.Unshaded, AlbedoColor = new Color(0.17f, 0.062f, 0.035f) }
        });
        stand = new Node3D { Position = new Vector3(0, 0, -12.5f) };
        AddChild(stand);
        plinth = new MeshInstance3D
        {
            Mesh = new CylinderMesh { TopRadius = 1.25f, BottomRadius = 1.42f, Height = 0.3f, RadialSegments = 72 },
            Position = new Vector3(0, 0.15f, 0),
            MaterialOverride = ResourceLoader.Exists("res://Assets/Vault/Materials/Trim.tres") ? ResourceLoader.Load<Material>("res://Assets/Vault/Materials/Stone.tres") : null
        };
        stand.AddChild(plinth);
        turner = new Node3D { Position = new Vector3(0, 0.3f, 0) };
        stand.AddChild(turner);
        key = Lamp(new Vector3(-2.3f, 3.4f, 3.1f), new Color(1, 0.88f, 0.74f), 3.2f, true);
        fill = Lamp(new Vector3(2.8f, 1.9f, 2.7f), new Color(0.6f, 0.7f, 1), 1.1f, false);
        rim = Lamp(new Vector3(2, 3, -2.6f), Colors.White, 3.6f, false);
        rimLeft = Lamp(new Vector3(-2.4f, 2.3f, -2.4f), new Color(0.6f, 0.75f, 1), 2.8f, false);
        Lens = new Camera3D { Fov = 32, Near = 0.1f, Far = 120 };
        AddChild(Lens);
        Lens.MakeCurrent();
    }

    private readonly IFigureStore figures;
    private readonly Fires fires;
    private readonly Atmosphere air;
    private readonly Node3D stand;
    private readonly MeshInstance3D plinth;
    private readonly Node3D turner;
    private readonly SpotLight3D key;
    private readonly SpotLight3D fill;
    private readonly SpotLight3D rim;
    private readonly SpotLight3D rimLeft;
    private readonly List<Figure> leaving = [];
    private readonly Vector3 besideHer = new(0.52f, 0, -0.2f);
    private readonly Vector3 underHerHand = new(0.02f, 0, -0.42f);
    private readonly float heroRoom = 2.14f;
    private Figure? escort;
    private float yaw = 0.35f;
    private float yawNow = 0.35f;
    private float closeness;
    private float closenessNow;
    private float lift;
    private float liftNow;
    private float appear = 1;
    private Vector3 headNow;
    private float wind;

    /// <summary>The camera.</summary>
    public Camera3D Lens { get; }

    /// <summary>Who stands there.</summary>
    public Figure? Shown { get; private set; }

    /// <summary>How far the picture is shifted to the side, as a share of its width, to leave room for a menu.</summary>
    public float Shift { get; set; }

    /// <summary>How fast time passes for whoever stands there, and for the fires around them.</summary>
    public float Pace { get; set; } = 1;

    /// <summary>Whether the stand turns by itself.</summary>
    public bool IsTurning { get; set; }

    /// <summary>Lets somebody else stand there.</summary>
    /// <param name="who">Who.</param>
    /// <param name="look">What the player has chosen for the hero, or null.</param>
    /// <param name="accent">The color of the light behind them.</param>
    public void Show(CastId who, HeroLook? look, Color accent)
    {
        foreach (Figure old in new[] { Shown, escort }.OfType<Figure>())
        {
            old.Ember(accent.Lightened(0.2f));
            leaving.Add(old);
        }

        Shown = figures.Make(who, look);
        headNow = Vector3.Zero;
        turner.AddChild(Shown);
        Shown.Ember(accent.Lightened(0.2f));
        Shown.Vanished = 0.99f;
        appear = 0;
        rim.LightColor = accent.Lerp(Colors.White, 0.25f);
        escort = null;

        // The tiger is never far from her.
        if (who == CastId.Sigrun && figures.Present.Any(member => member.Id == CastId.Tiger))
        {
            Shown.Position = new Vector3(-0.46f, 0, 0.15f);
            escort = figures.Make(CastId.Tiger);
            escort.Position = besideHer;
            turner.AddChild(escort);
        }
    }

    /// <summary>Turns the stand.</summary>
    /// <param name="by">How far, in radians.</param>
    public void Turn(float by)
        => yaw += by;

    /// <summary>Goes nearer or farther away.</summary>
    /// <param name="by">How much, where one is all the way from the whole body to the face.</param>
    public void Approach(float by)
        => closeness = Math.Clamp(closeness + by, 0, 1);

    /// <summary>Looks higher or lower.</summary>
    /// <param name="by">How much, in heights of the body.</param>
    public void Raise(float by)
        => lift = Math.Clamp(lift + by, -0.85f, 0.12f);

    /// <summary>Goes back to where one sees everything from the front.</summary>
    /// <param name="near">How near to stand.</param>
    public void Reset(float near = 0)
    {
        yaw = MathF.Round((yaw - 0.35f) / MathF.Tau) * MathF.Tau;
        yaw += 0.35f;
        closeness = near;
        lift = 0;
    }

    /// <inheritdoc />
    public override void _Process(double delta)
    {
        float step = MathF.Min((float)delta, 0.1f);
        fires.Pace = air.Pace = Pace;

        if (IsTurning)
        {
            yaw += step * 0.5f;
        }

        yawNow = Mathf.Lerp(yawNow, yaw, 1 - MathF.Exp(-10 * step));
        closenessNow = Mathf.Lerp(closenessNow, closeness, 1 - MathF.Exp(-8 * step));
        liftNow = Mathf.Lerp(liftNow, lift, 1 - MathF.Exp(-8 * step));
        turner.Rotation = new Vector3(0, yawNow, 0);

        for (int index = leaving.Count - 1; index >= 0; index--)
        {
            Figure old = leaving[index];
            old.Vanished = MathF.Min(1, old.Vanished + (step * 4));

            if (old.Vanished >= 1)
            {
                old.QueueFree();
                leaving.RemoveAt(index);
            }
        }

        if (Shown is not { } shown)
        {
            return;
        }

        appear = MathF.Min(1, appear + (step * 2.2f));
        shown.Vanished = MathF.Max(0, 0.99f - (appear * 1.1f));
        shown.Face.Gaze = new Vector2(Math.Clamp(-Mathf.Wrap(yawNow, -MathF.PI, MathF.PI), -0.4f, 0.4f), 0);
        shown.Advance(step * Pace);

        // Whoever walks on the spot has the wind against them that they would have on their way, but none so hard that cloth would be torn up.
        float pace = shown.Motion.Act is null && shown.Motion.Loop is "Walk" or "Run" or "Sprint" ? MathF.Min(shown.Motion.PaceOf(shown.Motion.Loop), 6.5f) : 0;
        wind = Mathf.Lerp(wind, pace, 1 - MathF.Exp(-3 * step));
        shown.Blow(shown.GlobalBasis.Z.Normalized() * -wind);

        if (escort is not null)
        {
            // To be stroked she stands up and comes closer.
            bool isStroked = shown.Motion.Loop == "Pet";
            escort.Position = escort.Position.Lerp(isStroked ? underHerHand : besideHer, 1 - MathF.Exp(-3.5f * step * Pace));
            escort.Motion.Repeat(isStroked || !escort.Motion.Knows("Sit") ? "Idle" : "Sit", 0.5f);
            escort.Vanished = shown.Vanished;
            escort.Advance(step * Pace);
        }

        bool isWide = shown.Member.Id == CastId.Tiger || escort is not null;
        float width = Mathf.Lerp(plinth.Scale.X, isWide ? 1.45f : 1, 1 - MathF.Exp(-7 * step));
        plinth.Scale = new Vector3(width, 1, width);
        Look(shown.Height, isWide, step);
    }

    private void Look(float tall, bool isWide, float step)
    {
        bool isTiger = Shown!.Member.Id == CastId.Tiger;

        // Both bodies of the hero are seen from equally far away, or nobody would see how much he has grown.
        float room = Shown.Member.IsHero ? heroRoom : tall;
        float whole = room * (isTiger ? 1.7f : isWide ? 1.42f : 1.22f);
        float near = tall * (isTiger ? 0.95f : 0.32f);
        float frame = Mathf.Lerp(whole, near, closenessNow);
        Vector3 place = Shown.HeadPlace - stand.GlobalPosition - new Vector3(0, 0.3f, 0);
        headNow = headNow == Vector3.Zero ? place : headNow.Lerp(place, 1 - MathF.Exp(-5 * step));

        // Some stand with their heads far out in front of them, and the picture goes there as it gets nearer.
        Vector3 middle = new Vector3(0, room * 0.5f, 0).Lerp(headNow, closenessNow) + new Vector3(0, liftNow * tall * closenessNow, 0);
        float far = frame * 0.5f / MathF.Tan(Mathf.DegToRad(Lens.Fov) * 0.5f);
        Vector3 center = stand.Position + new Vector3(0, 0.3f, 0) + middle;
        Vector2 size = GetViewport().GetVisibleRect().Size;
        float aside = Shift * frame * size.X / size.Y;
        Lens.Position = center + new Vector3(-aside, (1 - closenessNow) * 0.28f, far + 0.2f);
        Lens.LookAt(center + new Vector3(-aside, 0, 0));
        Vector3 body = stand.GlobalPosition + new Vector3(0, tall * 0.62f, 0);

        foreach (SpotLight3D lamp in new[] { key, fill, rim, rimLeft })
        {
            lamp.LookAt(body);
        }
    }

    private SpotLight3D Lamp(Vector3 place, Color color, float energy, bool hasShadow)
    {
        SpotLight3D lamp = new() { Position = place, LightColor = color, LightEnergy = energy, SpotRange = 9, SpotAngle = 34, SpotAttenuation = 0.9f, SpotAngleAttenuation = 0.7f, ShadowEnabled = hasShadow, ShadowBlur = 1.8f, LightSize = 0.15f, LightVolumetricFogEnergy = 0.25f };
        stand.AddChild(lamp);
        return lamp;
    }
}
