namespace Markwardt.MaximumMight;

/// <summary>The safe points of the story, in order. They are kept in campaigns, so new ones go at the end of a chapter with a number of their own and none is given another meaning.</summary>
internal enum StoryPoint
{
    /// <summary>The views of the capital, and the last camp before the temple.</summary>
    Fall = 0,

    /// <summary>The squad sets off up the path to the temple.</summary>
    Path = 5,

    /// <summary>The squad arrives before the great doors.</summary>
    Doors = 10,

    /// <summary>The first enemies catch up on the balcony of the great stair.</summary>
    FirstBlood = 20,

    /// <summary>The squad holds the platform of the causeway.</summary>
    HoldingTheLine = 30,

    /// <summary>The twins and the hero reach the undercroft.</summary>
    Alone = 40,

    /// <summary>The hero is the last of the squad.</summary>
    Last = 45,

    /// <summary>The hero alone, before the chamber of the relic.</summary>
    Relic = 50,

    /// <summary>The first fight in the new body.</summary>
    Reborn = 60,

    /// <summary>The way out begins: the traps of the ossuary.</summary>
    Traps = 70,

    /// <summary>The flooded cistern has been crossed.</summary>
    Causeway = 80,

    /// <summary>The platform on the causeway has been won back.</summary>
    Statue = 85,

    /// <summary>The foot of the great stair.</summary>
    Stair = 90,

    /// <summary>The hall of carvings.</summary>
    Carvings = 100,

    /// <summary>The last fight in the gatehall.</summary>
    Gatehall = 110,

    /// <summary>Out in the open, on the path to the camp.</summary>
    Dawn = 120,

    /// <summary>The campfire is lit. The end for now.</summary>
    Camp = 130
}
