namespace Markwardt.MaximumMight;

/// <summary>The last fight of Ser Aldous: what he and the headsman do to each other at the foot of the great stair, from the challenge to the blow that ends it.</summary>
/// <param name="stage">What the story is told with.</param>
/// <param name="knight">The knight.</param>
/// <param name="giant">The headsman.</param>
internal sealed class LastStand(Stage stage, Comrade knight, Foe giant)
{
    private readonly float ground = -30;

    // Whatever the giant broke on his way down lets in some light.
    private readonly SpotLight3D shaft = new()
    {
        Position = new Vector3(2, -11, -93),
        LightColor = new Color(1, 0.86f, 0.7f),
        LightEnergy = 9,
        SpotRange = 34,
        SpotAngle = 24,
        SpotAttenuation = 0.4f,
        SpotAngleAttenuation = 0.8f,
        LightVolumetricFogEnergy = 1.2f,
        ShadowEnabled = true
    };

    /// <summary>Plays the first half: the challenge, and everything a master of the sword can do.</summary>
    /// <returns>A task that ends when the knight lies on the ground for the first time.</returns>
    public async Task Fight()
    {
        if (!stage.IsSkipping)
        {
            stage.World.Add(shaft);
            shaft.LookAt(new Vector3(0, ground, -100.6f), Vector3.Forward);
        }

        await Challenge();
        await Dodge();
        await Slide();
        await Bind();
        await Fling();
    }

    /// <summary>Plays the second half: he gets up once more.</summary>
    /// <returns>A task that ends when he lies dead.</returns>
    public async Task Fall()
    {
        Shot(new(4.6f, -29.4f, -95.6f), new(0.1f, -28.1f, -99.6f), 5, 44, new(4.3f, -29.4f, -95.9f));
        Pose(knight, "Ready");
        Pose(giant, "Ready");
        Free();
        await stage.Wait(0.5f);

        // Everything he has left, in one leap.
        Do(knight, "LeapCut");
        await stage.Wait(0.4f);
        Move(knight, new Flight(At(0.3f, -99.6f), 0.46f) { Height = 1.7f });
        await stage.Wait(0.2f);
        stage.Slow(0.35f);
        await stage.Wait(0.26f);
        stage.Slow(1);
        Do(giant, "HelmHit");
        Cut(giant, 2.2f, 1.4f);
        await stage.Wait(0.75f);
        Shot(new(3.4f, -28.6f, -100.6f), new(0.1f, -28.3f, -98.6f), 4, 44, new(2.9f, -28.9f, -100.9f));
        Move(knight, new Flight(At(0.2f, -99.9f), 0.4f) { IsSteady = true });
        await stage.Wait(0.3f);
        Sound(Noise.FoeGrowl, giant.GlobalPosition, 7, giant.Kind.Pitch * 0.85f);
        Do(giant, "Execute", true);
        Do(knight, "Lock");
        await stage.Wait(1.38f);
        stage.Slow(0.4f);
        await stage.Wait(0.3f);
        stage.Slow(1);

        // The stroke that nothing stops.
        if (stage.IsSkipping)
        {
            stage.Put(knight, At(0.2f, -101.3f), Compass.South);
            stage.Put(giant, At(0, -97.6f), Compass.North);
            knight.LieDead("LastBlow");
            shaft.QueueFree();
            return;
        }

        stage.World.Pound(At(0.3f, -100.2f), 1.8f);
        stage.World.Show(HitResult.Killed, knight.Middle, Vector3.Forward, true);
        stage.World.Camera.Shake(1.4f);
        knight.Die("LastBlow");
        Move(knight, new Flight(At(0.2f, -101.3f), 0.5f) { IsSteady = true });
        await stage.Wait(0.5f);
        stage.Film(new Shot(new(2.9f, -28.9f, -98.4f), new(0.3f, -28.9f, -101.2f)) { To = new(2.6f, -29.3f, -98.5f), AtEnd = new(0.6f, -29.6f, -101.2f), Seconds = 3, Fov = 42 });
        await stage.Wait(2.9f);
        shaft.QueueFree();
    }

