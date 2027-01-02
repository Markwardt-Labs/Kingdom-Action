namespace Markwardt.MaximumMight;

/// <summary>Into the temple: the squad before the great doors, and the way down past the carvings.</summary>
internal sealed class DoorsBeat : IBeat
{
    /// <inheritdoc />
    public StoryPoint Point => StoryPoint.Doors;

    /// <inheritdoc />
    public Setting Setting => new(new Vector3(2.2f, 0, 8.6f), Compass.North, VaultState.Before) { Squad = [CastId.Fenn, CastId.Wat, CastId.Hob, CastId.Jory, CastId.Tam] };

    /// <inheritdoc />
    public void Prepare(Stage stage)
    {
    }

    /// <inheritdoc />
    public async Task Play(Stage stage)
    {
        await Arrive(stage);
        stage.Title(Point);
        stage.Chat((stage[CastId.Hob], "Should we knock first?"), (stage[CastId.Wat], "Go ahead, Hob. See who answers."));
        await stage.Offer(new Vector3(0, 1.6f, 0.2f), 3.4f, "Push the doors");
        await Enter(stage);
        await Descend(stage);
    }

    private async Task Arrive(Stage stage)
    {
        Hero hero = stage.Hero;
        Comrade fenn = stage[CastId.Fenn];
        Comrade wat = stage[CastId.Wat];
        Comrade hob = stage[CastId.Hob];
        Comrade jory = stage[CastId.Jory];
        Comrade tam = stage[CastId.Tam];
        stage.Open("arrival");
        stage.Kit.Sounds.Play(Tune.Descent, 2.5f);
        (Actor Who, Vector3 To)[] places =
        [
            (fenn, new Vector3(0.4f, 0, 6.2f)),
            (wat, new Vector3(-2, 0, 7.9f)),
            (hero, new Vector3(2.2f, 0, 8.6f)),
            (hob, new Vector3(3.9f, 0, 10.2f)),
            (jory, new Vector3(-3.7f, 0, 10.4f)),
            (tam, new Vector3(-2.6f, 0, 11.4f))
        ];

        foreach ((Actor who, Vector3 to) in places)
        {
            stage.Send(who, to, hero.JogSpeed, Compass.North);
        }

        stage.World.Sky.Lightning();
        stage.Kit.Sounds.Play(Noise.Thunder, -5);
        stage.Film(new Shot(new Vector3(-1.2f, 1.1f, 17.5f), new Vector3(0, 3.6f, 0)) { To = new Vector3(-0.8f, 1.5f, 14.6f), AtEnd = new Vector3(0, 5, 0), Seconds = 5.5f, Fov = 52 });
        await stage.Wait(2.2f);
        stage.World.Sky.Lightning();
        await stage.Wait(0.8f);
        stage.Kit.Sounds.Play(Noise.Thunder, -7);
        await stage.Wait(1.6f);
        stage.Film(new Shot(new Vector3(-1.9f, 1.72f, 3), new Vector3(1.1f, 1.5f, 9)) { To = new Vector3(-1.2f, 1.7f, 2.7f), Seconds = 14, Fov = 44 });
        await stage.Say(fenn, "Here we are. The Founder's Vault. Nobody alive has ever seen those doors open.");
        stage.Look(hob.GlobalPosition, fenn, wat);
        stage.Look(fenn.GlobalPosition, hob);
        stage.Film(new Shot(new Vector3(4.2f, 1.6f, 6.8f), new Vector3(3.8f, 1.35f, 10.2f)) { To = new Vector3(4.1f, 1.6f, 7.1f), Seconds = 6, Fov = 38 });
        await stage.Say(hob, "Maybe there's a good reason for that, ser.", Mood.Afraid);
        stage.Film(new Shot(new Vector3(0.7f, 1.6f, 10), new Vector3(-2, 1.3f, 7.9f)) { To = new Vector3(0.5f, 1.6f, 9.8f), Seconds = 6, Fov = 38 });
        await stage.Say(wat, "Calm down, Hob. It's just a door.");
        Vector3 aside = new(0.6f, 0, -0.65f);
        stage.Look(tam.GlobalPosition + aside, jory);
        stage.Look(jory.GlobalPosition + aside, tam);
        stage.Film(new Shot(new Vector3(-1.1f, 1.6f, 8.6f), new Vector3(-3.15f, 1.4f, 10.9f)) { To = new Vector3(-1.2f, 1.6f, 8.75f), Seconds = 8, Fov = 38 });
        await stage.Say(jory, "Tam says he's not scared.", Mood.Happy);
        await stage.Say(tam, "I didn't say anything.");
        await stage.Say(jory, "You've got your scared face on, though.", Mood.Sly);
        stage.Look(jory.GlobalPosition, fenn);
        stage.Film(new Shot(new Vector3(-0.9f, 1.65f, 8.9f), new Vector3(0.4f, 1.5f, 6.2f)) { To = new Vector3(-0.8f, 1.65f, 8.7f), Seconds = 9, Fov = 36 });
        await stage.Say(fenn, "You know, your father asked me to leave one of you at home. I couldn't pick. And I knew the other one would follow us anyway.", Mood.Happy);
        stage.Film(new Shot(new Vector3(-1.1f, 1.6f, 8.6f), new Vector3(-3.15f, 1.4f, 10.9f)) { Seconds = 8, Fov = 38 });
        await stage.Say(tam, "He wanted to keep me. I'm his favorite.");
        await stage.Say(jory, "Funny. He told me I was his favorite.", Mood.Sly);
        stage.Look(new Vector3(2.2f, 0, 8.6f), fenn);
        stage.Film(new Shot(new Vector3(2.9f, 1.65f, 6.2f), new Vector3(2.2f, 1.5f, 8.6f)) { To = new Vector3(2.85f, 1.65f, 6.35f), Seconds = 7, Fov = 36 });
        await stage.Say(hero, "What if there's nothing in there, ser?");
        stage.Film(stage.Over(new Vector3(2.2f, 0, 8.6f), new Vector3(0.4f, 0, 6.2f)));
        await stage.Say(fenn, $"Then at least we'll be out of the wind for a while. Come on, {stage.HeroName}. Help me with these doors.", Mood.Happy);
        stage.Close(1.2f);
        March march = new(stage.World, [new(0.4f, 0, 6.2f), new(-0.6f, 0, 2.6f)],
        [
            (fenn, 0, new Vector3(-1.2f, 0, 1.3f)),
            (wat, 0, new Vector3(-2.6f, 0, 4.4f)),
            (hob, 0, new Vector3(2.8f, 0, 4.8f)),
            (jory, 0, new Vector3(-1.2f, 0, 5.8f)),
            (tam, 0, new Vector3(0.4f, 0, 6.2f))
        ]);
        _ = stage.Lead(march, _ => false);
    }

