namespace Markwardt.KingdomAction;

/// <summary>A part of the story, from one safe point to the next.</summary>
internal interface IBeat
{
    /// <summary>The safe point it begins with.</summary>
    StoryPoint Point { get; }

    /// <summary>How it begins.</summary>
    Setting Setting { get; }

    /// <summary>Puts there what belongs to it, before anybody sees it.</summary>
    /// <param name="stage">What the story is told with.</param>
    void Prepare(Stage stage);

    /// <summary>Tells it.</summary>
    /// <param name="stage">What the story is told with.</param>
    /// <returns>A task that ends when the next part is to begin.</returns>
    Task Play(Stage stage);
}
