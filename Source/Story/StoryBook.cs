namespace Markwardt.MaximumMight;

/// <summary>All parts of the story, in order.</summary>
internal sealed class StoryBook
{
    /// <summary>The parts.</summary>
    public IReadOnlyList<IBeat> Beats { get; } =
    [
        new FallBeat(),
        new PathBeat(),
        new DoorsBeat(),
        new FirstBloodBeat(),
        new HoldingBeat(),
        new AloneBeat(),
        new LastBeat(),
        new RelicBeat(),
        new RebornBeat(),
        new MasonsBeat(),
        new ShaftBeat(),
        new GalleryBeat(),
        new QuarryBeat(),
        new LeapBeat(),
        new DawnBeat(),
        new CampBeat()
    ];

    /// <summary>Everything from a safe point on.</summary>
    /// <param name="point">The safe point.</param>
    /// <returns>The parts, at least the last of them.</returns>
    public IEnumerable<IBeat> From(StoryPoint point)
        => Beats.SkipWhile(beat => beat.Point < point).DefaultIfEmpty(Beats[^1]);
}
