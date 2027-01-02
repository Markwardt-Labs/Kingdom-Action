namespace Markwardt.MaximumMight;

/// <summary>Reborn: the first fight in the new body, one or two at a time, and then all of them, until the temple comes down and leaves only one way out.</summary>
internal sealed class RebornBeat : IBeat
{
    private readonly DomeBook dome = new();

    // Where it fell when there was nothing left in it.
    private readonly Vector3 relic = new(35.3f, -34.86f, -287.1f);

    /// <inheritdoc />
    public StoryPoint Point => StoryPoint.Reborn;

    /// <inheritdoc />
    public Setting Setting => new(new Vector3(34, -35, -288), Compass.South, VaultState.After);

    /// <inheritdoc />
    public void Prepare(Stage stage)
    {
        stage.Kit.Sounds.Play(Tune.Champion);
        Drop(stage);
    }

    /// <inheritdoc />
    public async Task Play(Stage stage)
    {
        Hero hero = stage.Hero;
        IInputBindings keys = stage.Kit.Keys;
        stage.Bar(new Vector3(34, -36, -269), new Vector3(7, 5, 0.6f), "Leave? I'm just getting started.");
        Foe[] brave = await Meet(stage);
        int blows = 0;
        int heavies = 0;
        hero.Struck += Count;
        stage.Rouse(brave);
        stage.Hint("Attack, and keep attacking", keys.Light);
        await stage.Beat(brave);
        await stage.World.Clock.Wait(0.5f);
        stage.Muse("Oh, I could get used to this.");
        Foe[] two = From(stage, 2);
        stage.Rouse(two);
        heavies = 0;
        stage.Hint("Heavy attack", keys.Heavy);
        await stage.World.Clock.Until(() => heavies > 0 || two.All(foe => !foe.IsAlive));
        await stage.World.Clock.Wait(0.6f);
        stage.Hint("End a combo with a heavy attack", keys.Light, keys.Light, keys.Heavy);
        await stage.Beat(two);
        Foe[] rest = From(stage, 5);
        stage.Rouse(rest);
        _ = stage.Teach("Dodge", () => hero.State == HeroState.Dodge, 14, keys.Dodge);
        await stage.Beat(rest);
        hero.Struck -= Count;
        await stage.World.Clock.Wait(0.6f);
        await Wake(stage);
        await Smash(stage);
        await stage.Reach(place => new Vector2(place.X - 34, place.Z + 290).Length() > 25);

        void Count(Blow blow)
        {
            blows++;
            heavies += blow.IsHeavy ? 1 : 0;
        }
    }

    /// <summary>Leaves the chamber as it is once he is out of it: the relic on the floor, the way in buried, and the door in pieces.</summary>
    /// <param name="stage">What the story is told with.</param>
    public void Abandon(Stage stage)
    {
        Drop(stage);
        stage.Dressing.Entrance.Shut();
        stage.Dressing.Door.Smash(true);
    }

    private void Drop(Stage stage)
        => stage.Dressing.Relic.Lay(relic, new Vector3(0.5f, 0.4f, 1.3f));

    private async Task<Foe[]> Meet(Stage stage)
    {
        Hero hero = stage.Hero;
        stage.Open("his turn");
        stage.Put(hero, new Vector3(34, -35, -288), Compass.South);

        // He is looked at first, so that the one who comes down does so behind the picture.
        stage.Film(new Shot(new Vector3(34.8f, -33.2f, -284.8f), new Vector3(34, -33.4f, -288)) { Blend = 0, Seconds = 3, Fov = 36 });
        Foe[] foes = stage.Bring((CastId.Rusher, new Vector3(34.4f, -36, -275.6f), Compass.North));
        stage.Send(foes[0], new Vector3(34.2f, -36, -280.2f), 4.4f, Compass.North);
        await stage.Wait(0.7f);
        stage.Film(new Shot(new Vector3(32.6f, -32.9f, -290), new Vector3(34.2f, -34.6f, -281)) { Seconds = 4, Fov = 42 });
        await stage.Until(() => foes[0].Errand is null);
        await stage.Wait(0.5f);
        foes[0].Figure.Face.Mood = Mood.Afraid;
        stage.Film(new Shot(new Vector3(33.7f, -34.7f, -278.5f), new Vector3(34, -33.7f, -288)) { Seconds = 6, Fov = 34 });
        await stage.Wait(0.9f);
        await stage.Say(hero, "What's wrong? You were so brave a minute ago.", Mood.Happy);
        stage.Close(0.8f, Compass.South);
        return foes;
    }

