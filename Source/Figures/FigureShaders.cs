namespace Markwardt.MaximumMight;

/// <summary>The materials of characters: which shader draws which part, and how the player's colors are laid over it.</summary>
/// <param name="palette">The colors the hero can be given.</param>
internal sealed class FigureShaders(IPalette palette)
{
    private readonly Dictionary<string, Shader> shaders = [];
    private readonly Dictionary<string, Texture2D?> textures = [];
    private readonly Dictionary<(CastId Who, string Part), ShaderMaterial> made = [];
    private readonly HashSet<string> parts = ["Skin", "Outfit", "Cloth", "Hair", "Fur", "Eyes", "Mouth", "Lashes", "Glow"];

    /// <summary>Whether a part of a model is drawn by one of these shaders.</summary>
    /// <param name="part">The name the part's material has in the model.</param>
    /// <returns>Whether it is.</returns>
    public bool Knows(string part)
        => parts.Contains(part);

    /// <summary>Gets the material of a part.</summary>
    /// <param name="member">Whose part it is.</param>
    /// <param name="part">The part.</param>
    /// <returns>The material. For the hero it is one of his own, since the player colors it.</returns>
    public ShaderMaterial Of(CastMember member, string part)
    {
        if (made.TryGetValue((member.Id, part), out ShaderMaterial? material))
        {
            return member.IsHero ? (ShaderMaterial)material.Duplicate() : material;
        }

        material = new ShaderMaterial { Shader = ShaderOf(part) };
        string map = part == "Cloth" ? "Outfit" : part;
        string stem = $"{member.Path[..^4]}_{map}";
        Lay(material, "albedo_map", $"{stem}.webp");
        Lay(material, "surface_map", $"{stem}_S.webp");
        Lay(material, "normal_map", $"{stem}_N.webp");

        if (part is "Hair" or "Fur")
        {
            Lay(material, "strand_map", $"res://Assets/Characters/Shared/{part}.jpg");
            material.SetShaderParameter("strand_size", part == "Hair" ? new Vector2(9, 3.5f) : new Vector2(6, 6));
            // Coarse strands make a great mane look like straw.
            material.SetShaderParameter("strand_depth", part == "Hair" && member.HasFlowingHair ? 0.45f : 1);
            material.SetShaderParameter("sheen", part == "Hair" ? member.HairSheen : 1);
            material.SetShaderParameter("strand_relief", part == "Hair" ? member.HairRelief : 0);
        }

        if (part == "Cloth" && member.HasCloak)
        {
            material.SetShaderParameter("lift", 0.06f);
        }

        made.Add((member.Id, part), material);
        return member.IsHero ? (ShaderMaterial)material.Duplicate() : material;
    }

    /// <summary>Lets go of everything that belongs to one character.</summary>
    /// <param name="member">Who.</param>
    public void Drop(CastMember member)
    {
        string stem = $"{member.Path[..^4]}_";
        made.Keys.Where(key => key.Who == member.Id).ToList().ForEach(key => made.Remove(key));
        textures.Keys.Where(path => path.StartsWith(stem, StringComparison.Ordinal)).ToList().ForEach(path => textures.Remove(path));
    }

    /// <summary>Lays the player's colors over a part of the hero.</summary>
    /// <param name="material">The material of the part.</param>
    /// <param name="part">The part.</param>
    /// <param name="look">What the player has chosen.</param>
    public void Tint(ShaderMaterial material, string part, HeroLook look)
    {
        Color hair = Choose(palette.Hairs, look.Hair);

        switch (part)
        {
            case "Skin":
                material.SetShaderParameter("tint", Ratio(Choose(palette.Skins, look.Skin), palette.PaintedSkin));
                material.SetShaderParameter("hair_tint", hair);
                material.SetShaderParameter("hair_tinted", 1);
                break;

            case "Hair":
                material.SetShaderParameter("tint", hair);
                break;

            case "Eyes":
                material.SetShaderParameter("iris_tint", Ratio(Choose(palette.Eyes, look.Eyes), palette.PaintedIris));
                break;
        }
    }

    private Color Choose(IReadOnlyList<Swatch> swatches, int index)
        => swatches[Mathf.PosMod(index, swatches.Count)].Color;

    // How much more or less of each color light the one throws back than the other.
    private Vector3 Ratio(Color wanted, Color painted)
    {
        Color to = wanted.SrgbToLinear();
        Color from = painted.SrgbToLinear();
        return new Vector3(to.R / from.R, to.G / from.G, to.B / from.B);
    }

    private Shader ShaderOf(string part)
    {
        if (!shaders.TryGetValue(part, out Shader? shader))
        {
            shader = ResourceLoader.Load<Shader>($"res://Shaders/Character{part}.gdshader");
            shaders.Add(part, shader);
        }

        return shader;
    }

    private void Lay(ShaderMaterial material, string parameter, string path)
    {
        if (!textures.TryGetValue(path, out Texture2D? texture))
        {
            texture = ResourceLoader.Exists(path) ? ResourceLoader.Load<Texture2D>(path) : null;
            textures.Add(path, texture);
        }

        if (texture is not null)
        {
            material.SetShaderParameter(parameter, texture);
        }
    }
}
