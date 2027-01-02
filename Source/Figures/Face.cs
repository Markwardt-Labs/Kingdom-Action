namespace Markwardt.MaximumMight;

/// <summary>Moves a face: it blinks, shows what somebody feels, follows with its eyes and moves its mouth in talk.</summary>
internal sealed class Face
{
    /// <summary>Takes over the face of a body.</summary>
    /// <param name="skeleton">The skeleton, which carries the eyes.</param>
    /// <param name="meshes">The meshes of the body, those that have expressions among them.</param>
    public Face(Skeleton3D skeleton, IEnumerable<MeshInstance3D> meshes)
    {
        this.skeleton = skeleton;
        eyes = [.. new[] { "LeftEye", "RightEye" }.Select(skeleton.FindBone).Where(bone => bone >= 0)];

        foreach (MeshInstance3D mesh in meshes)
        {
            for (int shape = 0; shape < mesh.GetBlendShapeCount(); shape++)
            {
                string name = ((ArrayMesh)mesh.Mesh).GetBlendShapeName(shape);
                shapes.TryAdd(name, []);
                shapes[name].Add((mesh, shape));

                // What the resting face was given when it was made is kept beneath everything else.
                resting[name] = mesh.GetBlendShapeValue(shape);
                now[name] = resting[name];
            }
        }
    }

    private readonly Skeleton3D skeleton;
    private readonly int[] eyes;
    private readonly Dictionary<string, List<(MeshInstance3D Mesh, int Shape)>> shapes = [];
    private readonly Dictionary<string, float> resting = [];
    private readonly Dictionary<string, float> now = [];
    private readonly Dictionary<Mood, (string Shape, float Share)[]> moods = new()
    {
        [Mood.Calm] = [],
        [Mood.Happy] = [("Smile", 0.75f), ("Raise", 0.25f), ("Open", 0.05f)],
        [Mood.Grim] = [("Anger", 0.85f), ("Teeth", 0.35f), ("Frown", 0.2f)],
        [Mood.Afraid] = [("Raise", 0.6f), ("Open", 0.16f), ("Round", 0.2f), ("Frown", 0.9f)],
        [Mood.Sad] = [("Frown", 0.8f), ("Raise", 0.45f), ("Blink", 0.18f)],
        [Mood.Hurt] = [("Anger", 0.7f), ("Teeth", 0.9f), ("Blink", 0.35f)],
        [Mood.Sly] = [("Smirk", 0.9f), ("Raise", 0.3f), ("Blink", 0.12f)],
        [Mood.Asleep] = [("Blink", 1)],
        [Mood.Roaring] = [("Anger", 1), ("Open", 0.95f), ("Teeth", 0.6f)],
        [Mood.Wink] = [("Smile", 0.7f), ("Grin", 0.3f), ("Raise", 0.2f)]
    };
    private float blinkIn = 1.5f + (Random.Shared.NextSingle() * 3);
    private float blink = 1;
    private float speech;
    private float clock = Random.Shared.NextSingle() * 60;
    private Vector2 gaze;
    private Vector2 dart;
    private float dartIn;

    /// <summary>What the face shows.</summary>
    public Mood Mood { get; set; }

    /// <summary>Whether the mouth moves in talk.</summary>
    public bool IsTalking { get; set; }

    /// <summary>Whether the words are shouted, which shows over whatever else the face shows, unless it shows pain or sleep.</summary>
    public bool IsShouting { get; set; }

    /// <summary>How fast the face changes, where one is as people do.</summary>
    public float Haste { get; set; } = 1;

    /// <summary>Where the eyes look, as turns to the left and downward in radians.</summary>
    public Vector2 Gaze { get; set; }

    /// <summary>Lets time pass and shows the face of the moment.</summary>
    /// <param name="delta">The seconds.</param>
    public void Advance(float delta)
    {
        if (now.Count == 0)
        {
            return;
        }

        clock += delta;
        blinkIn -= delta;
        blink = MathF.Min(1, blink + (delta * 6.5f));

        if (blinkIn <= 0)
        {
            blink = 0;
            blinkIn = Random.Shared.NextSingle() < 0.15f ? 0.25f : 1.8f + (Random.Shared.NextSingle() * 4);
        }

        speech = Mathf.MoveToward(speech, IsTalking ? 1 : 0, delta * 8);
        float syllable = speech * MathF.Max(0, (0.55f * MathF.Sin(clock * 21)) + (0.35f * MathF.Sin((clock * 13.3f) + 1.3f)) + 0.12f);
        float round = speech * MathF.Max(0, MathF.Sin((clock * 7.7f) + 0.6f)) * 0.45f;
        Mood felt = IsShouting && Mood is not (Mood.Hurt or Mood.Asleep) ? Mood.Roaring : Mood;
        (string Shape, float Share)[] mood = moods[felt];

        foreach ((string shape, List<(MeshInstance3D Mesh, int Shape)> places) in shapes)
        {
            float goal = felt == Mood.Calm ? resting[shape] : resting[shape] * 0.3f;

            foreach ((string part, float share) in mood)
            {
                goal = part == shape ? MathF.Max(goal, share) : goal;
            }

            now[shape] = Mathf.Lerp(now[shape], goal, 1 - MathF.Exp(-9 * Haste * delta));
            float value = shape switch
            {
                "Blink" => MathF.Max(now[shape], felt == Mood.Roaring ? 0 : MathF.Sin(MathF.PI * blink)),
                // A shout is not one wide mouth, but closes between its words.
                "Open" => MathF.Max(now[shape] * (1 - (speech * 0.65f * (1 - MathF.Min(1, syllable * 1.4f)))), syllable * 0.55f),
                "Round" => MathF.Max(now[shape], round),
                _ => now[shape] * (shape is "Smile" or "Teeth" ? 1 - (speech * 0.3f) : 1)
            };

            foreach ((MeshInstance3D mesh, int place) in places)
            {
                mesh.SetBlendShapeValue(place, value);
            }
        }

        Watch(delta);
    }

    // Eyes that rest still make small jumps.
    private void Watch(float delta)
    {
        dartIn -= delta;

        if (dartIn <= 0)
        {
            dartIn = 0.4f + (Random.Shared.NextSingle() * 2.2f);
            dart = new Vector2(Random.Shared.NextSingle() - 0.5f, (Random.Shared.NextSingle() - 0.5f) * 0.5f) * 0.16f;
        }

        gaze = gaze.Lerp((Gaze + dart).Clamp(new Vector2(-0.45f, -0.25f), new Vector2(0.45f, 0.3f)), 1 - MathF.Exp(-28 * delta));
        Quaternion turn = new Quaternion(Vector3.Up, gaze.X) * new Quaternion(Vector3.Right, gaze.Y);

        foreach (int eye in eyes)
        {
            skeleton.SetBonePoseRotation(eye, skeleton.GetBoneRest(eye).Basis.GetRotationQuaternion() * turn);
        }
    }
}