    private async Task Challenge()
    {
        stage.Look(giant.GlobalPosition, knight);
        stage.Look(knight.GlobalPosition, giant);
        Shot(new(1.9f, -28.7f, -99.7f), new(0, -28.4f, -103), 6, 40, new(1.5f, -28.6f, -100.2f));
        Do(knight, "Challenge");
        await stage.Say(knight, "Over here, you ugly brute! If you want them, you'll have to get through me!", Mood.Grim, BubbleShape.Shout);
        Shot(new(-1.2f, -28.2f, -105), new(0.3f, -27.8f, -95), 5, 40, new(-1, -28.2f, -104.4f));
        Do(giant, "Laugh");
        Sound(Noise.FoeGrowl, giant.GlobalPosition, 6, giant.Kind.Pitch);
        await stage.Wait(1.7f);
        Free();
    }

    // The axe goes into the floor where he stood, and he makes use of it.
    private async Task Dodge()
    {
        Shot(new(7.4f, -28.9f, -100.4f), new(0, -28.6f, -100.6f), 3.4f, 48, new(6.4f, -29, -101.4f));
        giant.Figure.Motion.Rest(0.15f);
        stage.Send(giant, At(0, -99.6f), 5, Compass.North);
        await stage.Wait(0.55f);
        giant.Stay();
        Free();
        Do(giant, "Slam");
        Sound(Noise.FoeAttack, giant.GlobalPosition, 4, giant.Kind.Pitch);
        Move(giant, new Flight(At(0, -100.4f), 0.6f) { IsSteady = true });
        await stage.Wait(0.55f);
        Do(knight, "EvadeBack");
        Sound(Noise.ManEffort, knight.GlobalPosition, 0, knight.Member.Pitch);
        Move(knight, new Flight(At(0.4f, -106.2f), 0.5f) { Height = 0.5f });
        await stage.Wait(0.3f);
        Split(At(0, -102.8f), 2);
        await stage.Wait(0.3f);

        // In, twice across the helmet, and out again.
        Do(knight, "SpinCut");
        Move(knight, new Flight(At(0.9f, -102.3f), 0.38f) { Height = 0.25f });
        Shot(new(-3.4f, -28.5f, -104), new(0.4f, -28.3f, -101.2f), 3, 44, new(-3, -28.4f, -103.6f));
        await stage.Wait(0.5f);
        Cut(giant, 2, 1);
        Do(giant, "HelmHit");
        await stage.Wait(0.28f);
        Cut(giant, 1.6f, 1);
        await stage.Wait(0.45f);
        Move(knight, new Flight(At(1.2f, -104.8f), 0.35f) { IsSteady = true });
        await stage.Wait(0.35f);
    }

    // Two full turns of the axe: over the first he leans, under the second he slides.
    private async Task Slide()
    {
        Shot(new(0.6f, -24.6f, -107.6f), new(0.3f, -29, -102), 3.4f, 50, new(0.4f, -25.2f, -107));
        knight.Face(giant.GlobalPosition);
        giant.Face(knight.GlobalPosition);
        Do(giant, "Whirl");
        Sound(Noise.SwingHeavy, giant.GlobalPosition, 4, 0.7f);
        Move(giant, new Flight(At(0.4f, -102.6f), 1.5f) { IsSteady = true });
        await stage.Wait(0.32f);
        Do(knight, "Evade");
        Move(knight, new Flight(At(-1.1f, -106.2f), 0.5f) { Height = 0.2f });
        await stage.Wait(0.55f);
        Sound(Noise.SwingHeavy, giant.GlobalPosition, 4, 0.65f);
        knight.Face(giant.GlobalPosition);
        Shot(new(-5.6f, -29.5f, -103), new(-0.1f, -29.1f, -102.8f), 3, 40, new(-4.8f, -29.5f, -101.8f));
        Do(knight, "SlideCut");
        Move(knight, new Flight(At(-0.9f, -99), 0.85f) { IsSteady = true });
        await stage.Wait(0.22f);
        stage.Slow(0.22f);
        await stage.Wait(0.2f);
        stage.Slow(1);
        await stage.Wait(0.1f);
        Cut(giant, 0.6f, 1.3f);
        Do(giant, "KneeHit");
        Sound(Noise.FoeHurt, giant.GlobalPosition, 4, giant.Kind.Pitch);
        await stage.Wait(0.75f);
        knight.Face(giant.GlobalPosition);
    }

