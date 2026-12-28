namespace Markwardt.KingdomAction;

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
    private readonly Dictionary<string, PackedScene> scenes = [];
    private readonly Dictionary<string, Dictionary<string, ClipReel>> reels = [];
    private readonly HashSet<string> ordered = [];
    private readonly HashSet<string> done = [];

    /// <inheritdoc />
    public IReadOnlyList<CastMember> Present => field ??= [.. cast.All.Where(member => ResourceLoader.Exists(member.Path))];

    /// <inheritdoc />
    public void Order(params CastId[] who)
    {
        foreach (string path in who.Select(id => cast[id].Path).Append(commonPath))
        {
            if (!scenes.ContainsKey(path) && ResourceLoader.Exists(path) && ordered.Add(path))
            {
                ResourceLoader.LoadThreadedRequest(path, "PackedScene", true);
            }
        }
    }

    /// <inheritdoc />
    public float Progress()
    {
        if (ordered.Count == 0)
        {
            return 1;
        }

        float sum = 0;

        foreach (string path in ordered)
        {
            if (done.Contains(path) || scenes.ContainsKey(path))
            {
                sum++;
                continue;
            }

            Godot.Collections.Array share = [];
            ResourceLoader.ThreadLoadStatus status = ResourceLoader.LoadThreadedGetStatus(path, share);

            if (status == ResourceLoader.ThreadLoadStatus.InProgress)
            {
                sum += share.Count > 0 ? share[0].AsSingle() * 0.95f : 0;
            }
            else
            {
                done.Add(path);
                sum++;
            }
        }

        return sum / ordered.Count;
    }

    /// <inheritdoc />
    public bool IsReady(CastId who)
        => new[] { cast[who].Path, commonPath }.All(path => scenes.ContainsKey(path) || !ResourceLoader.Exists(path) || (ordered.Contains(path) && ResourceLoader.LoadThreadedGetStatus(path) != ResourceLoader.ThreadLoadStatus.InProgress));

    /// <inheritdoc />
    public Figure Make(CastId who, HeroLook? look = null)
    {
        CastMember member = cast[who];

        // Somebody whose model is missing is played by the soldier, so that the story goes on.
        string path = ResourceLoader.Exists(member.Path) ? member.Path : cast[CastId.Soldier].Path;
        Node3D body = Scene(path).Instantiate<Node3D>();
        Dictionary<string, ClipReel> own = Reels(path, body);
        Dictionary<string, ClipReel> known = member.Id == CastId.Tiger ? [] : new(Reels(commonPath, null));

        foreach ((string name, ClipReel reel) in own)
        {
            known[name] = reel;
        }

        Figure figure = new(member, body, known, [.. own.Keys], shaders, swing);

        if (look is not null && member.IsHero)
        {
            figure.Tint(look);
        }

        return figure;
    }

    private PackedScene Scene(string path)
    {
        if (!scenes.TryGetValue(path, out PackedScene? scene))
        {
            scene = ordered.Contains(path) ? (PackedScene)ResourceLoader.LoadThreadedGet(path) : ResourceLoader.Load<PackedScene>(path);
            scenes.Add(path, scene);
        }

        return scene;
    }

    private Dictionary<string, ClipReel> Reels(string path, Node? model)
    {
        if (reels.TryGetValue(path, out Dictionary<string, ClipReel>? known))
        {
            return known;
        }

        Dictionary<string, ClipReel> read = [];
        Node? body = model ?? (ResourceLoader.Exists(path) ? Scene(path).Instantiate() : null);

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
