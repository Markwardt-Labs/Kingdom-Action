namespace Markwardt.MaximumMight;

/// <summary>Writes safe points as their numbers, which stay the same when one is renamed. Names, as older campaigns have them, are read as well.</summary>
internal sealed class PointConverter : JsonConverter<StoryPoint>
{
    /// <inheritdoc />
    /// <exception cref="JsonException">There is neither a number nor the name of a safe point.</exception>
    public override StoryPoint Read(ref Utf8JsonReader reader, Type typeToConvert, JsonSerializerOptions options)
        => reader.TokenType switch
        {
            JsonTokenType.Number when reader.TryGetInt32(out int number) => (StoryPoint)number,
            JsonTokenType.String when Enum.TryParse(reader.GetString(), true, out StoryPoint point) => point,
            _ => throw new JsonException()
        };

    /// <inheritdoc />
    public override void Write(Utf8JsonWriter writer, StoryPoint value, JsonSerializerOptions options)
        => writer.WriteNumberValue((int)value);
}
