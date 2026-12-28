namespace Markwardt.KingdomAction;

/// <summary>The camp the pilgrims once slept in: a fire, two logs, and the swords that stand around them in the end.</summary>
internal sealed partial class Camp : Node3D
{
    /// <summary>Builds the camp.</summary>
    /// <param name="world">The world.</param>
    /// <param name="isLit">Whether the fire burns.</param>
    public Camp(World world, bool isLit)
    {
        this.world = world;
        Transform3D hearth = world.Shell.Mark("Campfire");
        Hearth = hearth.Origin;
        Put("Campfire", hearth);
        Put("Log", world.Shell.Mark("Log_1"));
        Put("Log", world.Shell.Mark("Log_2"));
        Fire = world.Fires.Light(FireKind.Campfire);
        Fire.HasShadow = true;
        Fire.Position = hearth.Origin + new Vector3(0, 0.12f, 0);
        AddChild(Fire);
        Fire.Strength = isLit ? 1 : 0;
    }

    private readonly World world;

    /// <summary>The fire.</summary>
    public Fire Fire { get; }

    /// <summary>Where the fire is.</summary>
    public Vector3 Hearth { get; }

    /// <summary>Where the sword of a comrade stands: in a half circle behind the fire.</summary>
    /// <param name="index">Which of the five.</param>
    /// <returns>The place, with the blade a little crooked.</returns>
    public Transform3D Grave(int index)
    {
        float turn = Mathf.DegToRad(-62 + (index * 31));
        Vector3 place = Hearth + new Vector3(MathF.Sin(turn) * 4.6f, 0, -MathF.Cos(turn) * 4.6f);
        Vector3 ground = world.Ray(place + new Vector3(0, 3, 0), place - new Vector3(0, 3, 0)) is { } found ? found.Place : place;
        Basis lean = new Basis(Vector3.Up, -turn) * new Basis(Vector3.Forward, 0.07f * ((index % 3) - 1)) * new Basis(Vector3.Right, 0.05f * ((index % 2) - 0.5f));
        return new Transform3D(lean, ground - (lean.Y * 0.24f));
    }

    private void Put(string prop, Transform3D place)
    {
        if (world.Kit.Scenery.Make(world.Kit.Scenery.PathOf(prop)) is { } model)
        {
            model.Transform = place;
            AddChild(model);
        }
    }
}
