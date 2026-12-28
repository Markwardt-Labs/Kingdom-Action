namespace Markwardt.KingdomAction;

/// <summary>Tests the time of a world.</summary>
/// <param name="testScene">The scene the tests run in.</param>
internal sealed class ClockTests(Node testScene) : TestClass(testScene)
{
    private readonly Clock clock = new();

    /// <summary>Waiting ends when the time has come, and not before.</summary>
    [Test]
    public void WaitsAsLongAsAsked()
    {
        Clock own = new();
        Task wait = own.Wait(1);
        own.Advance(0.6f);
        wait.IsCompleted.ShouldBeFalse();
        own.Advance(0.6f);
        wait.IsCompletedSuccessfully.ShouldBeTrue();
        own.Now.ShouldBe(1.2, 0.0001);
    }

    /// <summary>What is so already is not waited for.</summary>
    [Test]
    public void DoesNotWaitForWhatIsSo()
        => clock.Until(() => true).IsCompletedSuccessfully.ShouldBeTrue();

    /// <summary>Whoever goes on waits again without being asked twice in the same moment.</summary>
    [Test]
    public void AsksEveryWaitOncePerStep()
    {
        Clock own = new();
        int steps = 0;

        async Task Walk()
        {
            while (true)
            {
                await own.Wait(0);
                await own.Until(() => own.Now > steps);
                steps++;
            }
        }

        _ = Walk();
        own.Advance(1);
        steps.ShouldBe(1);
        own.Advance(1);
        steps.ShouldBe(2);
        own.Stop();
    }

    /// <summary>A world that is left behind lets nobody go on.</summary>
    [Test]
    public void EndsAllWaitingWhenStopped()
    {
        Clock own = new();
        Task before = own.Wait(5);
        own.Stop();
        before.IsCanceled.ShouldBeTrue();
        own.Wait(1).IsCanceled.ShouldBeTrue();
    }
}
