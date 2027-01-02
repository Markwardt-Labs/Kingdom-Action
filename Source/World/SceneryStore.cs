namespace Markwardt.MaximumMight;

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
    private readonly SceneLoader loader = new();

    /// <inheritdoc />
    public void Order(params string[] paths)
        => paths.ToList().ForEach(loader.Order);

    /// <inheritdoc />
    public float Progress()
        => loader.Progress();

    /// <inheritdoc />
    public string PathOf(VaultArea area)
        => $"res://Assets/Vault/{area}.glb";

    /// <inheritdoc />
    public string PathOf(string prop)
        => $"res://Assets/Props/{prop}.glb";

    /// <inheritdoc />
    public Node3D? Make(string path)
        => loader.Get(path)?.Instantiate<Node3D>();
}
