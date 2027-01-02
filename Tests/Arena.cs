namespace Markwardt.MaximumMight;

/// <summary>A world without a story: the gatehall, and whoever is brought into it.</summary>
internal sealed class Arena
{
    /// <summary>Builds it.</summary>
    /// <param name="scene">The scene it is put into.</param>
    /// <param name="house">Everything the screens share.</param>
    /// <param name="isChampion">Whether the hero has been changed already.</param>
    /// <param name="more">What there is of the temple besides the gatehall.</param>
    public Arena(Node scene, Playhouse house, bool isChampion, params VaultArea[] more)
    {
        this.scene = scene;
        this.house = house;
        World = new World(house.Kit, Pilot, new HeroLook(), isChampion, VaultState.Before, house.Kit.Levels[Difficulty.Knight], [VaultArea.Gatehall, .. more]);
        scene.AddChild(World);
        World.Hero.Put(new Vector3(0, 0, -10), Compass.North);
        World.Hero.Keep();
    }

    private readonly Node scene;
    private readonly Playhouse house;

    /// <summary>What steers the hero.</summary>
    public ScriptedPilot Pilot { get; } = new();

    /// <summary>The world.</summary>
    public World World { get; }

    /// <summary>Waits until something is so, for a while.</summary>
    /// <param name="isDone">Tells whether it is.</param>
    /// <param name="seconds">How long at most.</param>
    /// <returns>Whether it came to be.</returns>
    public Task<bool> Until(Func<bool> isDone, float seconds = 6)
        => house.Until(scene, isDone, seconds);

    /// <summary>Lets some time of the world pass.</summary>
    /// <param name="seconds">The seconds.</param>
    /// <returns>A task that ends then.</returns>
    public async Task Pass(float seconds)
    {
        double end = World.Clock.Now + seconds;
        (await Until(() => World.Clock.Now >= end, seconds * 20)).ShouldBeTrue();
    }

    /// <summary>Brings a minion in that stands still, in front of the hero and looking at him.</summary>
    /// <param name="who">Which kind.</param>
    /// <param name="far">How far from him.</param>
    /// <returns>The minion.</returns>
    public Foe Face(CastId who, float far = 1.7f)
    {
        Foe foe = World.Bring(World.Kinds[who], World.Hero.GlobalPosition + (World.Hero.Ahead * far), World.Hero.Yaw + MathF.PI);
        foe.IsTame = true;
        return foe;
    }

    /// <summary>Puts a block of stone into the world.</summary>
    /// <param name="top">The middle of its upper side.</param>
    /// <param name="size">How large it is.</param>
    /// <returns>The block.</returns>
    public StaticBody3D Build(Vector3 top, Vector3 size)
    {
        StaticBody3D block = new() { CollisionLayer = 1, Position = top - new Vector3(0, size.Y * 0.5f, 0) };
        block.AddChild(new CollisionShape3D { Shape = new BoxShape3D { Size = size } });
        World.AddChild(block);
        return block;
    }

    /// <summary>Takes the world away.</summary>
    public void Close()
    {
        World.Clock.Stop();
        scene.RemoveChild(World);
        World.QueueFree();
    }
}
