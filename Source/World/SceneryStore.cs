namespace Markwardt.KingdomAction;

/// <summary>Loads the models of places and things.</summary>
internal interface ISceneryStore
{
    /// <summary>Begins to load models in the background.</summary>
    /// <param name="paths">Their places in the project.</param>
    void Order(params string[] paths);

    /// <summary>How much of what was ordered has been loaded.</summary>
    /// <returns>From zero to one.</returns>
    float Progress();

    /// <summary>The place of an area of the temple in the project.</summary>
    /// <param name="area">The area.</param>
    /// <returns>The path of its model.</returns>
    string PathOf(VaultArea area);

    /// <summary>The place of a thing in the project.</summary>
    /// <param name="prop">Its name.</param>
    /// <returns>The path of its model.</returns>
    string PathOf(string prop);

    /// <summary>Makes a model.</summary>
    /// <param name="path">Its place in the project.</param>
    /// <returns>The model, or null when it is not in the project.</returns>
    Node3D? Make(string path);
}

/// <inheritdoc cref="ISceneryStore" />
internal sealed class SceneryStore : ISceneryStore
{
    private readonly Dictionary<string, PackedScene?> scenes = [];
    private readonly HashSet<string> ordered = [];
    private readonly HashSet<string> done = [];

    /// <inheritdoc />
    public void Order(params string[] paths)
    {
        foreach (string path in paths)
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

            if (ResourceLoader.LoadThreadedGetStatus(path, share) == ResourceLoader.ThreadLoadStatus.InProgress)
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
    public string PathOf(VaultArea area)
        => $"res://Assets/Vault/{area}.glb";

    /// <inheritdoc />
    public string PathOf(string prop)
        => $"res://Assets/Props/{prop}.glb";

    /// <inheritdoc />
    public Node3D? Make(string path)
    {
        if (!scenes.TryGetValue(path, out PackedScene? scene))
        {
            scene = ordered.Contains(path) ? ResourceLoader.LoadThreadedGet(path) as PackedScene : ResourceLoader.Exists(path) ? ResourceLoader.Load<PackedScene>(path) : null;
            scenes.Add(path, scene);
        }

        return scene?.Instantiate<Node3D>();
    }
}
