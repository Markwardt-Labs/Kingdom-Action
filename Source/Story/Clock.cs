namespace Markwardt.KingdomAction;

/// <summary>The time of a world, which everything that waits in it waits by. When the world stands still, so do they.</summary>
internal sealed class Clock
{
    private readonly List<(Func<bool> IsDone, TaskCompletionSource Source)> waits = [];
    private bool isStopped;

    /// <summary>The seconds that have passed.</summary>
    public double Now { get; private set; }

    /// <summary>Waits until something is so.</summary>
    /// <param name="isDone">Tells whether it is.</param>
    /// <returns>A task that ends then.</returns>
    public Task Until(Func<bool> isDone)
    {
        TaskCompletionSource source = new();

        if (isStopped)
        {
            source.SetCanceled();
        }
        else if (isDone())
        {
            source.SetResult();
        }
        else
        {
            waits.Add((isDone, source));
        }

        return source.Task;
    }

    /// <summary>Waits for some time.</summary>
    /// <param name="seconds">The seconds.</param>
    /// <returns>A task that ends then.</returns>
    public Task Wait(float seconds)
    {
        double end = Now + seconds;
        return Until(() => Now >= end);
    }

    /// <summary>Lets time pass. Whoever has waited long enough goes on before this returns.</summary>
    /// <param name="delta">The seconds.</param>
    public void Advance(float delta)
    {
        Now += delta;

        // Those that go on may begin to wait again, and are not asked twice in the same moment.
        foreach ((Func<bool> isDone, TaskCompletionSource source) wait in waits.ToArray())
        {
            if (!isStopped && wait.isDone())
            {
                waits.Remove(wait);
                wait.source.SetResult();
            }
        }
    }

    /// <summary>Ends all waiting for good. Whoever waits is told that it is over.</summary>
    public void Stop()
    {
        isStopped = true;

        foreach ((Func<bool> _, TaskCompletionSource source) in waits.ToArray())
        {
            source.TrySetCanceled();
        }

        waits.Clear();
    }
}
