namespace Markwardt.MaximumMight;

/// <summary>One try at the story from a safe point on: the world, what is drawn over it, and the story that is told in it.</summary>
internal sealed partial class Session : Node
{
    /// <summary>Builds the world as it is at a safe point.</summary>
    /// <param name="kit">Everything the screens share.</param>
    /// <param name="pilot">Whoever decides what the hero does.</param>
    /// <param name="campaign">The campaign.</param>
    /// <param name="seen">The scenes that have been seen already.</param>
    /// <param name="veil">The black sheet.</param>
    /// <param name="isWaiting">Whether the world only gets ready for its first scene and waits there to be begun.</param>
    public Session(GameKit kit, IPilot pilot, Campaign campaign, HashSet<string> seen, Veil veil, bool isWaiting = false)
    {
        Name = "Session";
        this.kit = kit;
        this.veil = veil;
        this.isWaiting = isWaiting;
        beats = [.. new StoryBook().From(campaign.Point)];
        Setting setting = beats[0].Setting;
        World = new World(kit, pilot, campaign.Look, setting.IsChampion, setting.State, kit.Levels[campaign.Difficulty], Enum.GetValues<VaultArea>());
        AddChild(World);
        Overlay = new Overlay(kit, World, campaign.Name);
        AddChild(Overlay);
        Stage = new Stage(kit, World, Overlay, veil, campaign.Name, seen);
        World.Lost += Lose;
    }

    private readonly GameKit kit;
    private readonly Veil veil;
    private readonly IReadOnlyList<IBeat> beats;
    private readonly bool isWaiting;
    private bool isLost;
    private bool isOver;

    /// <summary>The hero has died.</summary>
    public event Action? Died;

    /// <summary>The world.</summary>
    public World World { get; }

    /// <summary>What is drawn over it.</summary>
    public Overlay Overlay { get; }

    /// <summary>What the story is told with.</summary>
    public Stage Stage { get; }

    /// <summary>The part of the story that is told now.</summary>
    public IBeat? Beat { get; private set; }

    /// <inheritdoc />
    public override void _Ready()
    {
        Setting setting = beats[0].Setting;
        Stage.Dressing.Put(setting.State);
        Stage.Put(World.Hero, setting.Place, setting.Yaw);
        World.Hero.Keep();
        World.Camera.Settle(setting.Yaw);
        World.Path.Begin(World.Hero.GlobalPosition, World.Hero.Ahead);

        for (int index = 0; index < setting.Squad.Count; index++)
        {
            (Vector3 place, Vector3 along) = World.Path.Behind(2 + (index * 1.1f));
            Vector3 aside = new Vector3(along.Z, 0, -along.X) * (index % 2 == 0 ? -0.8f : 0.8f);
            Vector3 stand = World.HasGround(place + aside, 1.5f) ? place + aside : World.Hero.GlobalPosition + (aside * (1 + (index * 0.6f)));
            World.Bring(setting.Squad[index], Stage.Ground(stand), setting.Yaw);
        }

        World.Refresh();
        beats[0].Prepare(Stage);

        if (isWaiting)
        {
            World.Hero.Act(true);
            Overlay.Visible = false;
        }
        else
        {
            _ = Tell();
        }
    }

    /// <inheritdoc />
    public override void _Process(double delta)
    {
        if (World.IsStill)
        {
            return;
        }

        Stage.Advance(MathF.Min((float)delta, 0.1f), Input.IsActionPressed(kit.Keys.Next), Input.IsActionJustPressed(kit.Keys.Next));

        if (!World.Hero.IsAlive && !isOver)
        {
            isOver = true;
            Died?.Invoke();
        }
    }

    /// <summary>Lets the story begin that has been waiting, in the world as it stands there.</summary>
    /// <param name="campaign">The campaign, which begins where this one waits.</param>
    public void Begin(Campaign campaign)
    {
        Stage.HeroName = campaign.Name;
        Overlay.Bubbles.HeroName = campaign.Name;
        World.Rules = kit.Levels[campaign.Difficulty];
        World.Hero.Tint(campaign.Look);
        Overlay.Visible = true;
        _ = Tell();
    }

    /// <summary>Ends the story for good, before the world is taken away.</summary>
    public void Close()
    {
        World.Clock.Stop();
        kit.Sounds.Leave();
    }

    private async Task Tell()
    {
        try
        {
            foreach (IBeat beat in beats)
            {
                Beat = beat;

                // The first one is prepared already.
                if (beat != beats[0])
                {
                    beat.Prepare(Stage);
                }

                Stage.Save(beat.Point);
                await beat.Play(Stage);
            }
        }
        catch (OperationCanceledException)
        {
            // The world has been left.
        }
        catch (Exception problem)
        {
            GD.PushError(problem.ToString());
            throw;
        }
    }

    // A missed jump costs a little health and nothing more, and whoever is merely caught somewhere pays nothing.
    private void Lose()
    {
        if (isLost || isOver)
        {
            return;
        }

        isLost = true;
        Hero hero = World.Hero;
        // Until the picture is black he may land at the bottom, which would count as safe.
        (Vector3 Place, float Yaw) safe = hero.Safe;
        float harm = hero.IsWedged ? 0 : 10 * World.Rules.Harm;

        if (harm > 0)
        {
            kit.Sounds.Play(Noise.ManDeath, hero.GlobalPosition, -4, hero.Member.Pitch);
        }

        veil.Close(() =>
        {
            isLost = false;

            // A scene that has begun meanwhile may have put him somewhere already, and keeps him either way.
            bool isActing = hero.State == HeroState.Acting;

            if (!isOver && (!isActing || World.IsLost(hero.GlobalPosition)))
            {
                hero.Return(safe);
                hero.Act(isActing);
                hero.Health = MathF.Max(1, hero.Health - harm);
                World.Camera.Settle(hero.Yaw);
                Overlay.Health.Remind();
            }

            veil.Open(0.35f);
        }, 0.28f);
    }
}