    // He leaps on the kneeling giant, who catches the blade on the shaft of his axe.
    private async Task Bind()
    {
        Shot(new(5.4f, -28.2f, -98), new(0, -28.4f, -101), 2.4f, 46, new(4.8f, -28.3f, -98.6f));
        giant.Face(knight.GlobalPosition);
        await stage.Wait(0.15f);
        Do(knight, "LeapCut");
        await stage.Wait(0.42f);
        Move(knight, new Flight(At(0, -100.4f), 0.46f) { Height = 1.5f });
        await stage.Wait(0.44f);
        stage.Put(giant, At(0.1f, -102.61f), Compass.South);
        Clash(1.9f);
        Pose(knight, "Lock");
        Pose(giant, "Lock");
        knight.Figure.Motion.Rest(0.08f);
        giant.Figure.Motion.Rest(0.08f);
        knight.Face(giant.GlobalPosition);
        Shot(new(-3.9f, -28.7f, -100.5f), new(0, -28.35f, -101.5f), 6, 42, new(-3.1f, -28.6f, -100.9f));

        for (int index = 0; index < 5; index++)
        {
            await stage.Wait(0.26f);
            stage.World.Effects.Play(Burst.Sparks, Between(1.8f), Vector3.Up, null, 0.6f);
            stage.World.Camera.Shake(0.22f);
        }

        await stage.Say(knight, "I've lost enough friends... to your kind. You're not getting... any more!", Mood.Grim);
        Do(knight, "LockBreak");
        await stage.Wait(0.3f);
        Do(giant, "LockBroken");
        Clash(2);
        Move(giant, new Flight(At(0, -104.2f), 0.5f) { IsSteady = true });
        Pose(knight, "Ready");
        Pose(giant, "Ready");
        await stage.Wait(0.4f);

        // Four cuts before the giant has his axe back between them.
        Shot(new(3.8f, -28.8f, -101.6f), new(0, -28.4f, -103.2f), 3, 46, new(3.4f, -28.4f, -102.6f));
        Do(knight, "Flurry");
        Move(knight, new Flight(At(0, -102.5f), 0.35f) { IsSteady = true }, new Flight(At(0, -103.6f), 1.2f) { IsSteady = true });
        Move(giant, new Flight(giant.GlobalPosition, 0.45f) { IsSteady = true }, new Flight(At(0, -105.4f), 1.2f) { IsSteady = true });

        for (int index = 0; index < 4; index++)
        {
            await stage.Wait(0.3f + (index * 0.04f));
            Cut(giant, 1.1f + (index * 0.35f), 0.8f);

            if (index % 2 == 1)
            {
                Do(giant, "HelmHit");
            }
        }

        await stage.Wait(0.35f);
    }

