using SPTarkov.Server.Core.Models.Spt.Mod;

namespace Beretta93R;

public record ModMetadata : IModMetadata
{
    public string ModGuid { get; init; } = "com.zincropes.beretta93r";
    public string Name { get; init; } = "Beretta 93R Raffica";
    public string Author { get; init; } = "Choccy Milk";
    public List<string>? Contributors { get; init; } = ["zincropes", "RaiRaiTheRaichu"];
    public SemanticVersioning.Version Version { get; init; } = new("1.1.3");
    public SemanticVersioning.Range SptVersion { get; init; } = new("~4.1.6");
    public bool HasPrepatcher { get; init; } = false;
    public List<string>? Incompatibilities { get; init; }
    public Dictionary<string, SemanticVersioning.Range>? ModDependencies { get; init; } = new()
    {
        ["com.wtt.commonlib"] = new("~3.0.6")
    };
    public string? Url { get; init; } = "https://codeberg.org/zincropes/93R-Migration";
    public string License { get; init; } = "CC-BY-NC-3.0";
}
