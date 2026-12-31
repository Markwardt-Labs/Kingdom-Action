namespace Markwardt.MaximumMight;

/// <summary>How the camera of the <see cref="Vigil" /> stands to the hero.</summary>
/// <param name="Turn">How far around him it is from behind, in radians.</param>
/// <param name="Far">How far away it is.</param>
/// <param name="High">How high it is above his feet.</param>
/// <param name="At">What height it looks at.</param>
/// <param name="Aside">How far aside of him it looks, in radians.</param>
/// <param name="Fov">The angle it sees.</param>
/// <param name="Light">How much light falls on him for its sake.</param>
internal readonly record struct VigilAngle(float Turn, float Far, float High, float At, float Aside, float Fov, float Light)
{
    /// <summary>Goes over into another one.</summary>
    /// <param name="to">The other one.</param>
    /// <param name="share">How far, from zero to one.</param>
    /// <returns>What lies between them.</returns>
    public VigilAngle Toward(VigilAngle to, float share)
        => new(Mathf.Lerp(Turn, to.Turn, share), Mathf.Lerp(Far, to.Far, share), Mathf.Lerp(High, to.High, share), Mathf.Lerp(At, to.At, share), Mathf.Lerp(Aside, to.Aside, share), Mathf.Lerp(Fov, to.Fov, share), Mathf.Lerp(Light, to.Light, share));
}
