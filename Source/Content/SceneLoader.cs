namespace Markwardt.MaximumMight;

/// <summary>Loads models in the background, and keeps them.</summary>
internal sealed class SceneLoader
{
    private readonly Dictionary<string, PackedScene?> scenes = [];
    private readonly HashSet<string> ordered = [];
    private readonly HashSet<string> done = [];

    // What stands in for the card where there is no display mixes up its meshes, and crashes now and then, when two threads make some at the same time.
    private readonly bool isAlone = DisplayServer.GetName() == "headless";

    /// <summary>Begins to load a model.</summary>
    /// <param name="path">Its place in the project.</param>
    public void Order(string path)
    {
        if (scenes.ContainsKey(path) || !ResourceLoader.Exists(path) || !ordered.Add(path))
        {
            return;
        }

        if (isAlone)
        {
            scenes.Add(path, ResourceLoader.Load<PackedScene>(path));
            return;
        }

        ResourceLoader.LoadThreadedRequest(path, nameof(PackedScene), true);
    }

    /// <summary>How much of what was ordered has been loaded.</summary>
    /// <returns>From zero to one.</returns>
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

    /// <summary>Whether a model can be had without waiting.</summary>
    /// <param name="path">Its place in the project.</param>
    /// <returns>Whether it is there, or is not in the project at all.</returns>
    public bool IsReady(string path)
        => scenes.ContainsKey(path) || !ResourceLoader.Exists(path) || (ordered.Contains(path) && ResourceLoader.LoadThreadedGetStatus(path) != ResourceLoader.ThreadLoadStatus.InProgress);

    /// <summary>Gives a model, and waits for it if it has to.</summary>
    /// <param name="path">Its place in the project.</param>
    /// <returns>The model, or null when it is not in the project.</returns>
    public PackedScene? Get(string path)
    {
        if (!scenes.TryGetValue(path, out PackedScene? scene))
        {
            scene = ordered.Contains(path) ? ResourceLoader.LoadThreadedGet(path) as PackedScene : ResourceLoader.Exists(path) ? ResourceLoader.Load<PackedScene>(path) : null;
            scenes.Add(path, scene);
        }

        return scene;
    }

    /// <summary>Lets go of a model, unless it is being loaded right now.</summary>
    /// <param name="path">Its place in the project.</param>
    /// <returns>Whether it is no longer kept.</returns>
    public bool Drop(string path)
    {
        if (!IsReady(path))
        {
            return false;
        }

        if (ordered.Contains(path))
        {
            // What was loaded on the other thread stays there until somebody takes it.
            Get(path);
        }

        scenes.Remove(path);
        ordered.Remove(path);
        done.Remove(path);
        return true;
    }
}
