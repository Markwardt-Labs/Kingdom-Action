namespace Markwardt.KingdomAction;

/// <summary>Everything that is drawn over the world while the game is played.</summary>
internal sealed partial class Overlay : CanvasLayer
{
    /// <summary>Lays it over a world.</summary>
    /// <param name="kit">Everything the screens share.</param>
    /// <param name="world">The world.</param>
    /// <param name="heroName">What the hero is called.</param>
    public Overlay(GameKit kit, World world, string heroName)
    {
        this.world = world;
        Layer = 5;
        ProcessMode = ProcessModeEnum.Pausable;
        Bubbles = new BubblePanel(kit, world, heroName);
        Health = new HealthPanel(kit, world.Hero);
        Foes = new FoePanel(kit, world);
        Hurt = new HurtPanel(kit, world.Hero);
        Hints = new HintPanel(kit, world);
        Bars = new BarsPanel(kit);
        Notes = new NotePanel(kit);
        Pictures = new PicturePanel(kit);

        foreach (Control panel in new Control[] { Pictures, Hurt, Foes, Health, Bars, Hints, Notes, Bubbles })
        {
            AddChild(panel);
            panel.SetAnchorsAndOffsetsPreset(Control.LayoutPreset.FullRect);
        }
    }

    private readonly World world;

    /// <summary>What is said.</summary>
    public BubblePanel Bubbles { get; }

    /// <summary>The health of the hero.</summary>
    public HealthPanel Health { get; }

    /// <summary>The health of minions, and who is locked on.</summary>
    public FoePanel Foes { get; }

    /// <summary>The red edges of the picture.</summary>
    public HurtPanel Hurt { get; }

    /// <summary>What is explained and offered.</summary>
    public HintPanel Hints { get; }

    /// <summary>The bars of a scene.</summary>
    public BarsPanel Bars { get; }

    /// <summary>Names of places, and that the game was saved.</summary>
    public NotePanel Notes { get; }

    /// <summary>The painted pictures.</summary>
    public PicturePanel Pictures { get; }

    /// <inheritdoc />
    public override void _Process(double delta)
    {
        float step = MathF.Min((float)delta, 0.1f);
        Advance(step);
    }

    private void Advance(float delta)
    {
        bool isScene = Bars.IsClosed;
        Health.IsOn = !isScene;
        Hints.IsOn = !isScene;
        Notes.IsOn = !isScene;
        Foes.Visible = !isScene;
        Pictures.Bars = Bars.Tall;
        Pictures.Advance(delta);
        Bars.Advance(delta);
        Bubbles.Bars = Bars.Tall;
        Bubbles.Advance(delta);
        Health.Advance(delta);
        Foes.Advance(delta);
        Hurt.Advance(delta, !isScene && world.Hero.State != HeroState.Acting);
        Hints.Advance(delta);
        Notes.Advance(delta);
    }
}