    // It would have been enough for anybody else.
    private async Task Fling()
    {
        if (stage.IsSkipping)
        {
            return;
        }

        stage.Film(new Shot(new(-4.8f, -29.2f, -101), new(0.2f, -28.7f, -103.4f)) { To = new(-4.6f, -29.2f, -99), AtEnd = new(0.4f, -29, -98.6f), Seconds = 1.1f, Fov = 50 });
        giant.Face(knight.GlobalPosition);
        Do(giant, "Kick");
        await stage.Wait(0.46f);
        stage.World.Show(HitResult.Killed, knight.Middle, Vector3.Back, true);
        Sound(Noise.ManHurt, knight.GlobalPosition, 3, knight.Member.Pitch);
        Do(knight, "Flung", true);
        Move(knight, new Flight(At(0.6f, -97), 0.52f) { Height = 1.1f, Impact = 0.8f });
        await stage.Wait(1);

        // The next blow comes out of the air.
        Shot(new(3.6f, -29.4f, -94), new(0.3f, -28.2f, -99.4f), 3, 50, new(3.2f, -29.3f, -94.4f));
        giant.Face(knight.GlobalPosition);
        Do(giant, "LeapSlam");
        Sound(Noise.FoeAttack, giant.GlobalPosition, 6, giant.Kind.Pitch);
        await stage.Wait(0.45f);
        Move(giant, new Flight(At(0.4f, -99), 0.48f) { Height = 2 });
        await stage.Wait(0.3f);
        stage.Slow(0.4f);
        Do(knight, "Roll");
        Move(knight, new Flight(At(4.4f, -97.6f), 0.62f) { IsSteady = true, Facing = Compass.East });
        await stage.Wait(0.16f);
        stage.Slow(1);
        await stage.Wait(0.03f);
        Split(At(0.5f, -97), 2.6f);
        await stage.Wait(0.8f);
    }

    // Whoever looks at a place turns to it, and both leave theirs all the time.
    private void Free()
        => knight.Gaze = giant.Gaze = null;

    private Vector3 At(float x, float z)
        => new(x, ground, z);

    private Vector3 Between(float height)
        => knight.GlobalPosition.Lerp(giant.GlobalPosition, 0.45f) with { Y = ground + height };

    private void Shot(Vector3 from, Vector3 at, float seconds, float fov, Vector3? to = null)
        => stage.Film(new Shot(from, at) { To = to, Seconds = seconds, Fov = fov });

    private void Do(Actor who, string clip, bool holds = false)
    {
        if (!stage.IsSkipping)
        {
            who.Figure.Motion.Perform(clip, 0.1f, 1, 0, -1, holds);
        }
    }

    private void Move(Actor who, params Flight[] legs)
    {
        if (!stage.IsSkipping)
        {
            who.Fly(legs);
        }
    }

    private void Sound(Noise noise, Vector3 place, float volume = 0, float pitch = 1)
    {
        if (!stage.IsSkipping)
        {
            stage.Kit.Sounds.Play(noise, place, volume, pitch);
        }
    }

    private void Pose(Actor who, string stance)
        => who.Stance = stance;

    private void Clash(float height)
    {
        if (stage.IsSkipping)
        {
            return;
        }

        stage.World.Show(HitResult.Blocked, Between(height), Vector3.Up, true);
        stage.World.Camera.Shake(0.7f);
    }

    // Steel on iron, and something under the iron that feels it.
    private void Cut(Actor on, float height, float force)
    {
        if (stage.IsSkipping)
        {
            return;
        }

        Vector3 place = Between(height);
        Vector3 way = knight.WayTo(on.GlobalPosition).Normalized();
        stage.World.Effects.Play(Burst.Sparks, place, -way + Vector3.Up, null, 1.6f * force);
        stage.World.Effects.Play(Burst.Flecks, place, way + Vector3.Up, null, force);
        stage.World.Effects.Flash(place, new Color(1, 0.75f, 0.45f), 4 * force, 0.18f, 6);
        Sound(Noise.HitHeavy, place, 1);
        Sound(Noise.Swing, place, 0);
        stage.World.Camera.Shake(0.4f * force);
        stage.World.Hold(0.05f * force);
    }

    private void Split(Vector3 place, float force)
    {
        if (stage.IsSkipping)
        {
            return;
        }

        stage.World.Pound(place, force);
        stage.World.Effects.Play(Burst.Sparks, place + new Vector3(0, 0.2f, 0), Vector3.Up, null, 1.6f);
        Sound(Noise.HitStone, place, 6, 0.6f);
        stage.World.Hold(0.07f);
    }
}
