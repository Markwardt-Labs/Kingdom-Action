namespace Markwardt.MaximumMight;

/// <summary>Makes the bodies of everybody in the game.</summary>
internal interface IFigureStore
{
    /// <summary>Everybody whose model is in the game, in the order the hall of heroes shows them.</summary>
    IReadOnlyList<CastMember> Present { get; }

    /// <summary>Begins to load models in the background, so that they are there when they are needed.</summary>
    /// <param name="who">Whose models.</param>
    void Order(params CastId[] who);

    /// <summary>Whether everything that was ordered has been loaded.</summary>
    /// <returns>How much of it, from zero to one.</returns>
    float Progress();

    /// <summary>Whether somebody's body can be made without waiting.</summary>
    /// <param name="who">Who.</param>
    /// <returns>Whether their model is there.</returns>
    bool IsReady(CastId who);

    /// <summary>Makes a body.</summary>
    /// <param name="who">Whose.</param>
    /// <param name="look">What the player has chosen for the hero, or null.</param>
    /// <returns>The body, which belongs to whoever asked for it.</returns>
    Figure Make(CastId who, HeroLook? look = null);

    /// <summary>Lets go of the models of everybody else, which take up much of the memory of the graphics card.</summary>
    /// <param name="who">Who is still needed.</param>
    void Keep(params CastId[] who);
}

/// <inheritdoc cref="IFigureStore" />
/// <param name="cast">Everybody who has a body in the game.</param>
/// <param name="palette">The colors the hero can be given.</param>
internal sealed class FigureStore(ICastBook cast, IPalette palette) : IFigureStore
{
    private readonly string commonPath = "res://Assets/Animations/Common.glb";
    private readonly ClipBook clips = new();
    private readonly SwingRig swing = new();
    private readonly FigureShaders shaders = new(palette);
    private readonly SceneLoader loader = new();
    private readonly Dictionary<string, Dictionary<string, ClipReel>> reels = [];
    private readonly Dictionary<string, Dictionary<(string Slow, string? Fast), float[]>> paces = [];

    /// <inheritdoc />
    public IReadOnlyList<CastMember> Present => field ??= [.. cast.All.Where(member => ResourceLoader.Exists(member.Path))];

    /// <inheritdoc />
    public void Order(params CastId[] who)
        => who.Select(id => cast[id].Path).Append(commonPath).ToList().ForEach(loader.Order);

    /// <inheritdoc />
    public float Progress()
        => loader.Progress();

    /// <inheritdoc />
    public bool IsReady(CastId who)
        => loader.IsReady(cast[who].Path) && loader.IsReady(commonPath);

    /// <inheritdoc />
    public Figure Make(CastId who, HeroLook? look = null)
    {
        CastMember member = cast[who];

        // Somebody whose model is missing is played by the soldier, so that the story goes on.
        string path = ResourceLoader.Exists(member.Path) ? member.Path : cast[CastId.Soldier].Path;
        Node3D body = loader.Get(path)!.Instantiate<Node3D>();
        Dictionary<string, ClipReel> own = Reels(path, body);
        Dictionary<string, ClipReel> known = member.Id == CastId.Tiger ? [] : new(Reels(commonPath, null));

        foreach ((string name, ClipReel reel) in own)
        {
            known[name] = reel;
        }

        if (!paces.TryGetValue(path, out Dictionary<(string Slow, string? Fast), float[]>? steps))
        {
            steps = [];
            paces.Add(path, steps);
        }

        Figure figure = new(member, body, known, [.. own.Keys], steps, shaders, swing);

        if (look is not null && member.IsHero)
        {
            figure.Tint(look);
        }

        return figure;
    }

    /// <inheritdoc />
    public void Keep(params CastId[] who)
    {
        string[] kept = [.. who.Select(id => cast[id].Path)];

        foreach (CastMember member in cast.All.Where(member => !kept.Contains(member.Path) && loader.Drop(member.Path)))
        {
            reels.Remove(member.Path);
            shaders.Drop(member);
        }
    }

    private Dictionary<string, ClipReel> Reels(string path, Node? model)
    {
        if (reels.TryGetValue(path, out Dictionary<string, ClipReel>? known))
        {
            return known;
        }

        Dictionary<string, ClipReel> read = [];
        Node? body = model ?? loader.Get(path)?.Instantiate();

        if (body?.FindChildren("*", nameof(AnimationPlayer), true, false).OfType<AnimationPlayer>().FirstOrDefault() is { } player)
        {
            foreach (string name in player.GetAnimationList())
            {
                read.Add(name, new ClipReel(name, player.GetAnimation(name), clips.IsLoop(name)));
            }
        }

        if (model is null)
        {
            body?.Free();
        }

        reels.Add(path, read);
        return read;
    }
}