    private async Task Enter(Stage stage)
    {
        Hero hero = stage.Hero;
        Comrade fenn = stage[CastId.Fenn];
        Comrade wat = stage[CastId.Wat];
        Comrade hob = stage[CastId.Hob];
        Comrade jory = stage[CastId.Jory];
        Comrade tam = stage[CastId.Tam];
        stage.Open("doors");
        hero.Figure.Arm(false);
        fenn.Figure.Arm(false);
        stage.Send(wat, new Vector3(-2.6f, 0, 4.4f), 3, Compass.North);
        stage.Send(hob, new Vector3(2.8f, 0, 4.8f), 3, Compass.North);
        stage.Send(jory, new Vector3(-1.2f, 0, 5.8f), 3, Compass.North);
        stage.Send(tam, new Vector3(0.4f, 0, 6.2f), 3, Compass.North);
        stage.Send(fenn, new Vector3(-1.2f, 0, 0.55f), 3, Compass.North);
        stage.Film(new Shot(new Vector3(3.6f, 1.3f, 4.4f), new Vector3(0, 2, 0)) { To = new Vector3(3, 1.4f, 3.6f), Seconds = 5, Fov = 46 });
        await stage.Go(hero, new Vector3(1.2f, 0, 0.55f), 2.4f, Compass.North);
        hero.Stance = fenn.Stance = "Push";
        await stage.Wait(0.9f);
        stage.Kit.Sounds.Play(Noise.ManEffort, hero.GlobalPosition);
        stage.Dressing.Doors.Swing(1, stage.IsSkipping ? 0.01f : 4.6f);
        await stage.Wait(0.7f);
        stage.Film(new Shot(new Vector3(0, 0.9f, -9.5f), new Vector3(0, 2.1f, 0)) { To = new Vector3(0, 1.5f, -7.6f), Seconds = 5.5f, Fov = 48 });
        stage.World.Seen = VaultArea.Gatehall;
        stage.World.Refresh();
        await stage.Wait(2.6f);
        hero.Stance = fenn.Stance = null;
        stage.World.Sky.Lightning();
        await stage.Wait(1.2f);
        stage.Kit.Sounds.Play(Noise.WarHorn, -5);
        stage.Look(new Vector3(0, 0, 40), wat, hob, jory, tam, fenn, hero);
        await stage.Wait(1.5f);
        stage.World.Seen = null;
        stage.World.Refresh();
        hero.Figure.Arm(true);
        fenn.Figure.Arm(true);
        stage.Film(new Shot(new Vector3(-3.6f, 1.65f, 7.4f), new Vector3(-2.4f, 1.5f, 4.4f)) { Blend = 0, To = new Vector3(-3.5f, 1.65f, 7.15f), Seconds = 6, Fov = 40 });
        await stage.Say(wat, "That's one of the Chain King's horns. They've found us.", Mood.Grim);
        stage.Film(new Shot(new Vector3(-0.2f, 1.65f, 3.4f), new Vector3(-1.2f, 1.55f, 0.55f)) { Seconds = 4, Fov = 38 });
        await stage.Say(fenn, "Everyone inside. Quickly!", Mood.Grim);
        stage.World.Seen = VaultArea.Gatehall;
        stage.World.Refresh();
        stage.Film(new Shot(new Vector3(3.6f, 1.6f, -8.4f), new Vector3(0, 1.6f, -1)) { To = new Vector3(3.2f, 1.9f, -9.4f), Seconds = 9, Fov = 50 });
        stage.Send(wat, new Vector3(-2.4f, 0, -7.4f), hero.JogSpeed, Compass.North);
        stage.Send(jory, new Vector3(-3.1f, 0, -6), hero.JogSpeed, Compass.North);
        stage.Send(tam, new Vector3(-0.8f, 0, -8.6f), hero.JogSpeed, Compass.North);
        stage.Send(hob, new Vector3(2.6f, 0, -6), hero.JogSpeed, Compass.South);
        stage.Send(hero, new Vector3(0.9f, 0, -5.4f), hero.JogSpeed, Compass.South);

        // He is the last one through.
        await stage.Wait(0.8f);
        await stage.Go(fenn, new Vector3(-1, 0, -4.6f), hero.JogSpeed, Compass.South);
        stage.Dressing.Doors.Swing(0, stage.IsSkipping ? 0.01f : 2.2f);
        await stage.Wait(2.2f);

        // Whoever skips the scene while they still close must not slip out between them.
        stage.Dressing.Doors.Swing(0, 0.01f);

        if (!stage.IsSkipping)
        {
            stage.Kit.Sounds.Play(Noise.DoorSlam, new Vector3(0, 2, -0.6f));
            stage.World.Camera.Shake(0.5f);
            stage.World.Effects.Dust(new Vector3(0, 0, -1.4f), 2);
        }

        await stage.Wait(0.8f);
        stage.Look(fenn.GlobalPosition, hob, hero);
        stage.Film(new Shot(new Vector3(1.3f, 1.65f, -4), new Vector3(2.6f, 1.55f, -6)) { To = new Vector3(1.4f, 1.65f, -4.15f), Seconds = 7, Fov = 40 });
        await stage.Say(hob, "Great. Now we're locked in here, with whatever lives in here.", Mood.Afraid);
        stage.Look(hob.GlobalPosition, fenn);
        stage.Film(new Shot(new Vector3(1.1f, 1.65f, -4), new Vector3(-1, 1.55f, -4.6f)) { To = new Vector3(0.95f, 1.65f, -4.05f), Seconds = 7, Fov = 38 });
        await stage.Say(fenn, "And they're locked out there. I'd call that a good trade, Hob.", Mood.Happy);
        stage.Look(wat.GlobalPosition, fenn);
        stage.Look(fenn.GlobalPosition, wat);
        stage.Film(stage.Over(wat.GlobalPosition, fenn.GlobalPosition, -0.7f));
        await stage.Say(fenn, "How's the leg, Wat? You can lean on me if you need to.", Mood.Calm);
        stage.Film(stage.Over(fenn.GlobalPosition, wat.GlobalPosition));
        await stage.Say(wat, "It hurts, ser. But I can walk.", Mood.Grim);
        stage.World.Seen = null;
        stage.Close(1.1f, Compass.North);
    }

