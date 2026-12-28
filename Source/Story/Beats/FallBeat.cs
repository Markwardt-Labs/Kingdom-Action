namespace Markwardt.KingdomAction;

/// <summary>The fall: painted pictures of how it came to this.</summary>
internal sealed class FallBeat : IBeat
{
    /// <inheritdoc />
    public StoryPoint Point => StoryPoint.Fall;

    /// <inheritdoc />
    public Setting Setting => new DoorsBeat().Setting;

    /// <inheritdoc />
    public void Prepare(Stage stage)
    {
    }

    /// <inheritdoc />
    public async Task Play(Stage stage)
    {
        string name = stage.HeroName;
        (string Picture, float Seconds, string Text, Vector3 From, Vector3 To)[] pictures =
        [
            ("Founder", 9.4f, "Long ago, demigods ruled the world, and kept its people on chains. Then a quarryman named Orvane broke open a wall of rock, and found the Wellstone behind it.", new Vector3(0.5f, 0.75f, 1.25f), new Vector3(0.5f, 0.12f, 1.02f)),
            ("Wards", 10.4f, "He drove the demigods out, and founded Valdrenn. Four Wards held a wall of light around it for nine hundred years, until demigods were nothing but a story for children.", new Vector3(0.1f, 0.25f, 1.12f), new Vector3(0.85f, 0.4f, 1.12f)),
            ("Breach", 10.2f, "They had not forgotten. Karzoth, the Chain King, led them home, and they struck all four Wards in a single night.", new Vector3(0.9f, 0.3f, 1.16f), new Vector3(0.3f, 0.02f, 1.04f)),
            ("Burning", 10, "One after the other, the Wards went dark. One after the other, so did the towns. It has gone on for nine years.", new Vector3(0.1f, 0.7f, 1.24f), new Vector3(0.8f, 0.2f, 1.06f)),
            ("King", 10.4f, "When the last Ward turned, old King Osric remembered a story his grandmother used to tell: that the Founder had left his Wellstone in a vault under the mountain. He sent for the captain of his guard, and for whoever could still stand.", new Vector3(0, 0.45f, 1.25f), new Vector3(0.7f, 0.3f, 1.04f)),
            ("Vault", 11, $"That came to six men. The sixth was {name}. Nobody expected very much of {name}, and {name} saw no reason to argue.", new Vector3(0.1f, 0.8f, 1.06f), new Vector3(0.9f, 0.1f, 1.16f))
        ];
        stage.Open("fall");
        stage.Overlay.Bars.Settle();
        stage.Kit.Sounds.Play(Tune.Fall, 0.2f);
        TextFlow flow = new(stage.Kit.Ui.Bold, 32, 1180);

        foreach ((string picture, float seconds, string text, Vector3 from, Vector3 to) in pictures)
        {
            if (stage.IsSkipping)
            {
                break;
            }

            stage.Overlay.Pictures.Show(new Picture(ResourceLoader.Load<Texture2D>($"res://Assets/Story/{picture}.jpg"), flow.Break(text), from, to), seconds);
            await stage.Until(() => stage.Overlay.Pictures.IsOver);
        }

        await stage.Darken(1.2f);
        stage.Overlay.Pictures.Leave();
    }
}
