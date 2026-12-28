namespace Markwardt.KingdomAction;

/// <summary>How the hero, his comrades and the dark army strike.</summary>
internal sealed class BlowBook
{
    /// <summary>The one rough swing of an ordinary soldier.</summary>
    public Blow Swing { get; } = new("Swing", [0.41f], 10) { Chain = 0.8f, End = 0.95f, Reach = 1.95f, Arc = 110, Push = 1.6f, Stride = 0.7f };

    /// <summary>The champion's light blows, one after the other.</summary>
    public IReadOnlyList<Blow> Lights { get; } =
    [
        new("Light1", [0.22f], 40) { Speed = 1, Chain = 0.42f, End = 0.75f, Reach = 2.35f, Arc = 150, Push = 3.4f, Stride = 1.7f },
        new("Light2", [0.24f], 40) { Speed = 1, Chain = 0.46f, End = 0.8f, Reach = 2.35f, Arc = 150, Push = 3.4f, Stride = 1.7f },
        new("Light3", [0.64f], 40) { Speed = 1.35f, From = 0.12f, Chain = 0.95f, End = 1.15f, Reach = 2.5f, Arc = 170, Push = 6, Stride = 1.9f, Noise = Noise.SwingHeavy }
    ];

    /// <summary>The champion's heavy blow.</summary>
    public Blow Heavy { get; } = new("Heavy1", [0.45f], 60) { Speed = 1.1f, Chain = 0.72f, End = 0.95f, Reach = 2.5f, Arc = 110, Push = 6.5f, IsHeavy = true, Stride = 1.8f, Noise = Noise.SwingHeavy };

    /// <summary>The champion's heavy blow after a light one, all the way around.</summary>
    public Blow Finisher { get; } = new("Heavy2", [0.6f], 80) { Speed = 1.1f, Chain = 1, End = 1.15f, Reach = 2.8f, Arc = 300, Push = 9, IsHeavy = true, Stride = 1.6f, Noise = Noise.SwingHeavy };

    /// <summary>The champion's blow in the air.</summary>
    public Blow Air { get; } = new("AirLight", [0.18f], 40) { Chain = 0.4f, End = 0.5f, Reach = 2.5f, Arc = 170, Push = 4 };
}
