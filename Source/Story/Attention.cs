namespace Markwardt.MaximumMight;

/// <summary>Who looks at whom: at whoever talks, in a scene or in passing, at whom a minion is after, and, while the hero has nothing to do, at what is worth a look.</summary>
/// <param name="world">The world.</param>
/// <param name="dressing">What there is to see in the temple.</param>
internal sealed class Attention(World world, Dressing dressing)
{
    private readonly float calling = 22;
    private readonly float nearby = 7;
    private readonly float glance = 1.3f;
    private readonly float pause = 0.6f;
    private Actor? speaker;
    private Actor? answered;
    private Bubble? words;
    private float spoken;
    private float silent;
    private float restIn;
    private (Actor? Who, Vector3 Place)? sight;

    /// <summary>Lets somebody talk in a scene, to whoever has talked before, or nobody any more.</summary>
    /// <param name="who">Who, or null.</param>
    public void Attend(Actor? who)
    {
        answered = who is null ? null : speaker == who ? answered : speaker;
        speaker = who;
        words = null;
    }

    /// <summary>Lets somebody say something in passing.</summary>
    /// <param name="said">What, and who says it.</param>
    /// <param name="to">Whom it is meant for.</param>
    public void Hear(Bubble said, Actor? to)
        => (speaker, answered, words, spoken, silent) = (said.Who, to == said.Who ? null : to, said, 0, 0);

    /// <summary>Lets everybody look where they should.</summary>
    /// <param name="delta">The seconds that pass.</param>
    /// <param name="isScene">Whether a scene plays.</param>
    public void Advance(float delta, bool isScene)
    {
        spoken += delta;
        silent = words is { IsOver: true } ? silent + delta : 0;

        // Nobody looks away between two lines of the same talk.
        if (silent > pause)
        {
            Attend(null);
        }

        Vector3? seen = Muse(delta, isScene);

        foreach (Actor friend in world.Friends)
        {
            friend.Heeded = isScene ? Watched(friend) : Overheard(friend) ?? (friend == world.Hero ? seen : null);
        }

        foreach (Foe foe in world.Foes)
        {
            foe.Heeded = isScene ? Hunted(foe) : null;
        }
    }

    // Everybody looks at whoever talks, and whoever talks at the one he was told to look at or at the one he answers. What is neither near nor a person is looked at all the same when the story says so.
    private Vector3? Watched(Actor who)
    {
        if (!who.IsAlive)
        {
            return null;
        }

        Actor? other = null;

        // What lies far away is only a way to stand.
        if (who.Gaze is { } gaze && who.WayTo(gaze).Length() < 12)
        {
            other = At(who, gaze);

            if (other is null or Foe)
            {
                return other?.Figure.HeadPlace ?? gaze;
            }
        }

        other = who == speaker ? other ?? answered : speaker ?? other;
        return IsThere(other) && who.WayTo(other!.GlobalPosition).Length() < 12 ? other.Figure.HeadPlace : null;
    }

    // Whoever is spoken to looks back, and so do the hero and whoever stands by. On the run all of it is a glance, and nobody looks over his shoulder.
    private Vector3? Overheard(Actor who)
    {
        Actor? other = who == speaker ? answered : speaker;

        if (!who.IsAlive || !IsThere(other))
        {
            return null;
        }

        bool isMeant = who == speaker || who == answered || who == world.Hero;
        bool isRunning = who.Drive.Length() > 2;
        bool isNoticed = isRunning ? isMeant && spoken < glance : who.WayTo(other!.GlobalPosition).Length() < nearby || isMeant;
        return isNoticed && IsBefore(who, other!.GlobalPosition, calling, 1.3f) ? other.Figure.HeadPlace : null;
    }

    // Minions in a scene watch whom they are sent for, or whoever is the nearest before them. Those who only stand about or climb have seen nobody yet.
    private Vector3? Hunted(Foe foe)
    {
        if (!foe.IsAlive || foe.IsFlying || (foe.Gaze is null && foe.Errand is null && foe.Prey is null))
        {
            return null;
        }

        Actor? prey = foe.Gaze is { } gaze ? At(foe, gaze) : null;
        prey ??= world.Friends
            .Where(friend => friend.IsAlive && IsBefore(foe, friend.GlobalPosition, 18, 1.2f))
            .MinBy(friend => foe.WayTo(friend.GlobalPosition).Length() - (foe.Heeded is { } before && before.DistanceTo(friend.Figure.HeadPlace) < 0.6f ? 2 : 0));
        return prey?.Figure.HeadPlace;
    }

    // Whoever is left to himself looks at somebody or something now and then, and goes back to what he does when he stands in between.
    private Vector3? Muse(float delta, bool isScene)
    {
        Hero hero = world.Hero;
        restIn -= delta;

        if (isScene || hero.State != HeroState.Free || hero.IsAlert || hero.Drive.Length() > 0.1f || world.Camera.Target is not null || speaker is not null)
        {
            restIn = 3.5f;
            sight = null;
        }
        else if (restIn < 0)
        {
            sight = sight is null ? Find(hero) : null;
            restIn = sight is null ? 4 + (Random.Shared.NextSingle() * 4) : 2 + (Random.Shared.NextSingle() * 1.5f);
        }

        return sight is not { } found ? null : found.Who is null ? found.Place : IsThere(found.Who) ? found.Who.Figure.HeadPlace : null;
    }

    private (Actor? Who, Vector3 Place)? Find(Hero hero)
    {
        Vector3 eyes = hero.Figure.HeadPlace;
        List<(Actor? Who, Vector3 Place)> all = [.. dressing.Sights.Where(each => IsBefore(hero, each.Place, each.Far, 1.2f)).Select(each => ((Actor?)null, each.Place))];

        if (world.Comrades.Where(comrade => comrade.IsAlive && IsBefore(hero, comrade.GlobalPosition, 9, 1.3f)).MinBy(comrade => hero.WayTo(comrade.GlobalPosition).Length()) is { } mate)
        {
            all.Add((mate, mate.Figure.HeadPlace));
        }

        // What is far away only has to be free of what is close by.
        all.RemoveAll(each => world.Ray(eyes, eyes + ((each.Place - eyes) * 0.9f).LimitLength(14)) is not null);
        return all.Count == 0 ? null : all[Random.Shared.Next(all.Count)];
    }

    private Actor? At(Actor who, Vector3 place)
        => world.Friends.Concat(world.Foes).Where(each => each != who && each.IsAlive && each.GlobalPosition.DistanceTo(place) < 1.1f).MinBy(each => each.GlobalPosition.DistanceTo(place));

    private bool IsThere(Actor? who)
        => GodotObject.IsInstanceValid(who) && who!.IsAlive;

    private bool IsBefore(Actor who, Vector3 place, float far, float turn)
    {
        Vector3 way = who.WayTo(place);
        return way.Length() < far && way.AngleTo(who.Ahead) < turn;
    }
}
