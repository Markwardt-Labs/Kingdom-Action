namespace Markwardt.KingdomAction;

/// <summary>Everything the screens of the game share.</summary>
/// <param name="Settings">What the player has set.</param>
/// <param name="Graphics">Draws the picture as the player has set it.</param>
/// <param name="Keys">The input actions.</param>
/// <param name="Campaigns">The player's campaigns.</param>
/// <param name="Cast">Everybody in the game.</param>
/// <param name="Palette">The colors a hero can have.</param>
/// <param name="Levels">What each difficulty means.</param>
/// <param name="Places">What the parts of the story are called.</param>
/// <param name="Ui">The fonts and colors.</param>
/// <param name="Figures">Makes the bodies.</param>
/// <param name="Scenery">The models of places.</param>
/// <param name="Sounds">Where the sounds go.</param>
internal sealed record GameKit(ISettingsStore Settings, IGraphics Graphics, IInputBindings Keys, ICampaignStore Campaigns, ICastBook Cast, IPalette Palette, IDifficultyBook Levels, IPlaceNames Places, IUiKit Ui, IFigureStore Figures, ISceneryStore Scenery, ISounds Sounds)
{
    /// <summary>Makes the parts that menus are put together from.</summary>
    public Workbench Bench { get; } = new(Ui, Sounds);
}
