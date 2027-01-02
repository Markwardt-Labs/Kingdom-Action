namespace Markwardt.MaximumMight;

/// <summary>The hands of the player.</summary>
/// <param name="keys">The input actions.</param>
/// <param name="settings">What the player has set.</param>
internal sealed class PlayerPilot(IInputBindings keys, ISettingsStore settings) : IPilot
{
    private readonly StringName[] once = [keys.Light, keys.Heavy, keys.Jump, keys.Dodge, keys.Act, keys.Lock, keys.Walk];
    private readonly HashSet<StringName> pressed = [];
    private readonly HashSet<StringName> pulled = [];
    private Vector2 mouse;
    private bool isWalking;

    /// <summary>Takes note of what is pressed, so that nothing is lost between two moments of the world.</summary>
    /// <param name="input">The input.</param>
    public void Notice(InputEvent input)
    {
        if (input is InputEventMouseMotion motion)
        {
            mouse += motion.ScreenRelative;
            return;
        }

        foreach (StringName action in once)
        {
            // A trigger tells of every bit of its way, but it is pulled only once.
            if (input is InputEventJoypadMotion && input.IsAction(action) && !input.IsActionPressed(action))
            {
                pulled.Remove(action);
            }
            else if (input.IsActionPressed(action) && (input is not InputEventJoypadMotion || pulled.Add(action)))
            {
                pressed.Add(action);
            }
        }
    }

    /// <summary>Forgets what was pressed, after a menu or a scene. What is still held counts only once it has been let go of. Whether he walks or jogs stays as the player has chosen.</summary>
    public void Clear()
    {
        pressed.Clear();
        pulled.Clear();
        pulled.UnionWith(once.Where(action => Input.IsActionPressed(action)));
        mouse = Vector2.Zero;
    }

    /// <inheritdoc />
    public Intent Read(World world)
    {
        Vector2 stick = Input.GetVector(keys.MoveLeft, keys.MoveRight, keys.MoveForward, keys.MoveBack);
        Vector3 move = new Basis(Vector3.Up, world.Camera.Yaw) * new Vector3(stick.X, 0, stick.Y);

        if (Take(keys.Lock))
        {
            world.Camera.ToggleLock();
        }

        if (Take(keys.Walk))
        {
            isWalking = !isWalking;
        }

        return new Intent
        {
            Move = move,
            IsWalk = isWalking,
            Light = Take(keys.Light),
            Heavy = Take(keys.Heavy),
            IsBlock = Input.IsActionPressed(keys.Block),
            Jump = Take(keys.Jump),
            IsJumpHeld = Input.IsActionPressed(keys.Jump),
            Dodge = Take(keys.Dodge),
            IsSprint = Input.IsActionPressed(keys.Sprint),
            Act = Take(keys.Act)
        };
    }

    /// <inheritdoc />
    public void Look(World world, float delta)
    {
        float flip = settings.IsLookInverted ? -1 : 1;
        Vector2 stick = new(Input.GetAxis(keys.LookLeft, keys.LookRight), Input.GetAxis(keys.LookUp, keys.LookDown));
        stick *= stick.Length();
        Vector2 turn = (mouse * 0.0028f * settings.MouseSpeed) + (stick * settings.StickSpeed * delta * new Vector2(3.4f, 2.3f));
        float flicked = (mouse.X * 0.0028f * settings.MouseSpeed) + (stick.X * delta * 3.4f);
        mouse = Vector2.Zero;
        world.Camera.Turn(new Vector2(-turn.X, -turn.Y * flip), -flicked);
    }

    private bool Take(StringName action)
        => pressed.Remove(action);
}