    private async Task Descend(Stage stage)
    {
        Hero hero = stage.Hero;
        Comrade fenn = stage[CastId.Fenn];
        Comrade wat = stage[CastId.Wat];
        Comrade hob = stage[CastId.Hob];
        Comrade jory = stage[CastId.Jory];
        March march = new(stage.World, [new(0, 0, -4), new(0, 0, -20), new(0, -3, -28), new(0, -6, -36), new(0, -6, -60), new(0, -6, -82), new(-3, -6, -84.3f), new(-9, -6, -84.4f)],
        [
            (fenn, 0, new Vector3(-11.6f, -6, -85)),
            (wat, -0.8f, new Vector3(-10.4f, -6, -83.8f)),
            (hob, 0.8f, new Vector3(-9, -6, -85)),
            (jory, -0.8f, new Vector3(-7.6f, -6, -83.8f)),
            (stage[CastId.Tam], 0.8f, new Vector3(-6.4f, -6, -85))
        ]);
        Task led = stage.Lead(march, place => place.Z < -82.6f);
        stage.Chat((hob, "Wait. Who lit the torches?"), (wat, "Don't ask, Hob. Just keep moving."));
        await stage.Reach(place => place.Z < -38);
        stage.Chat((jory, "Look at that carving. Why are the giants running?"), (fenn, "They're scared of what he's holding. That's our relic."));
        await led;
    }
}
