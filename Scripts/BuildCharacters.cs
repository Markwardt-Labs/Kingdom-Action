#:package Markwardt.ScriptUtilities@0.2.0
#:property TreatWarningsAsErrors=true

// Builds characters from the Python code in Scripts/Support/Characters/cast/ into Assets/Characters/
// and imports them. Needs Blender 4.2, whose own Python needs Pillow, and python3. BLENDER names the
// program if it is not on the path. File-based app (dotnet run) - run from the repo root, e.g.
// `dotnet run --file Scripts/BuildCharacters.cs aurelia kessa`, with `common` for the shared movements,
// `all` for everything and `--draft` to skip the baking of the textures.

using Markwardt.ScriptUtilities;

if (args.Length == 0)
{
    Script.Log("Name the characters to build, `common` for the shared movements, or `all`.");
    return 1;
}

string blender = Environment.GetEnvironmentVariable("BLENDER") ?? "blender";
(await Script.Run(blender, ["-b", "--factory-startup", "--python-exit-code", "1", "--python", "Scripts/Support/Characters/build.py", "--", .. args])).Verify();
(await Script.Run("python3", "Scripts/Support/Characters/imports.py")).Verify();
(await Script.Run("godot", "--headless", "--import")).Verify();
return 0;