    // They still come the way the first ones came, each through the opening that is the farthest behind him.
    private Foe[] From(Stage stage, int count)
    {
        Hero hero = stage.Hero;
        DomeHole[] holes = [.. dome.Holes.OrderBy(hole => hero.Ahead.Dot(hero.WayTo(hole.Landing).Normalized()))];
        List<Foe> foes = [];

        for (int index = 0; index < count; index++)
        {
            DomeHole hole = holes[index % holes.Length];
            Foe foe = stage.Hang((CastId.Rusher, hole.Start, 0))[0];
            foe.PlungeIn(hole.Rim, hole.Landing, index * 0.3f);
            foes.Add(foe);
        }

        return [.. foes];
    }

    // The mountain wants its hall back, and begins with the way he came by.
    private async Task Wake(Stage stage)
    {
        Hero hero = stage.Hero;
        Rockfall entrance = stage.Dressing.Entrance;
        MasonsDoor door = stage.Dressing.Door;
        stage.Open("the vault wakes");

        // What he came for is still here, and it is not what it was.
        stage.Put(hero, new Vector3(34.2f, -35, -286.1f), Compass.North);
        stage.Look(relic, hero);
        stage.Film(new Shot(new Vector3(37.4f, -33.9f, -289.1f), new Vector3(34.5f, -34.05f, -286.4f)) { Blend = 0, To = new Vector3(37.25f, -33.9f, -288.95f), Seconds = 9, Fov = 52 });
        await stage.Wait(1.2f);
        await stage.Say(hero, "The relic's gone dark. Whatever was in there, it's in me now.", Mood.Calm);
        stage.Put(hero, new Vector3(34, -36, -278.5f), Compass.South);
        stage.Kit.Sounds.Play(Tune.Escape, 2);
        stage.Dressing.Life.Quake(1.4f);
        stage.Film(new Shot(new Vector3(34.6f, -35.3f, -274.6f), new Vector3(34, -33.8f, -279)) { Blend = 0, AtEnd = new Vector3(34, -31.6f, -281), Seconds = 3, Fov = 52 });
        await stage.Wait(1.6f);
        stage.Film(new Shot(new Vector3(34.9f, -34.35f, -276), new Vector3(34, -34.35f, -278.5f)) { Seconds = 4, Fov = 40 });
        await stage.Say(hero, "Time to go.", Mood.Calm);
        stage.Send(hero, new Vector3(34, -36, -275.4f), hero.JogSpeed, Compass.South);
        stage.Film(new Shot(new Vector3(36.3f, -33.6f, -283.6f), new Vector3(34, -34, -270)) { To = new Vector3(36.1f, -33.7f, -282.9f), Seconds = 5, Fov = 46 });
        await stage.Wait(0.7f);
        stage.Dressing.Life.Quake(1.5f);

        if (stage.IsSkipping)
        {
            entrance.Shut();
        }
        else
        {
            entrance.Drop();
        }

        await stage.Wait(0.5f);
        stage.Send(hero, new Vector3(34.4f, -36, -279.4f), hero.JogSpeed * 1.3f, Compass.South);
        await stage.Until(() => entrance.IsShut);

        // Whoever skips the scene while the rocks still fall must not run back under them and be shut out.
        entrance.Shut();
        await stage.Wait(0.9f);
        stage.Film(new Shot(new Vector3(33.2f, -34.3f, -276.6f), new Vector3(34.4f, -34, -279.4f)) { Seconds = 7, Fov = 42 });
        await stage.Say(hero, "All right. Not that way.", Mood.Calm);
        stage.Look(door.GlobalPosition, hero);
        stage.Film(new Shot(new Vector3(33, -33, -283), door.GlobalPosition + new Vector3(0, 1.9f, 0)) { To = new Vector3(37.4f, -33.8f, -295.4f), Seconds = 4, Fov = 42 });
        await stage.Wait(1.4f);
        await stage.Say(hero, "What about that old wooden door? It has to lead somewhere.", Mood.Calm);
        stage.Dressing.Life.IsQuaking = true;
        stage.Unbar();
        stage.Close(1, Compass.North);
        _ = stage.Teach("Hold to sprint", () => hero.Drive.Length() > 8, 9, stage.Kit.Keys.Sprint);
    }

