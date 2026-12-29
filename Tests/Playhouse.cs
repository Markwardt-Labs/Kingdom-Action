namespace Markwardt.MaximumMight;

/// <summary>Everything the screens share, with the real bodies and places, but with settings and campaigns in memory and nothing to be heard.</summary>
internal sealed class Playhouse
{
    private static readonly CastBook cast = new();
    private static readonly Palette palette = new();
    private static readonly FigureStore figures = new(cast, palette);
    private static readonly SceneryStore scenery = new();
    private static readonly UiKit ui = new();

    /// <summary>Builds it. What is loaded once is kept for all tests.</summary>
    public Playhouse()
    {
        Keys.Install();
        Kit = new GameKit(Settings, new Graphics(Settings), Keys, Campaigns, cast, palette, new DifficultyBook(), new PlaceNames(), ui, figures, scenery, Sounds);
    }

    /// <summary>Everything the screens share.</summary>
    public GameKit Kit { get; }

    /// <summary>The settings.</summary>
    public MemorySettings Settings { get; } = new();

    /// <summary>The campaigns.</summary>
    public MemoryCampaigns Campaigns { get; } = new();

    /// <summary>What would be heard.</summary>
    public QuietSounds Sounds { get; } = new();

    /// <summary>The input actions.</summary>
    public InputBindings Keys { get; } = new();

    /// <summary>A campaign at a point of the story.</summary>
    /// <param name="point">The point.</param>
    /// <returns>The campaign.</returns>
    public Campaign At(StoryPoint point)
        => new() { Name = "Alden", Look = new HeroLook(), Point = point, Saved = DateTimeOffset.UnixEpoch };

    /// <summary>Waits until something is so, for a while.</summary>
    /// <param name="scene">Any node in the tree.</param>
    /// <param name="isDone">Tells whether it is.</param>
    /// <param name="seconds">How long at most, in the time of the game.</param>
    /// <returns>Whether it came to be.</returns>
    public async Task<bool> Until(Node scene, Func<bool> isDone, float seconds = 10)
    {
        SceneTree tree = scene.GetTree();

        // The world passes over no more than this in one frame either, however slow the machine is.
        double most = 0.1;

        for (double passed = 0; passed < seconds; passed += Math.Min(scene.GetProcessDeltaTime(), most))
        {
            if (isDone())
            {
                return true;
            }

            await scene.ToSignal(tree, SceneTree.SignalName.ProcessFrame);
        }

        return isDone();
    }
}
