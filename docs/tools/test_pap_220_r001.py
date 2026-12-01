"""Pack-a-Punch 2.2.0 R001 original-source/translation static contract.

The test reads a supplied upstream directory; it never assumes a source ZIP
has been shipped as part of the addon or fabricates test input.
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROFILE = ROOT / "translations/Pack-a-Punch.json"
F12 = ROOT / "config-ui/com.kennerz.paphideoutmodule.json"
Q = "6650a115a115a115a115b115"
F = "6650a115a115a115a115"


def lexical_strings(text):
    # Literal values in the audited C# declarations; source uses ordinary C#
    # strings, not interpolation. json.loads implements the same escapes here.
    return [json.loads(m.group()) for m in re.finditer(r'"(?:\\.|[^"\\])*"', text)]


def field(text, name):
    m = re.search(r"public\s+string\s+" + re.escape(name) + r"\s*\{\s*get;\s*init;\s*\}\s*=\s*", text)
    assert m, name
    pos = m.end()
    quoted = esc = False
    end = pos
    while end < len(text):
        c = text[end]
        if quoted:
            if esc: esc = False
            elif c == "\\": esc = True
            elif c == '"': quoted = False
        else:
            if c == '"': quoted = True
            elif c == ";": break
        end += 1
    assert end < len(text), name
    return "".join(lexical_strings(text[pos:end]))


def check(original):
    # Distinct keys, not just counts, are the translation contract.
    p = json.loads(PROFILE.read_text("utf-8"))
    f12 = json.loads(F12.read_text("utf-8"))
    assert p["mod_id"] == f12["plugin_guid"] == "com.kennerz.paphideoutmodule"
    assert p["mod_version"] == f12["mod_version"] == "2.2.0"
    q = (original / "server/PaPQuest.cs").read_text("utf-8-sig")
    a = (original / "server/PaPArea.cs").read_text("utf-8-sig")
    c = (original / "src/PaPHideoutModule.cs").read_text("utf-8-sig")
    n = (original / "src/PaPNormalGame.cs").read_text("utf-8-sig")
    assert 'public const string PluginVersion = "2.2.0"' in c
    assert 'new("2.2.0")' in (original / "server/PaPHideoutServer.cs").read_text("utf-8-sig")
    strings = {k:field(q,k) for k in ("Name","Description","SuccessMessage","FindObjective","HandoverObjective","FragmentName","FragmentShortName","FragmentDescription","ReturnedFragmentDescription")}
    area = {k:field(a,k) for k in ("Name","DescriptionUnbuilt","DescriptionBuilt","MechanicMessage")}
    expected = {
        Q + " name": strings["Name"],
        Q + " description":strings["Description"],
        Q + " startedMessageText":strings["Description"],
        Q + " successMessageText":strings["SuccessMessage"],
        F + "c101":strings["FindObjective"],
        F + "c201":strings["HandoverObjective"],
        "hideout_area_115_name":area["Name"],
        "hideout_area_115_stage_0_description":area["DescriptionUnbuilt"],
        "hideout_area_115_stage_1_description":area["DescriptionBuilt"],
    }
    for typ in ("f1","f2"):
        for i in range(1,6):
            key = F + typ + f"{i:02d}"
            expected[key + " Name"] = f'{strings["FragmentName"]} #{i}'
            expected[key + " ShortName"] = f'{strings["FragmentShortName"]} {i}'
            expected[key + " Description"] = strings["FragmentDescription" if typ == "f1" else "ReturnedFragmentDescription"]
    rows=p["channels"]["locale"]
    indexed={row["key"]:row for row in rows}
    assert len(rows) == len(indexed) == len(expected) == 39
    for key,source in expected.items():
        assert indexed[key]["source"] == source,(key,"source mismatch")
        assert indexed[key]["translation"],key
    assert len(strings["SuccessMessage"]) > 600, "quest final mail must include all three paragraphs"
    for r in rows:
        assert "{" not in r["source"] or re.findall(r"\{\d+\}",r["source"]) == re.findall(r"\{\d+\}",r["translation"])
    assert len(p["channels"]["npc_messages"]) == 2
    assert p["channels"]["npc_messages"][0]["source"] == area["MechanicMessage"]
    assert '"Oh, you silly mercenary.' in q
    assert len([r for r in p["channels"]["small_ui"] if r["id"] == "pap.f12.restart" and r["source"] == "Restart quest"]) == 1
    assert 'DrawButton("Restart quest", RestartQuest)' in c
    assert len(f12["entries"]) == 25
    names=[e["key"] for e in f12["entries"]]
    assert len(set(names)) == 25
    assert len(re.findall(r"\bConfig\.Bind\(",c)) == 24
    assert len(re.findall(r"\bconfig\.Bind\(",n)) == 1
    assert '"Show in normal gameplay"' in n and names.count("Show in normal gameplay") == 1
    assert all(e["source_display_name"] == e["key"] for e in f12["entries"])
    assert all(e["source_description"].strip() and e["translation_description"].strip() for e in f12["entries"])
    server=(ROOT / "server-src/SPT_Mod_Korean_Server/PaPHideoutLocales.cs").read_text()
    client=(ROOT / "src/PaPHideoutUiHooks.cs").read_text()
    plugin=(ROOT / "src/Plugin.cs").read_text()
    assert "OnLoadOrder.PostLoad + 2" in server
    assert "templateTable.Quests.ContainsKey(QuestId)" in server
    assert "string.Equals(value, rule.Source, StringComparison.Ordinal)" in server
    assert "else if (!rule.SeedMissing) continue" in server
    assert "DrawButton" in client and "BeforeDrawButton(ref string __0)" in client
    assert 'if (__0 != "Restart quest"' in client
    assert "PaPHideoutUiHooks.Enable" in plugin and "PaPHideoutUiHooks.Disable" in plugin
    # R002 adds an independently verified shared prompt hook; this R001 test
    # still asserts its historical F12 binding without prohibiting later rounds.
    print("OK: Pack-a-Punch 2.2.0 R001 source keys 39, F12 entries 25, trader messages 2, scoped display hook; runtime not tested")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--original", type=Path, required=True)
    args=parser.parse_args()
    check(args.original)