    // It bears one blow, which is one more than most doors would.
    private async Task Smash(Stage stage)
    {
        Hero hero = stage.Hero;
        MasonsDoor door = stage.Dressing.Door;
        int blows = 0;
        float impact = 0;
        hero.Struck += Hit;
        await stage.World.Clock.Until(() => IsAt(4.5f) || blows > 0);
        stage.Hint("Smash the door", stage.Kit.Keys.Heavy);
        await stage.World.Clock.Until(() => blows > 0);

        if (blows < 2)
        {
            await stage.World.Clock.Wait(impact);
            door.Jolt();
            await stage.World.Clock.Until(() => blows > 1);
        }

        await stage.World.Clock.Wait(impact);
        hero.Struck -= Hit;
        stage.Unhint();
        door.Jolt();
        await stage.World.Clock.Wait(0.3f);
        await Charge(stage, door);
        stage.Muse("That was solid oak, and I barely felt it!");

        void Hit(Blow blow)
        {
            if (IsAt(3.2f))
            {
                blows += blow.IsHeavy ? 2 : 1;
                impact = (blow.Impacts[0] - blow.From) / blow.Speed;
            }
        }

        bool IsAt(float reach)
            => hero.IsAlive && hero.WayTo(door.GlobalPosition).Length() < reach && hero.Ahead.Dot(-door.Inward) > 0.3f;
    }

    // The sword has only loosened it. The rest is done by the man.
    private async Task Charge(Stage stage, MasonsDoor door)
    {
        Hero hero = stage.Hero;
        Vector3 way = -door.Inward;
        Vector3 aside = new(way.Z, 0, -way.X);
        Vector3 foot = door.GlobalPosition;
        Vector3 start = foot - (way * 2.03f);
        stage.Open("the wooden door");
        stage.Put(hero, start, MathF.Atan2(way.X, way.Z));

        // From the dark on the other side, where nobody has been for a very long time.
        stage.Film(new Shot(foot + (way * 4.4f) + (aside * 0.9f) + new Vector3(0, 0.9f, 0), foot + new Vector3(0, 1.6f, 0)) { Blend = 0, To = foot + (way * 4) + (aside * 0.8f) + new Vector3(0, 1, 0), Seconds = 1.6f, Fov = 50 });
        await stage.Wait(0.35f);
        _ = stage.Perform(hero, "DoorSmash", true);
        stage.Fly(hero,
            new Flight(start, 0.18f) { IsSteady = true },
            new Flight(start + (way * 1.33f), 0.44f) { IsSteady = true },
            new Flight(start + (way * 2.6f), 0.4f) { IsSteady = true });
        stage.Kit.Sounds.Play(Noise.ManRoar, start, 1);
        await stage.Wait(0.62f);
        door.Smash(stage.IsSkipping);
        stage.Slow(0.3f);
        await stage.Wait(0.24f);
        stage.Slow(1);
        await stage.Until(() => !hero.IsFlying);
        await stage.Wait(0.35f);
        hero.Figure.Motion.Rest(0.25f);
        stage.Close(0.7f, MathF.Atan2(way.X, way.Z));
    }
}
