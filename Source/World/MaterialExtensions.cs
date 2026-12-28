namespace Markwardt.KingdomAction;

/// <summary>Short ways to set up materials.</summary>
internal static class MaterialExtensions
{
    extension(ShaderMaterial material)
    {
        /// <summary>Sets a value of the shader.</summary>
        /// <param name="parameter">Its name.</param>
        /// <param name="value">The value.</param>
        /// <returns>The same material.</returns>
        public ShaderMaterial With(string parameter, Variant value)
        {
            material.SetShaderParameter(parameter, value);
            return material;
        }
    }
}
